import { Color, DirectionalLight, Fog, HemisphereLight, Matrix4, Mesh, PlaneGeometry, ShaderMaterial, Vector3 } from 'three'
import type { Scene } from 'three'
import type { CampusLighting } from '../shared/luma-lighting.js'

const looks = [
  { sky: '#8ebbd2', horizon: '#dce9dc', ambientColor: '#e5f7ff', ground: '#596a55',
    sunColor: '#fff3dd', direction: [.42, 1.15, .59], ambient: 1.66, sun: 2.44, shadow: .76, cloud: .74 },
  { sky: '#9bacc3', horizon: '#f5cdb3', ambientColor: '#bcd9f3', ground: '#7c6252',
    sunColor: '#ffca90', direction: [1.05, .46, .53], ambient: 1.44, sun: 2.93, shadow: .88, cloud: .63 },
  { sky: '#263656', horizon: '#8394b6', ambientColor: '#b2c8fb', ground: '#4e5874',
    sunColor: '#b6d0fd', direction: [-.78, .72, -.48], ambient: .94, sun: .74, shadow: .56, cloud: .09 },
].map(look => ({
  ...look, sky: new Color(look.sky), horizon: new Color(look.horizon), ambientColor: new Color(look.ambientColor),
  ground: new Color(look.ground), sunColor: new Color(look.sunColor), direction: new Vector3().fromArray(look.direction).normalize(),
}))
const phaseFor = { daylight: 0, 'golden-hour': 1, 'blue-hour': 2 }
const wrap = (phase: number) => (phase + looks.length) % looks.length

export function advanceCampusLighting(phase: number, mode: CampusLighting, seconds: number, reducedMotion: boolean) {
  const step = Math.min(.1, Math.max(0, seconds))
  if (mode === 'cycle') return reducedMotion ? phase : wrap(phase + step / 10)
  const target = phaseFor[mode]
  const delta = ((target - phase + looks.length * 1.5) % looks.length) - looks.length / 2
  if (reducedMotion || Math.abs(delta) < .005) return target
  return wrap(phase + delta * (1 - Math.exp(-4.6 * step)))
}

type Bounds = { minX: number; maxX: number; minY: number; maxY: number; minZ: number; maxZ: number }
export function campusShadowFrame(bounds: Bounds, places: number, props: number) {
  if (places > 96 || props > 600) return
  const x = bounds.maxX - bounds.minX, y = bounds.maxY - bounds.minY, z = bounds.maxZ - bounds.minZ
  const radius = Math.max(14, Math.hypot(x, y, z) / 2 + Math.max(8, y * 1.4))
  if (!Number.isFinite(radius) || radius > 160) return
  return { x: (bounds.minX + bounds.maxX) / 2, y: (bounds.minY + bounds.maxY) / 2, z: (bounds.minZ + bounds.maxZ) / 2, radius }
}

export function makeCampusLighting(scene: Scene, mapSize: number) {
  const ambient = new HemisphereLight()
  const sun = new DirectionalLight()
  sun.shadow.mapSize.set(mapSize, mapSize)
  sun.shadow.autoUpdate = false
  sun.shadow.bias = -.00013
  sun.shadow.normalBias = .028
  sun.shadow.radius = 2.2
  const shadowCamera = sun.shadow.camera
  const sky = new Mesh(new PlaneGeometry(2, 2), new ShaderMaterial({
    depthWrite: false, depthTest: false, toneMapped: false,
    uniforms: {
      zenith: { value: new Color() }, horizon: { value: new Color() }, sunDirection: { value: new Vector3() },
      inverseProjection: { value: new Matrix4() }, cameraOrientation: { value: new Matrix4() },
      horizonView: { value: false }, cloudTravel: { value: 0 }, cloudLight: { value: .7 }, rainVeil: { value: 0 },
      starLight: { value: 0 },
    },
    vertexShader: `
      varying vec2 skyUV;
      void main() {
        skyUV = uv;
        gl_Position = vec4(position.xy, 1.0, 1.0);
      }
    `,
    fragmentShader: `
      uniform vec3 zenith;
      uniform vec3 horizon;
      uniform vec3 sunDirection;
      uniform mat4 inverseProjection;
      uniform mat4 cameraOrientation;
      uniform bool horizonView;
      uniform float cloudTravel;
      uniform float cloudLight;
      uniform float rainVeil;
      uniform float starLight;
      varying vec2 skyUV;

      float cloudHash(vec2 tile) {
        vec3 value = fract(vec3(tile.xyx) * .1031);
        value += dot(value, value.yzx + 33.33);
        return fract((value.x + value.y) * value.z);
      }
      float cloudNoise(vec2 point) {
        vec2 tile = floor(point);
        vec2 t = fract(point);
        t = t * t * (3. - 2. * t);
        return mix(mix(cloudHash(tile), cloudHash(tile + vec2(1,0)), t.x),
          mix(cloudHash(tile + vec2(0,1)), cloudHash(tile + vec2(1,1)), t.x), t.y);
      }
      vec3 starlight(vec3 ray, float cloudVeil) {
        vec2 angles = vec2(atan(ray.z, ray.x) / 6.2831853 + .5, asin(clamp(ray.y, 0., 1.)) / 1.5707963);
        vec2 field = angles * vec2(192., 70.);
        vec2 tile = floor(field);
        float chance = cloudHash(vec2(mod(tile.x, 192.), tile.y) + 61.);
        vec2 jitter = vec2(cloudHash(tile + 17.), cloudHash(tile + 27.)) * .56 + .22;
        float distance = length(fract(field) - jitter);
        float edge = max(.02, min(.14, fwidth(distance)));
        float disk = 1. - smoothstep(.045, .065 + edge, distance);
        float brightness = smoothstep(.978, 1., chance);
        vec3 color = mix(vec3(.60,.76,1.), vec3(1.,.87,.66), cloudHash(tile + 39.));
        return color * disk * brightness * starLight * smoothstep(.06, .22, ray.y) * (1. - cloudVeil) * .84;
      }
      void main() {
        vec3 color = mix(horizon, zenith, smoothstep(.04, .99, skyUV.y));
        if (horizonView) {
          vec4 view = inverseProjection * vec4(skyUV * 2. - 1., .5, 1.);
          vec3 ray = normalize(mat3(cameraOrientation) * (view.xyz / view.w));
          color = mix(horizon, zenith, smoothstep(-.03, .70, ray.y));
          float face = clamp(dot(ray, sunDirection), 0., 1.);
          color += vec3(.24,.17,.09) * pow(face, 24.) * cloudLight;
          if (ray.y > .035) {
            vec2 cloud = ray.xz * 2.65 / (ray.y + .18) + vec2(.036,-.022) * cloudTravel;
            float density = .53 * cloudNoise(cloud) + .26 * cloudNoise(2.08 * cloud + 8.)
              + .13 * cloudNoise(4.12 * cloud - 5.) + .08 * cloudNoise(8.24 * cloud + 12.);
            float veil = smoothstep(.48 - rainVeil * .18, .72 - rainVeil * .14, density) * smoothstep(.035, .27, ray.y);
            vec3 shaded = mix(zenith, horizon, .65);
            vec3 lit = mix(horizon, vec3(.94,.95,.90), cloudLight);
            color = mix(color, mix(shaded, lit, smoothstep(.46,.66,density)), veil * .86);
            if (starLight > .01) color += starlight(ray, veil);
          }
        }
        gl_FragColor = vec4(color, 1.0);
        #include <colorspace_fragment>
      }
    `,
  }))
  sky.frustumCulled = false
  sky.renderOrder = -1000
  const atmosphere = new Fog('#dce9dc')
  sky.onBeforeRender = (_renderer, _scene, camera) => {
    sky.material.uniforms.inverseProjection.value.copy(camera.projectionMatrixInverse)
    sky.material.uniforms.cameraOrientation.value.copy(camera.matrixWorld)
  }
  scene.add(sky, ambient, sun, sun.target)

  let radius = 20, previous = -1, shadowChange = true, shadowTimer = 1
  let horizonFrame: { near: number; far: number } | undefined
  let previousRain = -1
  let shadowUpdates = 0
  const direction = new Vector3()
  const cloudCover = new Color('#9eafbc'), rainHorizon = new Color('#d1dfd8'), skyLight = new Color('#bfdaec')
  const blend = (a: number, b: number, time: number) => a + (b - a) * time
  return {
    setHorizon(frame?: { near: number; far: number }) {
      horizonFrame = frame
      previousRain = -1
      sky.material.uniforms.horizonView.value = !!frame
      if (frame) {
        atmosphere.near = frame.near
        atmosphere.far = frame.far
        atmosphere.color.copy(sky.material.uniforms.horizon.value)
      }
      scene.fog = frame ? atmosphere : null
    },
    get cloudSeconds(): number | undefined {
      return sky.material.uniforms.horizonView.value ? sky.material.uniforms.cloudTravel.value : undefined
    },
    get shadows() { return sun.castShadow },
    get starVisibility() { return sky.material.uniforms.starLight.value as number },
    get shadowUpdates() { return shadowUpdates },
    get direction(): Readonly<Vector3> { return direction },
    frame(frame: ReturnType<typeof campusShadowFrame>) {
      sun.castShadow = !!frame
      shadowChange = !!frame
      if (!frame) {
        sun.shadow.map?.dispose()
        sun.shadow.map = null
        return
      }
      radius = frame.radius
      sun.target.position.set(frame.x, frame.y, frame.z)
      sun.position.copy(sun.target.position).addScaledVector(direction, radius * 2.5)
      shadowCamera.left = shadowCamera.bottom = -radius
      shadowCamera.right = shadowCamera.top = radius
      shadowCamera.near = .25
      shadowCamera.far = radius * 4.2
      shadowCamera.updateProjectionMatrix()
      shadowTimer = 1
    },
    invalidate() { shadowChange = sun.castShadow },
    update(phase: number, seconds: number, reducedMotion = false, rain = 0) {
      if (sky.material.uniforms.horizonView.value && !reducedMotion) sky.material.uniforms.cloudTravel.value += seconds
      const directionChanged = phase !== previous
      if (directionChanged || rain !== previousRain) {
        previous = phase
        previousRain = rain
        const index = Math.floor(phase), mix = phase - index
        const t = mix * mix * (3 - 2 * mix)
        const a = looks[index], b = looks[(index + 1) % looks.length]
        sky.material.uniforms.zenith.value.copy(a.sky).lerp(b.sky, t).lerp(cloudCover, rain * .68)
        sky.material.uniforms.horizon.value.copy(a.horizon).lerp(b.horizon, t).lerp(rainHorizon, rain * .68)
        atmosphere.color.copy(sky.material.uniforms.horizon.value)
        atmosphere.near = blend(horizonFrame?.near ?? 12, Math.min(17, horizonFrame?.near ?? 17), rain)
        atmosphere.far = blend(horizonFrame?.far ?? 178, Math.min(158, horizonFrame?.far ?? 158), rain)
        scene.fog = horizonFrame || rain > 0 ? atmosphere : null
        sky.material.uniforms.cloudLight.value = blend(a.cloud, b.cloud, t) * (1 - rain * .67)
        sky.material.uniforms.rainVeil.value = rain
        sky.material.uniforms.starLight.value = blend(index === phaseFor['blue-hour'] ? 1 : 0,
          (index + 1) % looks.length === phaseFor['blue-hour'] ? 1 : 0, t) * (1 - rain * .90)
        ambient.color.copy(a.ambientColor).lerp(b.ambientColor, t).lerp(skyLight, rain * .55)
        ambient.groundColor.copy(a.ground).lerp(b.ground, t)
        ambient.intensity = blend(a.ambient, b.ambient, t) * (1 + rain * .19)
        sun.color.copy(a.sunColor).lerp(b.sunColor, t)
        sun.intensity = blend(a.sun, b.sun, t) * (1 - rain * .71)
        direction.copy(a.direction).lerp(b.direction, t).normalize()
        sky.material.uniforms.sunDirection.value.copy(direction)
        sun.position.copy(sun.target.position).addScaledVector(direction, radius * 2.5)
        sun.shadow.intensity = blend(a.shadow, b.shadow, t) * (1 - rain * .52)
        if (directionChanged) shadowChange = sun.castShadow
      }
      shadowTimer += seconds
      if (shadowChange && shadowTimer >= .09) {
        sun.shadow.needsUpdate = true
        shadowChange = false
        shadowTimer = 0
        shadowUpdates++
      }
    },
    dispose() {
      if (scene.fog === atmosphere) scene.fog = null
      sun.shadow.dispose()
      sky.geometry.dispose()
      sky.material.dispose()
    },
  }
}
