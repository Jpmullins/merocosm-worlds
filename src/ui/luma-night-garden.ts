import { AnimationMixer, Group, Vector3 } from 'three'
import type { InstancedMesh } from 'three'
import type { SiteLayout } from '../shared/society.js'
import { bindOutdoorPose } from './luma-outdoor-ambient.js'
import type { PlaceRig } from './organization-place-models.js'
import { sitePropElevation } from './luma-site-layout.js'

export const moonflowerPlanter = 'luma/meridian-moonflower-planter'
export const silkMoth = 'luma/meridian-silk-moth'
export const moonflowerClip = 'Unfurl the moonflowers'
export const mothClip = 'Silk moth wingbeat'
const mothsPerBed = 3
const visibleBedLimit = 4
const radians = Math.PI * 2

type Bed = { position: Vector3; rotation: number }
type NearbyBed = { bed: Bed; ordinal: number }

export function nightGardenBeds(layouts: readonly SiteLayout[]) {
  return layouts.flatMap(({ floor, items }) => items.filter(item => item.asset === moonflowerPlanter).map(item => ({
    position: new Vector3(item.x, floor * 7 + sitePropElevation(item.asset), item.z),
    rotation: item.rotation * Math.PI / 2,
  })))
}

export function sampleMothFlight(seconds: number, bedIndex: number, mothIndex: number, point: Vector3) {
  const time = seconds * 1.51
  const angle = time + (bedIndex * .291 + mothIndex / mothsPerBed) * radians + .126 * Math.sin(seconds * 2.23 + mothIndex)
  const radius = .98 + .16 * Math.cos(angle * 2 + mothIndex * .63)
  point.set(Math.cos(angle) * radius, .96 + mothIndex * .255 + .128 * Math.sin(angle * 1.6 + .82 * bedIndex),
    Math.sin(angle) * radius)
  return { yaw: -angle, pitch: .09 * Math.cos(angle * 1.6), bank: -.19 + .12 * Math.sin(angle * 1.8) }
}

export function makeNightGardens(planter: PlaceRig, moths: PlaceRig | undefined, beds: readonly Bed[], meshes: readonly InstancedMesh[]) {
  if (!beds.length) return
  const bloom = bindOutdoorPose(planter, meshes)
  if (!bloom) return
  const group = new Group()
  group.name = 'Meridian night gardens'
  const thorax = moths?.model.getObjectByName('MothThoraxCenter')?.getWorldPosition(new Vector3())
  const wingbeatPeriod = moths?.clip.duration ?? 1
  const slots = moths && thorax ? Array.from({ length: Math.min(beds.length, visibleBedLimit) }, () => {
    const mount = new Group()
    mount.visible = false
    group.add(mount)
    const insects = Array.from({ length: mothsPerBed }, () => {
      const pivot = new Group()
      const model = moths.model.clone()
      model.position.sub(thorax)
      pivot.add(model)
      mount.add(pivot)
      const mixer = new AnimationMixer(model)
      mixer.clipAction(moths.clip).play()
      return { pivot, model, mixer }
    })
    return { mount, insects }
  }) : []
  const lastCamera = new Vector3()
  let hadCamera: boolean | undefined
  let nearby: NearbyBed[] = []
  let openness = 0, seconds = 0, airborne = 0
  const lead = new Vector3()

  return {
    group,
    get status() {
      return { beds: beds.length, openness, airborne, seconds,
        lead: airborne ? slots[0].insects[0].pivot.getWorldPosition(lead).toArray() : undefined }
    },
    update(delta: number, dusk: boolean, dry: boolean, animate: boolean, camera?: Vector3) {
      const wanted = dusk ? 1 : 0
      const step = Math.min(Math.abs(wanted - openness), delta / planter.clip.duration)
      const next = animate ? openness + Math.sign(wanted - openness) * step : wanted
      const changed = next !== openness
      if (changed) {
        openness = next
        // Keep the authored end pose without wrapping the looping sampler.
        bloom.mixer.setTime(Math.min(openness * planter.clip.duration, planter.clip.duration - .00001))
        bloom.apply()
      }
      const flying = !!slots.length && dusk && dry && animate && openness > .58
      if (!flying) {
        if (airborne) for (const { mount } of slots) mount.visible = false
        airborne = 0
        return changed
      }
      seconds += delta
      const reselect = hadCamera !== !!camera || camera && camera.distanceToSquared(lastCamera) > 4
      if (reselect) {
        if (camera) lastCamera.copy(camera)
        hadCamera = !!camera
        nearby = beds.map((bed, ordinal) => ({ bed, ordinal, distance: camera?.distanceToSquared(bed.position) ?? 0 }))
          .sort((a, b) => a.distance - b.distance || a.ordinal - b.ordinal).slice(0, slots.length)
      }
      airborne = nearby.length * mothsPerBed
      for (const [index, { mount, insects }] of slots.entries()) {
        const active = nearby[index]
        mount.visible = !!active
        if (!active) continue
        mount.position.copy(active.bed.position)
        mount.rotation.y = active.bed.rotation
        for (const [ordinal, { pivot, mixer }] of insects.entries()) {
          const pose = sampleMothFlight(seconds, active.ordinal, ordinal, pivot.position)
          pivot.rotation.set(pose.pitch, pose.yaw, pose.bank, 'YXZ')
          pivot.scale.setScalar(.71 + .072 * ordinal)
          mixer.setTime((seconds * (1.04 + ordinal * .073) + ordinal * .131 + active.ordinal * .23) % wingbeatPeriod)
        }
      }
      return changed
    },
    dispose() {
      bloom.dispose()
      for (const { insects } of slots) for (const { mixer, model } of insects) {
        mixer.stopAllAction()
        mixer.uncacheRoot(model)
      }
    },
  }
}
