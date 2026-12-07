import { MathUtils, Vector3 } from 'three'
import type { InstancedMesh } from 'three'
import type { SiteLayout } from '../shared/society.js'
import dimensions from '../shared/luma-survey-uplink.json' with { type: 'json' }
import type { SurveyRelayStatus } from './luma-campus-survey.js'
import type { SurveyPadPosition } from './luma-flight-yard.js'
import { bindOutdoorPose } from './luma-outdoor-ambient.js'
import { siteMountHeight } from './luma-site-layout.js'
import type { PlaceLibrary } from './organization-place-models.js'

export const surveyUplinkAsset = 'luma/survey-uplink'
export const surveyUplinkClip = 'Acquire and track the relay'
const parkedElevation = .18
const controllerReach = 24
const azimuthAxis = new Vector3(0, 1, 0), pitchAxis = new Vector3(1, 0, 0)
type GroundUplink = SurveyPadPosition & { id: string; y: number }
export type SurveyUplinkSight = { station: GroundUplink; phase: SurveyRelayStatus['phase'];
  relay: Readonly<Pick<Vector3, 'x' | 'y' | 'z'>> }

function uplinkStations(layouts: readonly SiteLayout[]) {
  return layouts.flatMap(({ floor, items }) => items.filter(item => item.asset === surveyUplinkAsset).map(item => ({
    id: item.id, x: item.x, z: item.z, floor, y: floor * 7 + siteMountHeight + dimensions.pivotHeight,
    turn: item.rotation * Math.PI / 2,
  })))
}

/** Associate an uplink with the selected hangar if the station is on its floor and near its apron. */
export function nearestSurveyUplink(layouts: readonly SiteLayout[], controller: SurveyPadPosition): GroundUplink | undefined {
  let nearest: GroundUplink | undefined
  let distance = controllerReach
  for (const { turn: _turn, ...station } of uplinkStations(layouts)) {
    if (station.floor !== controller.floor) continue
    const next = Math.hypot(station.x - controller.x, station.z - controller.z)
    if (next > distance || next === distance && nearest && station.id.localeCompare(nearest.id) >= 0) continue
    nearest = station
    distance = next
  }
  return nearest
}

const faceFor: Record<SurveyRelayStatus['phase'], number> = {
  ready: 0, positioning: 1, online: 2, interrupted: 3, returning: 3, complete: 0,
}
const wrapped = (angle: number) => Math.atan2(Math.sin(angle), Math.cos(angle))
const follow = (current: number, goal: number, blend: number) => {
  const travel = wrapped(goal - current)
  return Math.abs(travel) < .001 || blend === 1 ? goal : wrapped(current + travel * blend)
}

export function makeSurveyUplink(layouts: readonly SiteLayout[], library: PlaceLibrary, meshes: readonly InstancedMesh[]) {
  const rig = library.get(surveyUplinkAsset)?.[0]?.rig
  const stations = uplinkStations(layouts)
  const parts = meshes.filter(mesh => mesh.userData.assetId === surveyUplinkAsset)
  const pose = rig && stations.length && parts.length ? bindOutdoorPose(rig, parts) : undefined
  if (!pose) return
  const azimuth = pose.model.getObjectByName('UplinkAzimuth'), pitch = pose.model.getObjectByName('UplinkElevation')
  const drum = pose.model.getObjectByName('UplinkStatus')
  if (!azimuth || !pitch || !drum) { pose.dispose(); return }
  const fixtures = stations.map(station => ({ ...station, initialized: false,
    yaw: 0, elevation: parkedElevation, face: 0, phase: 'ready' as SurveyRelayStatus['phase'] }))
  let selected = -1
  return {
    get status() {
      const lead = fixtures[selected] ?? fixtures[0]
      return { stations: fixtures.length, station: selected < 0 ? undefined : lead.id, phase: lead.phase,
        azimuth: wrapped(lead.yaw + lead.turn), elevation: lead.elevation }
    },
    update(seconds: number, live: SurveyUplinkSight | undefined, animate: boolean) {
      selected = live ? fixtures.findIndex(({ id, floor }) => id === live.station.id && floor === live.station.floor) : -1
      const dt = MathUtils.clamp(seconds, 0, .1)
      let changed = false
      for (const [slot, fixture] of fixtures.entries()) {
        const sight = slot === selected ? live : undefined
        const phase = sight?.phase ?? 'ready'
        const target = sight && (phase === 'online' || phase === 'positioning') ? sight.relay : undefined
        const x = target ? target.x - fixture.x : 0, z = target ? target.z - fixture.z : 0
        const toRelay = target ? target.y - fixture.y : 0
        const heading = target ? wrapped(Math.atan2(x, z) - fixture.turn) : 0
        const elevation = target ? MathUtils.clamp(Math.atan2(toRelay, Math.hypot(x, z)), 0, 1.47) : parkedElevation
        const blend = animate && fixture.initialized ? 1 - Math.exp(-dt * 4.1) : 1
        const yaw = follow(fixture.yaw, heading, blend)
        const tilt = follow(fixture.elevation, elevation, blend)
        const face = follow(fixture.face, faceFor[phase] * Math.PI / 2, animate && fixture.initialized ? 1 - Math.exp(-dt * 9) : 1)
        fixture.phase = phase
        if (fixture.initialized && yaw === fixture.yaw && tilt === fixture.elevation && face === fixture.face) continue
        fixture.yaw = yaw
        fixture.elevation = tilt
        fixture.face = face
        fixture.initialized = true
        azimuth.quaternion.setFromAxisAngle(azimuthAxis, yaw)
        pitch.quaternion.setFromAxisAngle(pitchAxis, -tilt)
        drum.quaternion.setFromAxisAngle(pitchAxis, face)
        pose.apply(slot)
        changed = true
      }
      return changed
    },
    dispose: pose.dispose,
  }
}
