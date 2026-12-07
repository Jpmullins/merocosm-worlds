import { AnimationMixer, Box3, DoubleSide, Group, Mesh, PlaneGeometry, ShaderMaterial, Vector3 } from 'three'
import type { SiteLayout } from '../shared/society.js'
import creek from '../shared/luma-alder-run.json' with { type: 'json' }
import design from '../shared/luma-alder-heron.json' with { type: 'json' }
import { alderWaterCuts, onCanalWater } from './luma-site-layout.js'
import { makeNearbyWildlife } from './luma-nearby-wildlife.js'
import type { PlaceRig } from './organization-place-models.js'

export const alderHeron = 'luma/alder-blue-heron'
export const heronShelf = 'luma/alder-heron-shelf'
export const heronClip = design.clip
export const heronPreview = 'alder-heron-shallows'
const range = 42
const limit = 6
const phaseStep = 2.85
const up = new Vector3(0, 1, 0)
export type HeronStrike = { position: Vector3; elapsed: number; floor: number }

function strikePoint(rig: Pick<PlaceRig, 'model' | 'clip'>) {
  const sample = rig.model.clone()
  const tip = sample.getObjectByName('HeronBeakTip')
  if (!tip) return
  const mixer = new AnimationMixer(sample)
  mixer.clipAction(rig.clip).play()
  mixer.setTime(design.strike)
  const point = tip.getWorldPosition(new Vector3())
  mixer.stopAllAction()
  mixer.uncacheRoot(sample)
  return point
}

function ripple(plane: PlaneGeometry) {
  const material = new ShaderMaterial({
    transparent: true, depthWrite: false, side: DoubleSide,
    uniforms: { age: { value: 0 } },
    vertexShader: `
      varying vec2 surface;
      void main() {
        surface = uv;
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.);
      }
    `,
    fragmentShader: `
      uniform float age;
      varying vec2 surface;
      void main() {
        vec2 point = (surface - .5) * vec2(2., 2.13);
        float r = length(point);
        float first = .075 + .71 * age;
        float second = max(0., first - .17);
        float crest = 1. - smoothstep(.015, .044, abs(r - first));
        float echo = (1. - smoothstep(.012, .036, abs(r - second))) * smoothstep(.20, .32, age);
        float breaks = .56 + .44 * sin(atan(point.y, point.x) * 12. + age * 8.);
        float edge = .26 + .74 * smoothstep(-.7, .9, breaks);
        float fade = (1. - smoothstep(.42, 1., age)) * smoothstep(0., .08, age);
        gl_FragColor = vec4(.67, .83, .77, (crest * .66 + echo * .31) * edge * fade);
        #include <colorspace_fragment>
      }
    `,
  })
  const ring = new Mesh(plane, material)
  ring.name = 'Ripples from the heron strike'
  ring.rotation.x = -Math.PI / 2
  ring.visible = false
  ring.renderOrder = 2
  return ring
}

export function makeAlderHerons(rig: Pick<PlaceRig, 'model' | 'clip'>, layouts: readonly SiteLayout[]) {
  const water = alderWaterCuts(layouts)
  const perches = layouts.flatMap(({ floor, items }) => items.filter(item =>
    item.asset === heronShelf && onCanalWater(water, floor, item.x, item.z)).map(item => ({
    position: new Vector3(item.x, floor * 7 + creek.bed + design.shelfHeight, item.z),
    rotation: item.rotation * Math.PI / 2,
    waterY: floor * 7 + creek.waterLevel + .011,
    floor,
  })))
  const wildlife = makeNearbyWildlife(rig, perches, {
    anchor: 'HeronBreast', groupName: 'Wading Alder herons', radius: range, limit, phaseStep,
  })
  if (!wildlife) return
  const point = strikePoint(rig)
  if (!point) { wildlife.dispose(); return }

  const plane = new PlaneGeometry(1.25, 1.25)
  const group = new Group()
  group.name = 'Alder wading shelves'
  group.add(wildlife.group)
  const strikes = Array.from({ length: Math.min(limit, perches.length) }, () => ripple(plane))
  const splashFrames = strikes.map(ring => ({ position: ring.position, elapsed: 0, floor: 0 }))
  const activeStrikes: HeronStrike[] = []
  group.add(...strikes)
  const contact = new Vector3()
  const perch = perches[0]
  const previewBounds = new Box3().setFromCenterAndSize(perch.position.clone().add(new Vector3(0, .38, .11)),
    new Vector3(3.39, 1.93, 3.69))
  previewBounds.min.y = perch.position.y - design.shelfHeight
  let rings = 0

  return {
    group,
    previewBounds,
    get activeStrikes(): readonly HeronStrike[] { return activeStrikes },
    get status() { return { ...wildlife.status, rings } },
    tick(seconds: number, camera?: Vector3) {
      wildlife.tick(seconds, camera)
      rings = 0
      activeStrikes.length = 0
      for (const ring of strikes) ring.visible = false
      wildlife.visitVisible((index, ordinal, phase) => {
        const age = (phase - design.strike) / design.rippleSeconds
        if (age < 0 || age >= 1) return
        const { position, rotation, waterY, floor } = perches[ordinal]
        contact.copy(point).applyAxisAngle(up, rotation).add(position)
        const ring = strikes[index]
        ring.position.set(contact.x, waterY, contact.z)
        ring.material.uniforms.age.value = age
        ring.visible = true
        const splash = splashFrames[index]
        splash.elapsed = phase - design.strike
        splash.floor = floor
        activeStrikes.push(splash)
        rings++
      })
    },
    dispose() {
      wildlife.dispose()
      plane.dispose()
      for (const ring of strikes) ring.material.dispose()
    },
  }
}
