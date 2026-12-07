import { Color, DynamicDrawUsage, Group, InstancedMesh, Matrix4, Vector3 } from 'three'
import type { BufferGeometry, Material } from 'three'
import { surveyLiveries, surveyLiveryIds } from '../shared/luma-survey-liveries.js'
import type { SurveyFormation, SurveyFlight } from './luma-survey-fleet.js'
import { parkedSurveyHeight } from './luma-flight-yard.js'

export const flightAtlasAsset = 'luma/range-flight-atlas'
export const atlasCapacity = 4
export const atlasPointerName = (index: number) => 'FlightAtlasPointer' + String(index + 1).padStart(2, '0')

type MapPoint = { x: number; z: number }
type AtlasFlight = Pick<SurveyFlight, 'docks' | 'formations'>
export type AtlasMarkers = { pivot: Vector3; center: Vector3; extent: Vector3 }
type MarkerPart = { geometry: BufferGeometry; material: Material | Material[] }
const tints = surveyLiveryIds.map(id => new Color(surveyLiveries[id].color))

export function surveyProjectionBounds(points: readonly MapPoint[], margin = 4) {
  let minX = Infinity, maxX = -Infinity, minZ = Infinity, maxZ = -Infinity
  for (const { x, z } of points) {
    minX = Math.min(minX, x)
    maxX = Math.max(maxX, x)
    minZ = Math.min(minZ, z)
    maxZ = Math.max(maxZ, z)
  }
  return points.length ? {
    x: (minX + maxX) / 2, z: (minZ + maxZ) / 2,
    halfX: (maxX - minX) / 2 + margin, halfZ: (maxZ - minZ) / 2 + margin,
  } : { x: 0, z: 0, halfX: 32, halfZ: 32 }
}

function centroid({ poses }: SurveyFormation) {
  const position = new Vector3()
  for (const { x, y, z } of poses) {
    position.x += x
    position.y += y
    position.z += z
  }
  return position.multiplyScalar(1 / poses.length)
}

/** The table projects one marker per formation from the live fleet. The authored marker is shared by every table. */
export function makeFlightAtlas(tables: readonly Matrix4[], rig: AtlasMarkers, parts: readonly MarkerPart[], targets: readonly MapPoint[]) {
  if (!tables.length || !parts.length) return
  const group = new Group()
  group.name = 'Range flight atlas markers'
  const capacity = atlasCapacity * tables.length
  const objects = parts.map(({ geometry, material }) => {
    const mesh = new InstancedMesh(geometry, material, capacity)
    mesh.count = 0
    mesh.frustumCulled = false
    mesh.instanceMatrix.setUsage(DynamicDrawUsage)
    group.add(mesh)
    return mesh
  })
  const offset = new Matrix4().makeTranslation(-rig.pivot.x, -rig.pivot.y, -rig.pivot.z)
  const meter = 1 / Math.max(.01, tables[0].getMaxScaleOnAxis())
  const local = new Matrix4(), instance = new Matrix4()
  let source: AtlasFlight | undefined
  let projection = surveyProjectionBounds(targets)
  let launchY = parkedSurveyHeight
  let markers = 0, aircraft = 0
  let lifted = 0, maxLift = 0
  const formationPoints: { id: string; x: number; z: number }[] = []

  return {
    group, objects,
    get status() { return { tables: tables.length, markers, aircraft, lifted, maxLift, draws: objects.length, formationPoints } },
    update(flight: AtlasFlight | undefined, animate = true) {
      const changed = flight !== source
      if (changed) {
        source = flight
        const pads = flight?.docks?.map(({ pad }) => pad) ?? []
        projection = surveyProjectionBounds([...pads, ...targets])
        launchY = (pads.length ? Math.min(...pads.map(pad => pad.floor)) * 7 : 0) + parkedSurveyHeight
      }
      if (!changed && !animate) return
      const formations = flight?.formations?.filter(formation => formation.poses.length).slice(0, atlasCapacity) ?? []
      const scale = Math.min(rig.extent.x / projection.halfX, rig.extent.z / projection.halfZ)
      markers = formations.length * tables.length
      aircraft = 0
      lifted = maxLift = 0
      formationPoints.length = 0
      for (const [index, formation] of formations.entries()) {
        const mean = centroid(formation)
        const lift = Math.max(0, mean.y - launchY)
        const x = Math.max(-rig.extent.x, Math.min(rig.extent.x, (mean.x - projection.x) * scale))
        const z = Math.max(-rig.extent.z, Math.min(rig.extent.z, (mean.z - projection.z) * scale))
        const altitude = Math.min(.26, lift * .024) * meter
        local.makeRotationY(formation.poses[0].yaw).setPosition(rig.center.x + x, rig.center.y + altitude, rig.center.z + z).multiply(offset)
        const livery = formation.livery ?? formation.poses[0].livery
        const tint = livery ? tints[surveyLiveryIds.indexOf(livery)] : tints[index]
        tables.forEach((table, copy) => {
          instance.multiplyMatrices(table, local)
          for (const mesh of objects) {
            const slot = copy * formations.length + index
            mesh.setMatrixAt(slot, instance)
            mesh.setColorAt(slot, tint)
          }
        })
        aircraft += formation.poses.length
        if (lift > 1) lifted++
        maxLift = Math.max(maxLift, lift)
        formationPoints.push({ id: formation.id, x, z })
      }
      for (const mesh of objects) {
        mesh.count = markers
        mesh.instanceMatrix.needsUpdate = markers > 0
        if (mesh.instanceColor) mesh.instanceColor.needsUpdate = markers > 0
      }
    },
    dispose() { for (const mesh of objects) mesh.dispose() },
  }
}
