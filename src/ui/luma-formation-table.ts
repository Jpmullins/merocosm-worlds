import { BufferAttribute, BufferGeometry, Color, DynamicDrawUsage, Group, InstancedMesh, LineBasicMaterial, LineSegments, Matrix4, Vector3 } from 'three'
import type { Material } from 'three'
import { surveyLiveries, surveyLiveryIds } from '../shared/luma-survey-liveries.js'
import { surveyProjectionBounds } from './luma-flight-atlas.js'
import type { AtlasMarkers } from './luma-flight-atlas.js'
import { parkedSurveyHeight } from './luma-flight-yard.js'
import type { SurveyDronePose, SurveyFlight } from './luma-survey-fleet.js'

export const formationTableAsset = 'luma/formation-rehearsal-table'
export const formationAircraftLimit = 96
export const formationTableLimit = 3
export const formationMarker = 'FormationAircraft01'
export const formationMarkerTint = 'White formation light'
export const formationDemoNode = /^(FormationAircraft|FormationGuide)\d{2}$/

type DisplayFlight = Pick<SurveyFlight, 'poses' | 'formations' | 'docks'>
type ProjectionTable = { floor: number; placement: Matrix4 }
type ProjectionTarget = { floor: number; x: number; z: number }
type MarkerPart = { geometry: BufferGeometry; material: Material | Material[] }
const crewColors = new Map(surveyLiveryIds.map(id => [id, new Color(surveyLiveries[id].color)]))
const neutral = new Color('#b8f8ee')
const baseTint = new Color('#1e4843')

export function makeFormationTable(tables: readonly ProjectionTable[], rig: AtlasMarkers, parts: readonly MarkerPart[],
  targets: readonly ProjectionTarget[]) {
  if (!tables.length || !parts.length) return
  const group = new Group()
  group.name = 'Survey formation projection'
  const capacity = Math.min(formationTableLimit, tables.length) * formationAircraftLimit
  const objects = parts.map(({ geometry, material }) => {
    const mesh = new InstancedMesh(geometry, material, capacity)
    mesh.count = 0
    mesh.frustumCulled = false
    mesh.instanceMatrix.setUsage(DynamicDrawUsage)
    group.add(mesh)
    return mesh
  })
  const tinted = objects.filter(mesh => [mesh.material].flat().some(material => material.name === formationMarkerTint))
  const guides = new BufferGeometry()
  const positions = new BufferAttribute(new Float32Array(capacity * 6), 3).setUsage(DynamicDrawUsage)
  const colors = new BufferAttribute(new Float32Array(capacity * 6), 3).setUsage(DynamicDrawUsage)
  guides.setAttribute('position', positions)
  guides.setAttribute('color', colors)
  guides.setDrawRange(0, 0)
  const guideMaterial = new LineBasicMaterial({ vertexColors: true, transparent: true, opacity: .52, depthWrite: false })
  const stems = new LineSegments(guides, guideMaterial)
  stems.frustumCulled = false
  group.add(stems)
  const origin = new Matrix4().makeTranslation(-rig.pivot.x, -rig.pivot.y, -rig.pivot.z)
  const local = new Matrix4(), instance = new Matrix4()
  const foot = new Vector3(), tip = new Vector3(), tablePosition = new Vector3()
  const projected: { pose: SurveyDronePose; color: Color; x: number; y: number; z: number; yaw: number }[] = []
  let source: DisplayFlight | undefined
  let floor = 0
  let projection = surveyProjectionBounds([])
  let active: ProjectionTable[] = []
  let airborne = 0, maxHeight = 0

  return {
    group, objects, stems,
    get status() {
      return { tables: tables.length, activeTables: active.length, aircraft: projected.length, airborne, maxHeight,
        glyphs: objects[0].count, guides: guides.drawRange.count / 2, draws: objects.length + 1 }
    },
    update(flight: DisplayFlight | undefined, camera: Vector3, animate = true) {
      const changed = flight !== source
      if (changed) {
        source = flight
        const pads = flight?.docks?.map(({ pad }) => pad) ?? []
        floor = pads[0]?.floor ?? 0
        projection = surveyProjectionBounds([...targets.filter(target => target.floor === floor), ...pads], 6)
        const formations = flight?.formations ?? (flight ? [{ poses: flight.poses, livery: undefined }] : [])
        projected.length = 0
        for (const formation of formations) for (const pose of formation.poses) {
          if (projected.length >= formationAircraftLimit) break
          const livery = pose.livery ?? formation.livery
          projected.push({ pose, color: livery ? crewColors.get(livery)! : neutral, x: 0, y: 0, z: 0, yaw: 0 })
        }
      }
      const next = projected.length ? tables.filter(table => table.floor === floor) : []
      if (next.length > formationTableLimit) {
        const distance = ({ placement }: ProjectionTable) => tablePosition.setFromMatrixPosition(placement).distanceToSquared(camera)
        next.sort((a, b) => distance(a) - distance(b))
        next.length = formationTableLimit
      }
      const placementChanged = next.length !== active.length || next.some((table, index) => table !== active[index])
      if (!changed && !animate && !placementChanged) return
      if (changed || animate) {
        const deck = floor * 7 + parkedSurveyHeight
        // Keep the yard view steady while the aircraft are inside it. Zoom out together if a route extends beyond it.
        let halfX = projection.halfX, halfZ = projection.halfZ
        for (const { pose } of projected) {
          halfX = Math.max(halfX, Math.abs(pose.x - projection.x))
          halfZ = Math.max(halfZ, Math.abs(pose.z - projection.z))
        }
        const scale = Math.min(rig.extent.x / halfX, rig.extent.z / halfZ)
        airborne = 0
        maxHeight = 0
        for (const point of projected) {
          const { pose } = point
          const lift = Math.max(0, pose.y - deck)
          if (lift > .05) airborne++
          maxHeight = Math.max(maxHeight, lift)
          point.x = rig.center.x + (pose.x - projection.x) * scale
          point.y = rig.center.y + rig.extent.x * .52 * Math.tanh(lift * .05)
          point.z = rig.center.z + (pose.z - projection.z) * scale
          point.yaw = pose.yaw
        }
      }
      active = next
      let slot = 0, line = 0
      for (const { placement } of active) for (const { x, y, z, yaw, color } of projected) {
        local.makeRotationY(yaw).setPosition(x, y, z).multiply(origin)
        instance.multiplyMatrices(placement, local)
        for (const mesh of objects) mesh.setMatrixAt(slot, instance)
        for (const mesh of tinted) mesh.setColorAt(slot, color)
        if (y > rig.center.y + .0002) {
          foot.set(x, rig.center.y - .002, z).applyMatrix4(placement)
          tip.set(x, y, z).applyMatrix4(placement)
          positions.setXYZ(line, foot.x, foot.y, foot.z)
          colors.setXYZ(line++, baseTint.r, baseTint.g, baseTint.b)
          positions.setXYZ(line, tip.x, tip.y, tip.z)
          colors.setXYZ(line++, color.r, color.g, color.b)
        }
        slot++
      }
      for (const mesh of objects) {
        mesh.count = slot
        if (slot) {
          mesh.instanceMatrix.needsUpdate = true
          if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true
        }
      }
      guides.setDrawRange(0, line)
      stems.visible = line > 0
      if (line) positions.needsUpdate = colors.needsUpdate = true
    },
    dispose() {
      for (const mesh of objects) mesh.dispose()
      guides.dispose()
      guideMaterial.dispose()
    },
  }
}
