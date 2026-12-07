import type { InstancedMesh, Object3D } from 'three'
import skyGarden from '../shared/luma-sky-garden.json' with { type: 'json' }
import type { SiteLayout } from '../shared/society.js'
import { walkwayLiftPosition } from '../shared/luma-pedestrian-route.js'
import { bindOutdoorPose } from './luma-outdoor-ambient.js'
import type { PlaceLibrary } from './organization-place-models.js'
import type { WalkwayPreview } from './luma-walkway-preview.js'

export const skyLift = 'luma/sky-garden-lift'
export const skyLiftClip = 'Ride the garden lift'

const doorGroups = [['Ground', 'Front'], ['Garden', 'Back']] as const

export function makeSkyGardenLifts(layouts: readonly SiteLayout[], library: PlaceLibrary, objects: readonly InstancedMesh[]) {
  const rig = library.get(skyLift)?.[0]?.rig
  const fixtures = layouts.flatMap(({ floor, items }) => items.filter(item => item.asset === skyLift).map(item => ({
    key: floor + ':' + item.id, height: 0, lower: 0, upper: 0, returnHeight: 0,
  })))
  if (!rig || !fixtures.length) return
  const pose = bindOutdoorPose(rig, objects.filter(mesh => mesh.userData.assetId === skyLift))
  if (!pose) return
  const cabin = pose.model.getObjectByName('SkyLiftCabin')
  const weight = pose.model.getObjectByName('SkyLiftCounterweight')
  const doors = doorGroups.map(groups => groups.flatMap(label => ['Left', 'Right'].map((side, index) => ({
    node: pose.model.getObjectByName('SkyLift' + label + side), travel: (index ? 1 : -1) * skyGarden.doorTravel,
  }))))
  if (!cabin || !weight || doors.some(group => group.some(door => !door.node))) { pose.dispose(); return }
  const baseCabin = cabin.position.y, baseWeight = weight.position.y
  const stops = doors.map(group => group.map(({ node, travel }) => ({
    node: node as Object3D, rest: node!.position.x, travel,
  })))
  let selected = 0, moving = false
  return {
    get status() {
      const { height, lower, upper } = fixtures[selected]
      return { count: fixtures.length, height, lower, upper, moving }
    },
    update(seconds: number, walk: WalkwayPreview | undefined, animate: boolean) {
      const rides = walk?.route.lifts
      let changed = false, nearest = Infinity
      moving = false
      for (const [slot, fixture] of fixtures.entries()) {
        const ride = rides?.find(ride => ride.key === fixture.key)
        if (ride && walk) {
          const { points, distances } = walk.route
          const start = distances[ride.segment], end = distances[ride.segment + 1]
          const distance = Math.max(0, start - walk.metres, walk.metres - end)
          if (distance < nearest) { selected = slot; nearest = distance }
          const landing = points[ride.segment + Number(walk.metres >= end)]
          fixture.returnHeight = landing.y > ride.baseY + .1 ? skyGarden.rise : 0
          moving ||= animate && !walk.paused && walk.metres >= start && walk.metres < end
        }
        const difference = fixture.returnHeight - fixture.height
        const step = animate ? Math.min(Math.abs(difference), Math.min(seconds, .1) * skyGarden.rideSpeed) : Math.abs(difference)
        if (!ride && animate && step > 0) moving = true
        const next = ride && walk ? walkwayLiftPosition(walk.route, ride, walk.metres)
          : { height: fixture.height + Math.sign(difference) * step, lower: 0, upper: 0 }
        if (next.height === fixture.height && next.lower === fixture.lower && next.upper === fixture.upper) continue
        fixture.height = next.height
        fixture.lower = next.lower
        fixture.upper = next.upper
        cabin.position.y = baseCabin + next.height
        weight.position.y = baseWeight - next.height
        for (const [index, opening] of [next.lower, next.upper].entries()) {
          for (const { node, rest, travel } of stops[index]) node.position.x = rest + travel * opening
        }
        pose.apply(slot)
        changed = true
      }
      return changed
    },
    dispose: pose.dispose,
  }
}
