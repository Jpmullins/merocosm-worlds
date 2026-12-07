import type { InstancedMesh } from 'three'
import { nearestSurveyYard, surveyPadKey } from './luma-flight-yard.js'
import type { SurveyDock, SurveyPadPosition } from './luma-flight-yard.js'
import { bindOutdoorPose } from './luma-outdoor-ambient.js'
import type { PlaceRig } from './organization-place-models.js'
import type { SurveySample } from './luma-survey-samples.js'

export const returnScanner = 'luma/survey-return-scanner'
export const inspectionClip = 'Cassette inspection'

type ReceivingYard = {
  padKeys: string[]
  slots: number[]
  seen: Set<string>
  docks: (SurveyDock | undefined)[]
  elapsed?: number
}
const parked = (dock: SurveyDock | undefined) => dock?.mode === 'ready' || dock?.mode === 'charge' || dock?.mode === 'standby'

/** Play one inspection per delivered batch at its home yard, using shared moving mesh batches. */
export function makeSurveyReceivingStations(rig: PlaceRig, positions: readonly SurveyPadPosition[], meshes: readonly InstancedMesh[]) {
  if (!positions.length) return
  const pose = bindOutdoorPose(rig, meshes)
  if (!pose) return
  const yards = new Map<string, ReceivingYard>()
  let previousDocks: readonly SurveyDock[] | undefined
  let completed = 0

  return {
    get status() {
      let linked = 0, active = 0, latestSeconds = 0
      for (const yard of yards.values()) {
        linked += yard.slots.length
        if (yard.elapsed === undefined) continue
        active += yard.slots.length
        latestSeconds = Math.max(latestSeconds, yard.elapsed)
      }
      return { stations: positions.length, linked, active, completed, latestSeconds }
    },
    connect(pads: readonly (readonly SurveyPadPosition[])[]) {
      yards.clear()
      completed = 0
      previousDocks = undefined
      positions.forEach((position, slot) => {
        const assigned = nearestSurveyYard(position, pads)
        if (!assigned) return
        const key = surveyPadKey(assigned[0])
        const yard = yards.get(key) ?? { padKeys: assigned.map(surveyPadKey), slots: [], seen: new Set<string>(), docks: [] }
        yard.slots.push(slot)
        yards.set(key, yard)
      })
    },
    update(seconds: number, animate: boolean, docks: readonly SurveyDock[] = [], samples: readonly SurveySample[] = []) {
      if (!yards.size) return false
      if (previousDocks !== docks) {
        const byPad = new Map(docks.map(dock => [surveyPadKey(dock.pad), dock]))
        for (const yard of yards.values()) yard.docks = yard.padKeys.map(key => byPad.get(key))
        previousDocks = docks
      }
      const arrivals = new Map<string, string[]>()
      for (const sample of samples) {
        if (!sample.originPad || sample.progress < 1) continue
        const ids = arrivals.get(sample.originPad) ?? []
        ids.push(sample.id)
        arrivals.set(sample.originPad, ids)
      }
      let changed = false
      for (const [key, yard] of yards) {
        const arrivalsAtYard = arrivals.get(key)
        if (!arrivalsAtYard) yard.seen.clear()
        else if (yard.elapsed === undefined && arrivalsAtYard.some(id => !yard.seen.has(id)) && yard.docks.every(parked)) {
          for (const id of arrivalsAtYard) yard.seen.add(id)
          yard.elapsed = 0
        }
        if (yard.elapsed === undefined || !animate || seconds <= 0) continue
        yard.elapsed += seconds
        const finished = yard.elapsed >= rig.clip.duration
        pose.mixer.setTime(finished ? 0 : yard.elapsed)
        for (const slot of yard.slots) pose.apply(slot)
        if (finished) {
          completed += yard.slots.length
          yard.elapsed = undefined
        }
        changed = true
      }
      return changed
    },
    dispose: pose.dispose,
  }
}
