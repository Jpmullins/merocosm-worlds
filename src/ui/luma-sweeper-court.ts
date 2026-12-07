import { CatmullRomCurve3, Group, MathUtils, Mesh, Vector3 } from 'three'
import design from '../shared/luma-sweeper-court.json' with { type: 'json' }
import { turnSiteOffset } from '../shared/luma-site-presets.js'
import type { SiteTurn } from '../shared/luma-site-presets.js'
import type { SiteLayout, SiteProp } from '../shared/society.js'
import type { PlaceRig } from './organization-place-models.js'

export const sweeperAsset = 'luma/pebble-sweeper'
export const sweeperClip = 'Sweep and inspect'
export const sweeperCourt = 'luma/sweeper-court'
export const sweeperDock = 'luma/pebble-charging-dock'

type CourtPoint = { x: number; y: number; z: number; floor: number }
type SweepCourtRoute = { floor: number; court: SiteProp; dock: SiteProp }
type Stage = 'charging' | 'sweeping' | 'yielding'
const capacity = 4
export const sweeperSurface = design.surface
const chargeSeconds = 1.5
const travelSpeed = 1.17

function loc(x: number, z: number, court: SiteProp) {
  const [dx,dz] = turnSiteOffset(x, z, court.rotation as SiteTurn)
  return { x: court.x + dx, z: court.z + dz }
}

export function attachedSweeperDock(court: SiteProp, dock: SiteProp) {
  const expected = loc(design.dock.x, design.dock.z, court)
  return dock.asset === sweeperDock && dock.rotation === (court.rotation + design.dock.rotation) % 4 &&
    Math.hypot(expected.x - dock.x, expected.z - dock.z) <= .24
}

export function sweeperCourts(layouts: readonly SiteLayout[]) {
  const routes: SweepCourtRoute[] = []
  for (const { floor, items } of layouts) {
    const courts = items.filter(item => item.asset === sweeperCourt)
    const docks = items.filter(item => item.asset === sweeperDock)
    for (const court of courts) {
      const dock = docks.find(dock => attachedSweeperDock(court, dock))
      if (!dock) continue
      const [width,depth] = court.rotation % 2 ? [design.depth, design.width] : [design.width, design.depth]
      if (routes.some(route => {
        if (route.floor !== floor) return false
        const [otherWidth,otherDepth] = route.court.rotation % 2 ? [design.depth, design.width] : [design.width, design.depth]
        return Math.abs(court.x - route.court.x) < (width + otherWidth) / 2 - .001 &&
          Math.abs(court.z - route.court.z) < (depth + otherDepth) / 2 - .001
      })) continue
      routes.push({ floor, court, dock })
      if (routes.length === capacity) return routes
    }
  }
  return routes
}

function courseFor(route: SweepCourtRoute, mount: number) {
  const floorY = route.floor * 7 + mount + sweeperSurface
  const path = new CatmullRomCurve3(design.course.map(([x,z]) => {
    const point = loc(x,z,route.court)
    return new Vector3(point.x,floorY,point.z)
  }), true, 'centripetal')
  const length = path.getLength()
  const sample = new Vector3()
  const crossings = design.crossings.map(([x,z]) => {
    const spot = loc(x,z,route.court)
    let nearest = Infinity, index = 0
    for (let i = 0; i < 384; i++) {
      path.getPointAt(i / 384, sample)
      const d = Math.hypot(sample.x - spot.x, sample.z - spot.z)
      if (d < nearest) { nearest = d; index = i }
    }
    return { ...spot, distance: index * length / 384 }
  })
  return { path, length, crossings }
}

export function makeSweepers(rig: PlaceRig, routes: ReturnType<typeof sweeperCourts>, mount: number) {
  if (!routes.length) return
  const group = new Group()
  group.name = 'Pebble courtyard sweepers'
  const point = new Vector3(), tangent = new Vector3()
  const models = routes.map(route => {
    const root = new Group(), model = rig.model.clone()
    model.position.sub(rig.origin)
    root.add(model)
    group.add(root)
    model.traverse(object => {
      if (object instanceof Mesh) object.castShadow = object.receiveShadow = true
    })
    const wheels = ['Left', 'Right'].map(side => model.getObjectByName('PebbleWheel' + side)!)
    const brushes = ['Left', 'Right'].map(side => model.getObjectByName('PebbleBrush' + side)!)
    const sensor = model.getObjectByName('PebbleSensor')!
    const brushHeight = brushes.map(brush => brush.position.y)
    return { root, wheels, brushes, sensor, brushHeight, route, ...courseFor(route, mount),
      stage: 'charging' as Stage, progress: 0, wheel: 0, brush: 0, hold: chargeSeconds, laps: 0, lift: 1 }
  })
  function pose(model: typeof models[number], walker?: CourtPoint) {
    const t = model.progress / model.length
    model.path.getPointAt(t, point)
    model.path.getTangentAt(t, tangent)
    model.root.position.copy(point)
    model.root.rotation.y = Math.atan2(tangent.x, tangent.z)
    for (const wheel of model.wheels) wheel.rotation.x = model.wheel
    model.brushes.forEach((brush, i) => {
      brush.rotation.y = model.brush * (i === 0 ? -1 : 1)
      brush.position.y = model.brushHeight[i] + model.lift * .044
    })
    const yaw = walker && model.stage === 'yielding'
      ? Math.atan2(walker.x - point.x, walker.z - point.z) - model.root.rotation.y : 0
    model.sensor.rotation.y = MathUtils.clamp(Math.atan2(Math.sin(yaw), Math.cos(yaw)), -.67, .67)
  }
  for (const model of models) pose(model)
  return {
    group,
    get status() {
      return { count: models.length, robots: models.map(({ route, stage, progress, laps, root, brush }) => ({
        floor: route.floor, court: route.court.id, stage, progress, laps, x: root.position.x, z: root.position.z, brush,
      })) }
    },
    update(seconds: number, animate: boolean, walker?: CourtPoint) {
      const dt = animate ? MathUtils.clamp(seconds, 0, .1) : 0
      if (dt <= 0) return false
      let changed = false
      for (const model of models) {
        if (model.hold > 0) {
          model.hold = Math.max(0, model.hold - dt)
          continue
        }
        const { progress, length } = model
        const crossing = walker?.floor === model.route.floor && Math.abs(walker.y - model.root.position.y) < .7 &&
          model.crossings.find(crossing => progress < crossing.distance &&
            Math.hypot(walker.x - crossing.x, walker.z - crossing.z) < 1.43)
        const stop = crossing ? Math.max(progress, crossing.distance - 1.48) : length
        const speed = Math.min(travelSpeed, .45 + progress, .45 + length - progress)
        const advance = Math.min(dt * speed, stop - progress)
        const stage: Stage = advance < .00001 ? 'yielding' : 'sweeping'
        model.progress = Math.min(length, progress + advance)
        model.wheel = (model.wheel + advance / design.wheelRadius) % (2 * Math.PI)
        if (stage === 'sweeping') model.brush = (model.brush + dt * 18) % (2 * Math.PI)
        if (model.progress >= length - .00001) {
          model.hold = chargeSeconds
          model.laps++
          model.progress = 0
        }
        model.stage = model.hold ? 'charging' : stage
        model.lift = MathUtils.lerp(model.lift, model.stage === 'sweeping' ? 0 : 1, Math.min(1, dt * 8))
        pose(model, walker)
        changed = true
      }
      return changed
    },
    dispose() { group.clear() },
  }
}
