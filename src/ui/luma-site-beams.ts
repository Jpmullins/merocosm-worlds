import { AdditiveBlending, Color, CylinderGeometry, DoubleSide, Group, Mesh, ShaderMaterial, SpotLight, Vector3 } from 'three'
import type { BeaconEmitter } from './luma-outdoor-ambient.js'

const beamBudget = 2
const reach = 37
const divergence = .065

/** Follow the lantern's Blender markers with a light and a soft air-scatter envelope. */
export function makeSiteBeams(emitters: readonly BeaconEmitter[]) {
  if (!emitters.length) return
  const group = new Group()
  group.name = 'Harbor navigation beams'
  group.visible = false
  const geometry = new CylinderGeometry(1, .018, 1, 24, 4, true).translate(0, .5, 0)
  const material = new ShaderMaterial({
    transparent: true, depthWrite: false, side: DoubleSide, blending: AdditiveBlending, toneMapped: false,
    uniforms: { strength: { value: 0 }, tint: { value: new Color('#ffd4a0') } },
    vertexShader: `
      varying vec3 viewNormal;
      varying vec3 towardViewer;
      varying float along;
      void main() {
        vec4 point = modelViewMatrix * vec4(position, 1.);
        viewNormal = normalize(normalMatrix * normal);
        towardViewer = -point.xyz;
        along = position.y;
        gl_Position = projectionMatrix * point;
      }
    `,
    fragmentShader: `
      uniform float strength;
      uniform vec3 tint;
      varying vec3 viewNormal;
      varying vec3 towardViewer;
      varying float along;
      void main() {
        float across = pow(abs(dot(normalize(viewNormal), normalize(towardViewer))), 1.65);
        float falloff = smoothstep(0., .034, along) * (1. - smoothstep(.27, 1., along));
        gl_FragColor = vec4(tint, strength * across * falloff * .135);
        #include <colorspace_fragment>
      }
    `,
  })
  material.forceSinglePass = true
  const beams = Array.from({ length: Math.min(beamBudget, emitters.length) }, () => {
    const light = new SpotLight('#ffd8ab', 0, reach, divergence, .72)
    const haze = new Mesh(geometry, material)
    haze.frustumCulled = false
    haze.scale.set(Math.tan(divergence) * reach, reach, Math.tan(divergence) * reach)
    group.add(light, light.target, haze)
    return { light, haze }
  })
  const ranked = emitters.map(emitter => ({ emitter, distance: 0 }))
  const origin = new Vector3(), target = new Vector3(), direction = new Vector3(), up = new Vector3(0, 1, 0)
  return {
    group,
    get status() { return { fixtures: emitters.length, active: group.visible ? beams.length : 0 } },
    update(view: Vector3, strength: number, rain = 0) {
      group.visible = strength > .01
      if (!group.visible) return
      material.uniforms.strength.value = strength * (.80 + .92 * rain)
      if (ranked.length > beams.length) {
        for (const entry of ranked) entry.distance = entry.emitter.center.distanceToSquared(view)
        ranked.sort((a, b) => a.distance - b.distance)
      }
      beams.forEach(({ light, haze }, slot) => {
        ranked[slot].emitter.sample(origin, target)
        direction.subVectors(target, origin).normalize()
        light.position.copy(origin)
        light.target.position.copy(origin).addScaledVector(direction, reach)
        light.intensity = 840 * strength
        haze.position.copy(origin)
        haze.quaternion.setFromUnitVectors(up, direction)
      })
    },
    dispose() {
      geometry.dispose()
      material.dispose()
      for (const { light } of beams) light.dispose()
    },
  }
}
