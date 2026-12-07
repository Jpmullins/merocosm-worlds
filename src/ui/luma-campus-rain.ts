import { BufferGeometry, Float32BufferAttribute, LineSegments, ShaderMaterial, Vector2 } from 'three'
import type { Scene } from 'three'
import type { CampusWeather } from '../shared/luma-weather.js'

export function advanceRainAmount(amount: number, mode: CampusWeather, seconds: number, reducedMotion: boolean) {
  const target = mode === 'rain' ? 1 : 0
  if (reducedMotion || Math.abs(target - amount) < .008) return target
  return amount + (target - amount) * (1 - Math.exp(-3.6 * Math.max(0, Math.min(.1, seconds))))
}

/** A camera-local volume with one draw call. The shader moves the streaks in world coordinates. */
export function makeCampusRain(scene: Scene, startingMode: CampusWeather) {
  const count = 1680, geometry = new BufferGeometry()
  const points = new Float32Array(count * 6), tips = new Float32Array(count * 2)
  const fraction = (n: number) => n - Math.floor(n)
  for (let index = 0; index < count; index++) {
    const n = index + 1
    const seed = [fraction(n * .75487766625), fraction(n * .569840291), fraction(n * .438579022)]
    points.set(seed, index * 6)
    points.set(seed, index * 6 + 3)
    tips[index * 2 + 1] = 1
  }
  geometry.setAttribute('position', new Float32BufferAttribute(points, 3))
  geometry.setAttribute('tip', new Float32BufferAttribute(tips, 1))
  const wetness = { value: startingMode === 'rain' ? 1 : 0 }
  const elapsed = { value: 0 }
  const material = new ShaderMaterial({
    uniforms: { elapsed, intensity: wetness, drift: { value: new Vector2(.7, -.22) } },
    transparent: true, depthWrite: false, toneMapped: false,
    vertexShader: `
      #include <common>
      #include <logdepthbuf_pars_vertex>
      uniform float elapsed;
      uniform vec2 drift;
      attribute float tip;
      varying float dropAlpha;
      void main() {
        vec3 span = vec3(30., 25., 30.);
        float speed = 7.9 + 3.8 * position.x;
        vec3 movement = vec3(drift.x, -speed, drift.y);
        vec3 seed = position * span;
        vec3 offset = mod(seed + movement * elapsed - cameraPosition + span * .5, span) - span * .5;
        vec3 point = cameraPosition + offset - tip * movement * (.021 + position.z * .015);
        vec4 mvPosition = viewMatrix * vec4(point, 1.);
        gl_Position = projectionMatrix * mvPosition;
        #include <logdepthbuf_vertex>
        float nearFade = smoothstep(1.0, 4.2, -mvPosition.z);
        float edgeFade = 1. - smoothstep(.76, .99, max(abs(offset.x) / 15., max(abs(offset.y) / 12.5, abs(offset.z) / 15.)));
        dropAlpha = nearFade * edgeFade * mix(.57, .12, tip);
      }
    `,
    fragmentShader: `
      #include <common>
      #include <logdepthbuf_pars_fragment>
      uniform float intensity;
      varying float dropAlpha;
      void main() {
        #include <logdepthbuf_fragment>
        gl_FragColor = vec4(.73, .86, .91, dropAlpha * intensity);
        #include <colorspace_fragment>
      }
    `,
  })
  const rain = new LineSegments(geometry, material)
  rain.frustumCulled = false
  rain.renderOrder = 5
  rain.visible = false
  scene.add(rain)
  return {
    wetness,
    get status() { return { wetness: wetness.value, streaks: rain.visible ? count : 0, seconds: elapsed.value } },
    update(mode: CampusWeather, seconds: number, reducedMotion: boolean) {
      wetness.value = advanceRainAmount(wetness.value, mode, seconds, reducedMotion)
      rain.visible = wetness.value > .01 && !reducedMotion
      if (rain.visible) elapsed.value = (elapsed.value + Math.min(.1, Math.max(0, seconds))) % 3600
    },
    dispose() { scene.remove(rain); geometry.dispose(); material.dispose() },
  }
}
