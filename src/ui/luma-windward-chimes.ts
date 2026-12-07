import { worldAssetUrl } from './world-asset-url.js'
import { MathUtils, Vector3 } from 'three'
import type { Camera, InstancedMesh } from 'three'
import score from '../shared/luma-windward-chimes.json' with { type: 'json' }
import type { PlaceLibrary } from './organization-place-models.js'
import { bindOutdoorPose } from './luma-outdoor-ambient.js'

export const windwardChimes = 'luma/windward-chimes'
export const windwardChimeClip = 'Listen to the breeze'
export const windwardChimePeriod = (score.lastFrame - 1) / score.fps
const cues = score.strikes.map(({ frame, note }) => ({ time: (frame - 1) / score.fps, note }))

export function chimeNotesCrossed(from: number, travel: number, play: (note: number) => void) {
  const end = from + travel
  for (const { time, note } of cues) if (from < time && time <= end) play(note)
  if (end >= windwardChimePeriod) {
    for (const { time, note } of cues) if (time <= end - windwardChimePeriod) play(note)
  }
}

export function makeWindwardChimes(library: PlaceLibrary, meshes: readonly InstancedMesh[]) {
  const rig = library.get(windwardChimes)?.[0]?.rig
  const parts = meshes.filter(mesh => mesh.userData.assetId === windwardChimes)
  const pose = rig && parts.length ? bindOutdoorPose(rig, parts) : undefined
  if (!pose || !rig) return
  const phases = Array.from({ length: Math.min(4, pose.slots.length) }, (_, phase) => ({ offset: 1.93 * phase, slots: [] as number[] }))
  const points = pose.slots.map((matrix, slot) => {
    phases[slot % phases.length].slots.push(slot)
    return new Vector3(0, (score.strikerHeight - rig.origin.y) / rig.footprint, 0).applyMatrix4(matrix)
  })
  let clock = 0, strikes = 0
  const move = (offset: number, slots: number[]) => {
    pose.mixer.setTime((clock + offset) % windwardChimePeriod)
    pose.apply(slots)
  }
  for (const { offset, slots } of phases) move(offset, slots)

  return {
    get status() { return { count: points.length, phase: clock, strikes } },
    update(seconds: number, wind: number, animate: boolean, ring?: (note: number, point: Vector3) => void) {
      if (!animate || wind < .35) return false
      const travel = MathUtils.clamp(seconds, 0, .1) * Math.min(1.45, .53 + wind * .135)
      if (!travel) return false
      for (const { offset, slots } of phases) {
        chimeNotesCrossed((clock + offset) % windwardChimePeriod, travel, note => {
          strikes += slots.length
          if (ring) for (const slot of slots) ring(note, points[slot])
        })
      }
      clock = (clock + travel) % windwardChimePeriod
      for (const { offset, slots } of phases) move(offset, slots)
      return true
    },
    dispose: pose.dispose,
  }
}

export function chimeStereo(distance: number, lateral: number) {
  const audible = MathUtils.clamp((18 - distance) / 15, 0, 1)
  return { volume: audible * audible, pan: MathUtils.clamp(lateral / Math.max(distance, 2) * 1.26, -1, 1) }
}

export function makeWindwardChimeAudio() {
  const context = new AudioContext()
  const master = context.createGain()
  master.gain.value = .32
  master.connect(context.destination)
  const requests = new AbortController()
  const base = worldAssetUrl('luma-audio/')
  const clips = score.notes.map(async ({ file }) => {
    const url = new URL(file, base)
    const response = await fetch(url, { signal: requests.signal })
    if (!response.ok && !(url.protocol === 'file:' && response.status === 0)) throw new Error('The chime recordings could not load.')
    return context.decodeAudioData(await response.arrayBuffer())
  })
  let notes: AudioBuffer[] = [], voices = 0, audible = true
  const relative = new Vector3(), right = new Vector3()
  return {
    ready: Promise.all([context.resume(), Promise.all(clips)]).then(([, buffers]) => { notes = buffers }),
    listen(on: boolean) {
      if (audible === on) return
      audible = on
      master.gain.setTargetAtTime(on ? .32 : 0, context.currentTime, .04)
    },
    play(note: number, source: Vector3, camera: Camera) {
      if (!audible || !notes[note] || context.state !== 'running' || voices >= 10) return
      relative.copy(source).sub(camera.position)
      right.setFromMatrixColumn(camera.matrixWorld, 0).normalize()
      const { volume, pan } = chimeStereo(relative.length(), relative.dot(right))
      if (volume < .005) return
      const sample = context.createBufferSource()
      const direction = context.createStereoPanner(), level = context.createGain()
      sample.buffer = notes[note]
      direction.pan.value = pan
      level.gain.value = volume
      sample.connect(direction).connect(level).connect(master)
      voices++
      sample.onended = () => { voices--; sample.disconnect(); direction.disconnect(); level.disconnect() }
      sample.start()
    },
    dispose() {
      requests.abort()
      master.disconnect()
      if (context.state !== 'closed') void context.close().catch(() => {})
    },
  }
}
