import type { InstancedMesh, Object3D } from 'three'
import tideFerry from '../shared/luma-tide-ferry.json' with { type: 'json' }
import type { SiteLayout } from '../shared/society.js'
import { walkwayFerryPosition } from '../shared/luma-pedestrian-route.js'
import { bindOutdoorPose } from './luma-outdoor-ambient.js'
import type { PlaceLibrary } from './organization-place-models.js'
import type { WalkwayPreview } from './luma-walkway-preview.js'

export const tideFerryAsset = 'luma/tide-ferry-crossing'
export const tideFerryClip = 'Cross between the tide gardens'

type FerryFrame = ReturnType<typeof walkwayFerryPosition>
type Bank = 1 | -1
const stoppedAt = (bank: Bank): FerryFrame => ({
  offset: bank * tideFerry.berthZ, south: Number(bank === 1), north: Number(bank === -1), wakeSouth: 0, wakeNorth: 0,
})
const near = (current: number, target: number, step: number) =>
  Math.abs(target - current) <= step ? target : current + Math.sign(target - current) * step

function sailEmpty(frame: FerryFrame, bank: Bank, seconds: number): FerryFrame {
  const target = stoppedAt(bank)
  if (frame.offset === target.offset) return { ...target,
    south: near(frame.south,target.south,seconds * 2.3), north: near(frame.north,target.north,seconds * 2.3) }
  if (frame.south || frame.north) return { ...frame, south: near(frame.south,0,seconds * 2.8), north: near(frame.north,0,seconds * 2.8) }
  const offset = near(frame.offset,target.offset,seconds * tideFerry.deadheadSpeed)
  const wake = Math.min(1, (tideFerry.berthZ - Math.abs(offset)) / .94)
  return { offset, south: 0, north: 0, wakeSouth: bank === -1 ? wake : 0, wakeNorth: bank === 1 ? wake : 0 }
}

export function makeTideFerries(layouts: readonly SiteLayout[], library: PlaceLibrary, objects: readonly InstancedMesh[]) {
  const rig = library.get(tideFerryAsset)?.[0]?.rig
  const fixtures = layouts.flatMap(({ floor, items }) => items.filter(item => item.asset === tideFerryAsset).map(item => ({
    key: floor + ':' + item.id, frame: stoppedAt(1), berth: 1 as Bank,
  })))
  if (!rig || !fixtures.length) return
  const pose = bindOutdoorPose(rig,objects.filter(mesh => mesh.userData.assetId === tideFerryAsset))
  if (!pose) return
  const group = (name: string) => pose.model.getObjectByName(name)
  const boat = group('TideFerryBoat')
  const ramps = ['South','North'].map(side => group('TideFerryRamp' + side))
  const wakes = ['South','North'].map(side => group('TideFerryWake' + side))
  const gates = ['South','North'].map(end => ['Left','Right'].map(side => group('FerryGate' + end + side)))
  if (!boat || [...ramps,...wakes,...gates.flat()].some(node => !node)) { pose.dispose(); return }
  const boatRest = boat.position.z
  const rampCenter = [ramps[0]!.position.z - tideFerry.rampTravel,ramps[1]!.position.z]
  const rampHeight = [ramps[0]!.position.y,ramps[1]!.position.y + tideFerry.rampRise]
  const gateCenters = gates.map((end, bank) => end.map((node, index) => ({
    node: node as Object3D, x: node!.position.x - (bank === 0 ? (index ? 1 : -1) * tideFerry.gateTravel : 0),
    direction: index ? 1 : -1,
  })))
  const byKey = new Map(fixtures.map(fixture => [fixture.key,fixture]))
  let selected = fixtures[0], waiting = false, moving = false

  function ready(key: string, bank: Bank) {
    const frame = byKey.get(key)?.frame
    return !!frame && frame.offset === bank * tideFerry.berthZ && (bank === 1 ? frame.south : frame.north) === 1
  }

  return {
    ready,
    get status() { return { count: fixtures.length, ...selected.frame, waiting, moving } },
    update(seconds: number, walk: WalkwayPreview | undefined, animate: boolean) {
      waiting = moving = false
      let changed = false
      let nearest = Infinity
      for (const [slot, fixture] of fixtures.entries()) {
        const ride = walk?.route.ferries?.find(ride => ride.key === fixture.key)
        const { frame } = fixture
        let next: FerryFrame
        if (walk && ride) {
          const { distances } = walk.route
          const start = distances[ride.segment], end = distances[ride.segment + 1]
          const distance = Math.max(0,start - walk.metres,walk.metres - end)
          if (distance < nearest) { selected = fixture; nearest = distance }
          const beforeBoarding = walk.metres <= start - tideFerry.boardingDistance + 1e-6
          const underWay = walk.metres >= start && walk.metres < end
          fixture.berth = (underWay ? frame.offset >= 0 : walk.metres < start ? ride.bank === 1 : ride.bank === -1) ? 1 : -1
          const calling = beforeBoarding && !ready(ride.key,ride.bank)
          waiting ||= calling && Math.abs(walk.metres - start + tideFerry.boardingDistance) < .005
          if (calling) next = animate && !walk.paused ? sailEmpty(frame,ride.bank,Math.min(.10,seconds)) : frame
          else next = walkwayFerryPosition(walk.route,ride,walk.metres)
          moving ||= animate && !walk.paused && (underWay || next.offset !== frame.offset)
        } else {
          next = animate ? sailEmpty(frame,fixture.berth,Math.min(.10,seconds)) : frame
          moving ||= next.offset !== frame.offset
        }
        if (next.offset === frame.offset && next.south === frame.south && next.north === frame.north &&
          next.wakeSouth === frame.wakeSouth && next.wakeNorth === frame.wakeNorth) continue
        fixture.frame = next
        boat.position.z = boatRest + next.offset - tideFerry.berthZ
        ramps[0]!.position.z = rampCenter[0] + tideFerry.rampTravel * next.south
        ramps[1]!.position.z = rampCenter[1] - tideFerry.rampTravel * next.north
        ramps[0]!.position.y = rampHeight[0] + (next.south - 1) * tideFerry.rampRise
        ramps[1]!.position.y = rampHeight[1] + (next.north - 1) * tideFerry.rampRise
        wakes[0]!.scale.setScalar(Math.max(.012,next.wakeSouth))
        wakes[1]!.scale.setScalar(Math.max(.012,next.wakeNorth))
        for (const [bank, open] of [next.south,next.north].entries()) {
          for (const gate of gateCenters[bank]) gate.node.position.x = gate.x + gate.direction * tideFerry.gateTravel * open
        }
        pose.apply(slot)
        changed = true
      }
      return changed
    },
    dispose: pose.dispose,
  }
}
