import { MathUtils, Vector3 } from 'three'
import type { InstancedMesh } from 'three'
import type { SiteLayout } from '../shared/society.js'
import type { SurveyDock } from './luma-flight-yard.js'
import { bindOutdoorPose } from './luma-outdoor-ambient.js'
import { solarCanopyTilt } from './luma-renewables.js'
import type { SunDirection } from './luma-renewables.js'
import type { PlaceLibrary } from './organization-place-models.js'

export const microgridFlywheel = 'luma/microgrid-flywheel'
export const microgridConsole = 'luma/microgrid-console'
const microgridAssets = {
  [microgridFlywheel]: { clip: 'Spin up the energy reserve', joints: ['MicrogridFlywheel', 'MicrogridStoreNeedle'] },
  [microgridConsole]: { clip: 'Read generation and draw',
    joints: ['MicrogridSolarNeedle', 'MicrogridWindNeedle', 'MicrogridLoadNeedle', 'MicrogridFlowFlag'] },
} as const
export type MicrogridAsset = keyof typeof microgridAssets
export const isMicrogridAsset = (id: string): id is MicrogridAsset => Object.hasOwn(microgridAssets, id)
export const microgridClip = (id: MicrogridAsset) => microgridAssets[id].clip

const dialAxis = new Vector3(0, 0, -1)
const drumAxis = new Vector3(1, 0, 0)
const flowNames = ['balanced', 'storing', 'supplying', 'low reserve'] as const
const unit = (value: number) => MathUtils.clamp(value, 0, 1)
const dialAngle = (value: number) => unit(value) * 4.32

type GridConditions = { sun: SunDirection; daylight: number; wind: number; wetness?: number;
  docks?: ReadonlyArray<{ pad: Pick<SurveyDock['pad'], 'floor'>; mode: SurveyDock['mode'] }> }

export function makeMicrogrid(layouts: readonly SiteLayout[], library: PlaceLibrary, objects: readonly InstancedMesh[]) {
  function bind(asset: MicrogridAsset) {
    const rig = library.get(asset)?.[0]?.rig, meshes = objects.filter(mesh => mesh.userData.assetId === asset)
    const pose = rig && meshes.length ? bindOutdoorPose(rig, meshes) : undefined
    if (!pose) return
    const joints = microgridAssets[asset].joints.map(name => pose.model.getObjectByName(name))
    if (joints.some(node => !node)) { pose.dispose(); return }
    const byFloor = new Map<number, number[]>()
    let slot = 0
    for (const { floor, items } of layouts) for (const item of items) {
      if (item.asset !== asset) continue
      const slots = byFloor.get(floor) ?? []
      slots.push(slot++)
      byFloor.set(floor, slots)
    }
    return { byFloor, count: pose.slots.length, dispose: pose.dispose,
      apply(slots: readonly number[], angles: readonly number[]) {
        joints.forEach((node, index) => node!.quaternion.setFromAxisAngle(index === 3 ? drumAxis : dialAxis, angles[index]))
        pose.apply(slots)
      },
    }
  }

  const wheels = bind(microgridFlywheel), meters = bind(microgridConsole)
  if (!wheels && !meters) return
  const byFloor = new Map<number, SiteLayout['items']>()
  for (const { floor, items } of layouts) {
    const parts = byFloor.get(floor) ?? []
    parts.push(...items)
    byFloor.set(floor, parts)
  }
  const grids = [...byFloor].flatMap(([floor, items]) => {
    const stores = wheels?.byFloor.get(floor) ?? [], metersOnFloor = meters?.byFloor.get(floor) ?? []
    if (!stores.length && !metersOnFloor.length) return []
    const canopies = items.filter(item => item.asset === 'luma/solar-canopy').map(({ rotation }) => {
      const angle = rotation * Math.PI / 2
      return { across: Math.sin(angle), along: Math.cos(angle) }
    })
    const rotors = items.filter(item => item.asset === 'luma/wind-rotor').length
    return [{ floor, stores, metersOnFloor, canopies, rotors, chargingPads: 0, reserve: stores.length ? .45 : 0,
      solar: 0, wind: 0, load: 0, spin: 0, drum: 0, flow: flowNames[0] as typeof flowNames[number] }]
  })
  const active = new Map(grids.map(grid => [grid.floor, grid]))
  let initialized = false

  return {
    update(seconds: number, { sun, daylight, wind, wetness = 0, docks }: GridConditions, animate: boolean) {
      if (initialized && !animate) return
      const dt = animate ? MathUtils.clamp(seconds, 0, .1) : 0
      const sunThroughWeather = unit(daylight) * (1 - .72 * unit(wetness))
      const windPerRotor = .8 * unit((wind - .8) / 6.2) ** 2.3
      for (const grid of grids) grid.chargingPads = 0
      for (const dock of docks ?? []) if (dock.mode === 'charge') {
        const grid = active.get(dock.pad.floor)
        if (grid) grid.chargingPads++
      }
      for (const grid of grids) {
        const { stores, metersOnFloor } = grid
        grid.solar = grid.canopies.reduce((sum, { across, along }) => {
          const tilt = solarCanopyTilt(sun, across, along)
          const incidence = sun.y * Math.cos(tilt) + (sun.x * across + sun.z * along) * Math.sin(tilt)
          return sum + unit(incidence) * sunThroughWeather * 1.25
        }, 0)
        grid.wind = grid.rotors * windPerRotor
        grid.load = .19 + .047 * grid.chargingPads
        const surplus = grid.solar + grid.wind - grid.load
        // The display uses a normalized budget and runs storage time faster than the scene clock.
        if (stores.length) grid.reserve = unit(grid.reserve + surplus * dt / (6 * stores.length))
        const flow = surplus < -.02 ? grid.reserve <= .075 ? 3 : 2
          : surplus > .02 && stores.length && grid.reserve < 1 ? 1 : 0
        grid.flow = flowNames[flow]
        const target = flow * Math.PI / 2
        const travel = Math.atan2(Math.sin(target - grid.drum), Math.cos(target - grid.drum))
        grid.drum = !initialized || Math.abs(travel) < .005 ? target : grid.drum + travel * (1 - Math.exp(-dt * 9))
        grid.spin = (grid.spin - dt * Math.sqrt(grid.reserve) * 4.1) % (2 * Math.PI)
        if (stores.length) wheels?.apply(stores, [grid.spin, dialAngle(grid.reserve)])
        // Keep the load needle readable through both single-aircraft and whole-fleet returns.
        if (metersOnFloor.length) meters?.apply(metersOnFloor, [dialAngle(grid.solar / 1.25), dialAngle(grid.wind / .8),
          dialAngle(grid.load / (grid.load + 1.1)), grid.drum])
      }
      initialized = true
    },
    get status() {
      return { stores: wheels?.count ?? 0, consoles: meters?.count ?? 0,
        floors: grids.map(({ floor, chargingPads, solar, wind, load, reserve, spin, flow }) =>
          ({ floor, chargingPads, solar, wind, load, reserve, spin, flow })) }
    },
    dispose() { wheels?.dispose(); meters?.dispose() },
  }
}
