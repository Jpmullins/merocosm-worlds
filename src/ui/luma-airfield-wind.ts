import { Vector3 } from 'three'
import type { InstancedMesh } from 'three'
import type { PlaceLibrary } from './organization-place-models.js'
import { bindOutdoorPose } from './luma-outdoor-ambient.js'
import { flightConditions } from './luma-flight-weather.js'
import type { FlightWind } from './luma-flight-weather.js'

export const airfieldWindAssets = {
  'luma/airfield-windsock': { pivot: 'WindSockSwivel', clip: 'Windsock in a shifting breeze', cloth: true },
  'luma/airfield-streamers': { pivot: 'WindRibbonSwivel', clip: 'Ribbon flutter', cloth: true },
  'luma/airfield-wind-dial': { pivot: 'WindDialNeedle', clip: 'Wind dial sweep', cloth: false },
} as const
export type AirfieldWindAsset = keyof typeof airfieldWindAssets
export const isAirfieldWindAsset = (asset: string): asset is AirfieldWindAsset => Object.hasOwn(airfieldWindAssets, asset)
const swivelAxis = new Vector3(0, 1, 0)
const gaugeAxis = new Vector3(0, 0, 1)
const clamp = (n: number) => Math.max(0, Math.min(1, n))

export function demoAirfieldWind(seconds: number): FlightWind {
  const speed = 5.3 + 4.7 * Math.sin(seconds * .73 - .6)
  const heading = -.42 + 1.3 * Math.sin(seconds * .45)
  return { speed, x: speed * Math.sin(heading), z: speed * Math.cos(heading), from: '' }
}

/** Wind drives the yaw and dial while the Blender shape keys supply the cloth deformation. */
export function makeAirfieldWind(library: PlaceLibrary, objects: readonly InstancedMesh[]) {
  const placement = new Vector3()
  const fields = (Object.keys(airfieldWindAssets) as AirfieldWindAsset[]).flatMap(asset => {
    const shape = airfieldWindAssets[asset]
    const meshes = objects.filter(mesh => mesh.userData.assetId === asset)
    const rig = library.get(asset)?.[0]?.rig
    const poses = rig && meshes.length ? bindOutdoorPose(rig, meshes) : undefined
    const pivot = poses?.model.getObjectByName(shape.pivot)
    if (!poses || !pivot) { poses?.dispose(); return [] }
    const byTurn = new Map<number, number[]>()
    for (const [slot, matrix] of poses.slots.entries()) {
      placement.setFromMatrixColumn(matrix, 2)
      const turn = Math.round(Math.atan2(placement.x, placement.z) / (Math.PI / 2))
      const slots = byTurn.get(turn) ?? []
      slots.push(slot)
      byTurn.set(turn, slots)
    }
    const fabrics = poses.nodes.flatMap((node, index) => {
      const mesh = meshes[index]
      const names = node.morphTargetDictionary, weights = node.morphTargetInfluences
      if (!mesh || !names || !weights || !['Drape', 'Billow', 'Tuck'].every(name => Object.hasOwn(names, name))) return []
      return [{ mesh, node, drape: names.Drape, billow: names.Billow, tuck: names.Tuck, weights }]
    })
    return [{ asset, poses, pivot, fabrics, byTurn, cloth: shape.cloth }]
  })
  if (!fields.length) return

  let speed = 0, heading = 0, seconds = 0, initialized = false
  let fill = 0, flutter = 0
  function update(dt: number, wind: FlightWind, animate: boolean) {
    dt = Math.max(0, Math.min(.1, dt))
    const nextHeading = wind.speed > .05 ? Math.atan2(wind.x, wind.z) : heading
    const blend = animate && initialized ? 1 - Math.exp(-dt * 4.6) : 1
    const travel = Math.atan2(Math.sin(nextHeading - heading), Math.cos(nextHeading - heading))
    const nextSpeed = blend === 1 || Math.abs(wind.speed - speed) < .005 ? wind.speed : speed + (wind.speed - speed) * blend
    const nextYaw = blend === 1 || Math.abs(travel) < .002 ? nextHeading : heading + travel * blend
    const moving = animate && dt > 0 && nextSpeed > .08 && fields.some(field => field.fabrics.length)
    if (moving) seconds += dt
    if (initialized && !moving && speed === nextSpeed && heading === nextYaw && flutter === 0) return false
    const angleChanged = !initialized || nextYaw !== heading
    const speedChanged = !initialized || nextSpeed !== speed
    speed = nextSpeed
    heading = nextYaw
    fill = clamp(speed / 8.5)
    flutter = moving ? Math.sin(seconds * (2.2 + speed * .5)) * (.25 + .42 * fill) : 0

    for (const { poses, pivot, fabrics, byTurn, cloth } of fields) {
      if (cloth && angleChanged) for (const [turn, slots] of byTurn) {
        pivot.quaternion.setFromAxisAngle(swivelAxis, heading - turn * Math.PI / 2)
        poses.apply(slots)
      }
      if (!cloth && speedChanged) {
        pivot.quaternion.setFromAxisAngle(gaugeAxis, clamp(speed / 12) * Math.PI * 1.5)
        poses.apply()
      }
      for (const { mesh, node, drape, billow, tuck, weights } of fabrics) {
        weights[drape] = 1 - fill
        weights[billow] = Math.max(0, flutter)
        weights[tuck] = Math.max(0, -flutter)
        for (let slot = 0; slot < mesh.count; slot++) mesh.setMorphAt(slot, node)
        mesh.morphTexture!.needsUpdate = true
      }
    }
    initialized = true
    return true
  }
  update(0, flightConditions.calm.wind, false)
  return {
    update,
    get status() {
      const count = (asset: AirfieldWindAsset) => fields.find(field => field.asset === asset)?.poses.slots.length ?? 0
      return { masts: count('luma/airfield-windsock'), streamers: count('luma/airfield-streamers'),
        dials: count('luma/airfield-wind-dial'), speed, heading: Math.atan2(Math.sin(heading), Math.cos(heading)), fill, flutter, seconds }
    },
    dispose() { for (const { poses } of fields) poses.dispose() },
  }
}
