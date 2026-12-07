import { AnimationMixer, Group, Vector3 } from 'three'
import form from '../shared/luma-alder-cableway.json' with { type: 'json' }
import type { PlaceRig } from './organization-place-models.js'

export const alderCableway = 'luma/alder-cableway'
export const alderCabin = 'luma/alder-cable-cabin'
export const cablewayOrigin = 'CablewayOrigin'
export const boardingClip = 'Boarding doors'
export const cablewaySeconds = 2 * (form.boardingSeconds + form.travelSeconds)
const halfCycle = cablewaySeconds / 2
const emptySites: readonly { site: CablewaySite; ordinal: number }[] = []
type CablewaySite = { position: Vector3; rotation: number }

export function sampleCableway(seconds: number) {
  const elapsed = seconds % cablewaySeconds
  const rising = elapsed < halfCycle
  const phase = elapsed % halfCycle
  const docked = phase < form.boardingSeconds
  const travel = Math.max(0, (phase - form.boardingSeconds) / form.travelSeconds)
  const eased = travel * travel * (3 - 2 * travel)
  return { fraction: rising ? eased : 1 - eased, docked, doorTime: docked ? phase / form.boardingSeconds : 0 }
}

export function cableGuideAt(lane: number, fraction: number, target: Vector3) {
  const deck = form.lowerDeck + (form.upperDeck - form.lowerDeck) * fraction
  const sag = form.sag * 4 * fraction * (1 - fraction)
  return target.set(lane, deck - form.cabinFloor + form.hangerHeight - sag, form.span * (fraction - .5))
}

export function makeCableways(rig: Pick<PlaceRig, 'model' | 'clip'>, sites: readonly CablewaySite[]) {
  if (!sites.length) return
  const hanger = rig.model.getObjectByName('CableCabinSuspension')
  if (!hanger) return
  const suspension = hanger.getWorldPosition(new Vector3())
  const group = new Group()
  group.name = 'Alder canopy cableways'
  const slots = Array.from({ length: Math.min(sites.length, 4) }, () => {
    const station = new Group()
    group.add(station)
    station.visible = false
    const cabins = form.lanes.map(lane => {
      const pivot = new Group()
      const model = rig.model.clone()
      model.position.sub(suspension)
      pivot.add(model)
      station.add(pivot)
      const mixer = new AnimationMixer(model)
      mixer.clipAction(rig.clip).play()
      return { lane, pivot, model, mixer, doorTime: -1 }
    })
    return { station, cabins }
  })
  let active = emptySites
  const lastCamera = new Vector3()
  let usedCamera: boolean | undefined
  let previous = -1
  let phase: ReturnType<typeof sampleCableway> | undefined
  const position = new Vector3()

  function tick(seconds: number, camera?: Vector3) {
    const reselect = usedCamera !== !!camera || camera && camera.distanceToSquared(lastCamera) > 4
    if (reselect) {
      if (camera) lastCamera.copy(camera)
      usedCamera = !!camera
      active = sites.map((site, ordinal) => ({ site, ordinal, distance: camera?.distanceToSquared(site.position) ?? 0 }))
        .sort((a, b) => a.distance - b.distance || a.ordinal - b.ordinal)
        .slice(0, slots.length)
    }
    if (!reselect && seconds === previous) return
    previous = seconds
    for (const [index, slot] of slots.entries()) {
      const current = active[index]
      slot.station.visible = !!current
      if (!current) continue
      if (reselect) {
        slot.station.position.copy(current.site.position)
        slot.station.rotation.y = current.site.rotation
      }
      const time = seconds + current.ordinal * 5.1
      const pose = sampleCableway(time)
      if (index === 0) phase = pose
      for (const [laneIndex, cabin] of slot.cabins.entries()) {
        const progress = laneIndex === 0 ? pose.fraction : 1 - pose.fraction
        cableGuideAt(cabin.lane, progress, cabin.pivot.position)
        cabin.pivot.rotation.z = Math.sin(time * 1.27 + laneIndex * 1.21) * Math.sin(Math.PI * progress) * .027
        if (cabin.doorTime === pose.doorTime) continue
        cabin.doorTime = pose.doorTime
        cabin.mixer.setTime(pose.doorTime * rig.clip.duration)
      }
    }
  }

  return {
    group, tick,
    get status() {
      const lead = active.length ? slots[0].cabins[0].pivot.getWorldPosition(position).toArray() : undefined
      return { lines: sites.length, cabins: active.length * form.lanes.length, seconds: previous, lead, phase: lead && phase }
    },
    dispose() {
      for (const slot of slots) for (const { mixer, model } of slot.cabins) {
        mixer.stopAllAction()
        mixer.uncacheRoot(model)
      }
    },
  }
}
