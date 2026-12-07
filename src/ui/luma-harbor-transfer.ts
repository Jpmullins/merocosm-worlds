import { Box3, DynamicDrawUsage, Group, InstancedMesh, Matrix4, Vector3 } from 'three'
import type { PlaceLibrary } from './organization-place-models.js'
import type { SiteLayout, SiteProp } from '../shared/society.js'
import { siteKit } from '../shared/luma-site-kit.js'
import { harborDock, skiffLapSeconds } from './luma-harbor-skiffs.js'
import type { HarborRoute, HarborSkiffFrame } from './luma-harbor-skiffs.js'
import { bindOutdoorPose } from './luma-outdoor-ambient.js'
import design from '../shared/luma-harbor-transfer.json' with { type: 'json' }
import saltglass from '../shared/luma-saltglass.json' with { type: 'json' }

export const transferGantry = 'luma/saltglass-sample-gantry'
export const transferRack = 'luma/saltglass-cassette-rack'
export const transferCassette = 'luma/saltglass-sample-cassette'
export const transferClip = design.clip
export const transferPreset = 'saltglass-transfer-berth'
type Position = { x: number; z: number }
type Installation = { slot: number; route: HarborRoute; origin: Vector3; stop: Vector3; yaw: number; rackReach: number }
const up = new Vector3(0, 1, 0)
const boatSeat = new Vector3().fromArray(design.boatSeat)
const { reach, couple, raised, across, released, parked } = design.seconds

export const isTransferFixture = (asset: string) => asset === transferGantry || asset === transferRack
const bearing = (item: Pick<SiteProp, 'rotation'>) => item.rotation * Math.PI / 2
const ease = (value: number) => value * value * (3 - 2 * value)
const mix = (from: number, to: number, time: number, a: number, b: number) =>
  from + (to - from) * ease(Math.max(0, Math.min(1, (time - a) / (b - a))))

function insidePier(item: Position, dock: SiteProp) {
  const width = dock.rotation % 2 ? siteKit[harborDock].depth : siteKit[harborDock].width
  const depth = dock.rotation % 2 ? siteKit[harborDock].width : siteKit[harborDock].depth
  return Math.abs(item.x - dock.x) < width / 2 - .26 && Math.abs(item.z - dock.z) < depth / 2 - .26
}

export function makeHarborMounts(layouts: readonly SiteLayout[]) {
  const docks = new Map(layouts.map(({ floor, items }) => [floor, items.filter(({ asset }) => asset === harborDock)]))
  return (item: Position, floor: number) =>
    (docks.get(floor)?.some(dock => insidePier(item, dock)) ?? false) ? design.mount : undefined
}

export function planHarborTransfers(layouts: readonly SiteLayout[], routes: readonly HarborRoute[]): Installation[] {
  const claimed = new Set<HarborRoute>()
  const stations = []
  const datum = new Vector3(), boatHeading = new Vector3(), pickup = new Vector3(), end = new Vector3()
  let slot = 0
  for (const { floor, items } of layouts) {
    for (const gantry of items) {
      if (gantry.asset !== transferGantry) continue
      const index = slot++
      const yaw = bearing(gantry)
      const origin = new Vector3(gantry.x, floor * 7 + design.mount, gantry.z)
      const route = routes.find(candidate => {
        if (candidate.floor !== floor || claimed.has(candidate) || !insidePier(gantry, candidate.dock)) return false
        candidate.course.getPointAt(0, datum)
        candidate.course.getTangentAt(0, boatHeading)
        pickup.copy(boatSeat).applyAxisAngle(up, Math.atan2(boatHeading.x, boatHeading.z)).add(datum)
          .sub(origin).applyAxisAngle(up, -yaw)
        return Math.abs(pickup.x) < .17 && pickup.z >= design.minZ && pickup.z < -.75
      })
      if (!route) continue
      const rack = items.find(item => {
        if (item.asset !== transferRack || !insidePier(item, route.dock)) return false
        end.set(item.x - gantry.x, 0, item.z - gantry.z).applyAxisAngle(up, -yaw)
        return Math.abs(end.x) < .11 && Math.abs(end.z - design.parkedZ) < .19
      })
      if (!rack) continue
      const rackReach = end.z
      const stop = new Vector3(rack.x, origin.y + design.rackDeck, rack.z)
      claimed.add(route)
      stations.push({ slot: index, route, origin, stop, yaw, rackReach })
    }
  }
  return stations
}

export function sampleHarborTransfer(frame: HarborSkiffFrame, installation: Installation, pickup: Vector3, cargo: Vector3) {
  const { origin, stop, yaw, rackReach } = installation
  const { run } = frame
  const time = frame.time - run.laps * skiffLapSeconds
  const handling = run.laps > 0 && run.stage === 'moored' && time < parked
  const completed = Math.max(0, run.laps - (handling && time < released ? 1 : 0))
  let trolley = design.parkedZ, hook = design.parkedHook, angle = yaw
  let stage = completed ? 'stowed' : 'awaiting'
  let visible = completed > 0
  cargo.copy(stop)

  if (handling) {
    const park = design.parkedZ
    const source = frame.cassette
    const aboard = pickup.copy(source).sub(origin).applyAxisAngle(up, -yaw)
    const airborne = origin.y + design.liftHeight
    trolley = time < reach ? mix(park, aboard.z, time, 0, reach)
      : time < raised ? aboard.z : mix(aboard.z, rackReach, time, raised, across)
    cargo.copy(source)
    angle = frame.yaw
    visible = true
    stage = 'coupling'
    if (time < couple) {
      hook = mix(design.parkedHook, aboard.y + design.gripHeight, time, reach, couple)
    } else if (time < raised) {
      stage = 'lifting'
      cargo.y = mix(source.y, airborne, time, couple, raised)
      hook = cargo.y - origin.y + design.gripHeight
    } else if (time < across) {
      stage = 'travelling'
      const progress = (time - raised) / (across - raised)
      cargo.lerp(stop, ease(progress))
      cargo.y = airborne
      angle = frame.yaw + Math.atan2(Math.sin(yaw - frame.yaw), Math.cos(yaw - frame.yaw)) * ease(progress)
      hook = cargo.y - origin.y + design.gripHeight
    } else if (time < released) {
      stage = 'lowering'
      cargo.copy(stop)
      cargo.y = mix(airborne, stop.y, time, across, released)
      angle = yaw
      hook = cargo.y - origin.y + design.gripHeight
    } else {
      cargo.copy(stop)
      angle = yaw
      stage = 'stowed'
      hook = mix(stop.y - origin.y + design.gripHeight, design.parkedHook, time, released, parked)
      trolley = mix(rackReach, park, time, released, parked)
    }
  } else if (run.stage === 'returning') {
    cargo.copy(frame.cassette)
    angle = frame.yaw
    visible = true
    stage = 'returning'
  }
  return { stage, completed, trolley, hook, angle, visible }
}

export function makeHarborTransfers(layouts: readonly SiteLayout[], frames: readonly HarborSkiffFrame[], meshes: readonly InstancedMesh[], library: PlaceLibrary) {
  const rig = library.get(transferGantry)?.[0]?.rig
  const caseParts = library.get(transferCassette)
  const stations = planHarborTransfers(layouts, frames.map(frame => frame.route))
  if (!rig || !caseParts?.length || !stations.length) return
  const pose = bindOutdoorPose(rig, meshes.filter(mesh => mesh.userData.assetId === transferGantry))
  if (!pose) return
  const trolley = pose.model.getObjectByName('SaltglassWinchCarriage')
  const cables = pose.model.getObjectByName('SaltglassTwinCables')
  const coupler = pose.model.getObjectByName('SaltglassCassetteCoupler')
  if (!trolley || !cables || !coupler) { pose.dispose(); return }
  const home = trolley.position.z, lift = coupler.position.y, cable = cables.scale.y
  const group = new Group()
  group.name = 'Saltglass cassette handoff'
  const parts = caseParts.map(({ geometry, material }) => {
    const batch = new InstancedMesh(geometry, material, stations.length)
    batch.instanceMatrix.setUsage(DynamicDrawUsage)
    batch.frustumCulled = false
    group.add(batch)
    return batch
  })
  const width = Math.max(siteKit[transferCassette].width, siteKit[transferCassette].depth)
  const scale = new Vector3(width, width, width)
  const matrix = new Matrix4(), off = new Matrix4().makeScale(0, 0, 0)
  const pickup = new Vector3(), cargo = new Vector3()
  const lead = stations[0]
  const poses = stations.map(() => ({ z: NaN, y: NaN, matrix: new Matrix4() }))
  let last = -1, completed = 0, stage = 'awaiting'
  let position: number[] | undefined, hookHeight = design.parkedHook, carriage = design.parkedZ

  const update = () => {
    if (frames[0].time === last) return false
    last = frames[0].time
    completed = 0
    let moved = false, cargoMoved = false
    for (const [slot, station] of stations.entries()) {
      const frame = frames.find(item => item.route === station.route)!
      const sample = sampleHarborTransfer(frame, station, pickup, cargo)
      const previous = poses[slot]
      if (previous.z !== sample.trolley || previous.y !== sample.hook) {
        trolley.position.z = home + sample.trolley - design.parkedZ
        coupler.position.y = lift + sample.hook - design.parkedHook
        cables.scale.y = cable * (design.railHeight - sample.hook) / (design.railHeight - design.parkedHook)
        pose.apply(station.slot)
        previous.z = sample.trolley
        previous.y = sample.hook
        moved = true
      }
      if (sample.visible) matrix.makeRotationY(sample.angle).scale(scale).setPosition(cargo)
      else matrix.copy(off)
      if (!matrix.equals(previous.matrix)) {
        for (const part of parts) part.setMatrixAt(slot, matrix)
        previous.matrix.copy(matrix)
        cargoMoved = true
      }
      completed += sample.completed
      if (station === lead) {
        stage = sample.stage; position = sample.visible ? cargo.toArray() : undefined
        hookHeight = sample.hook; carriage = sample.trolley
      }
    }
    if (cargoMoved) for (const part of parts) part.instanceMatrix.needsUpdate = true
    return cargoMoved || moved
  }
  update()
  const previewBounds = new Box3().setFromCenterAndSize(lead.origin.clone().add(new Vector3(-.70, 1.15, -.46)),
    new Vector3(6.20, 3.18, 5.62))
  // Keep the gallery's studio floor beneath the dock, hull, and moving water.
  previewBounds.min.y = lead.route.floor * 7 + saltglass.bed
  return {
    group,
    update,
    get status() { return { count: stations.length, completed, stage, position, hookHeight, carriage } },
    previewBounds,
    dispose() { pose.dispose(); for (const part of parts) part.dispose() },
  }
}
