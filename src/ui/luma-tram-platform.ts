import { Group, Vector3 } from 'three'
import equipment from '../shared/luma-tram-platform.json' with { type: 'json' }
import { tramPlatformOffset } from './luma-tram-route.js'
import type { TramLine, TramPhase, TramPose } from './luma-tram-route.js'
import { siteMountHeight } from './luma-site-layout.js'

export const boardingGateAsset = 'luma/tram-boarding-gate'
export const platformSignalAsset = 'luma/tram-platform-signal'
const indications = { wait: 0, arriving: 1, board: 2, closing: 3 } as const
type Indication = keyof typeof indications
export type PlatformService = { pose: TramPose; phase: TramPhase; stopId: string }
const localXAxis = new Vector3(1, 0, 0)
const quarterTurn = Math.PI / 2
const signalTurnSeconds = .38

function onPlatform(track: TramLine['ends'][number], yaw: number, model: Group, side: number, along: number, turn = 0) {
  const x = side - tramPlatformOffset, cos = Math.cos(yaw), sin = Math.sin(yaw)
  model.position.set(track.x + cos * x + sin * along, track.floor * 7 + siteMountHeight + equipment.deck,
    track.z - sin * x + cos * along)
  model.rotation.y = yaw + turn * quarterTurn
}

export function makeTramPlatforms(gate: Group, signal: Group, lines: readonly TramLine[]) {
  const group = new Group()
  group.name = 'Tram boarding equipment'
  const platforms = new Map(lines.map(line => [line.id, line.ends.map(stop => {
    const yaw = line.yaw + (stop.doors === 'Right' ? Math.PI : 0)
    const fence = gate.clone(true), mast = signal.clone(true)
    fence.name = 'Boarding gate at ' + stop.name
    mast.name = 'Arrival sign at ' + stop.name
    onPlatform(stop, yaw, fence, equipment.gate.side, equipment.gate.along)
    onPlatform(stop, yaw, mast, equipment.signal.side, equipment.signal.along, equipment.signal.turn)
    const leaves = ['BoardingGateFront', 'BoardingGateRear'].map((label, index) => {
      const leaf = fence.getObjectByName(label)
      if (!leaf) throw new Error('Missing platform gate joint ' + label)
      // Blender's negative Y points along positive local Z in the exported model.
      return { leaf, closed: leaf.position.z, direction: index === 0 ? 1 : -1 }
    })
    const drum = mast.getObjectByName('BoardingSignalDrum')
    if (!drum) throw new Error('Missing arrival sign roller')
    group.add(fence, mast)
    return { stop, leaves, drum, opening: -1, indication: undefined as Indication | undefined, angle: 0,
      from: 0, target: 0, elapsed: signalTurnSeconds }
  })]))

  return {
    group,
    get status() {
      return [...platforms.values()].flatMap(stations => stations.map(({ stop, opening, indication, elapsed }) => ({
        id: stop.id, opening, indication, turning: elapsed < signalTurnSeconds,
      })))
    },
    update(id: string, { pose, phase, stopId }: PlatformService, seconds: number, animate: boolean) {
      for (const station of platforms.get(id) ?? []) {
        const { stop } = station
        const leaving = phase === 'closing' && stop.id !== stopId
        const here = phase !== 'closing' && phase !== 'travelling' && stop.id === stopId
        let opening = 0
        if (here || leaving) {
          const clearance = leaving ? .32 : .42
          opening = Math.max(0, Math.min(1, (pose.doorOpening - clearance) / (1 - clearance)))
        }
        if (station.opening !== opening) {
          for (const { leaf, closed, direction } of station.leaves) leaf.position.z = closed + direction * equipment.gate.slide * opening
          station.opening = opening
        }
        const approaching = phase === 'travelling' && stop.id === stopId && Math.hypot(stop.x - pose.x, stop.z - pose.z) < 14
        const indication = leaving ? 'closing' : here && phase !== 'opening' ? 'board' : here || approaching ? 'arriving' : 'wait'
        if (station.indication !== indication) {
          const target = indications[indication] * quarterTurn
          const delta = target - station.angle
          station.from = station.angle
          station.target = station.angle + Math.atan2(Math.sin(delta), Math.cos(delta))
          station.elapsed = station.indication === undefined ? signalTurnSeconds : 0
          station.indication = indication
          if (station.elapsed === signalTurnSeconds) {
            station.angle = target
            station.drum.quaternion.setFromAxisAngle(localXAxis, station.angle)
          }
        }
        if (station.elapsed === signalTurnSeconds) continue
        station.elapsed = animate ? Math.min(signalTurnSeconds, station.elapsed + Math.max(0, seconds)) : signalTurnSeconds
        const t = station.elapsed / signalTurnSeconds
        station.angle = t === 1 ? indications[indication] * quarterTurn
          : station.from + (station.target - station.from) * t * t * (3 - 2 * t)
        station.drum.quaternion.setFromAxisAngle(localXAxis, station.angle)
      }
    },
  }
}
