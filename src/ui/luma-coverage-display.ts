import { DynamicDrawUsage, Group, InstancedMesh, Matrix4 } from 'three'
import type { BufferGeometry, Material, Vector3 } from 'three'
import type { CoverageReading } from './luma-coverage-grid.js'

type Field = { id: string; placement: Matrix4; editableId?: string }
type TilePart = { geometry: BufferGeometry; material: Material | Material[] }
const turnSeconds = .56

/** All fields share the same Blender leaf geometry. Only the tiles with new readings turn. */
export function makeCoverageDisplay(fields: readonly Field[], pivots: readonly Vector3[], parts: readonly TilePart[]) {
  if (!fields.length || !pivots.length || !parts.length) return
  const group = new Group()
  group.name = 'Survey coverage tile indicators'
  const cells = fields.flatMap(field => pivots.map((pivot, index) => ({ field, pivot, index, angle: 0 })))
  const objects = parts.map(({ geometry, material }) => {
    const mesh = new InstancedMesh(geometry, material, cells.length)
    mesh.instanceMatrix.setUsage(DynamicDrawUsage)
    mesh.userData.editableIds = cells.map(cell => cell.field.editableId)
    mesh.frustumCulled = false
    group.add(mesh)
    return mesh
  })
  const offset = new Matrix4().makeTranslation(-pivots[0].x, -pivots[0].y, -pivots[0].z)
  const matrix = new Matrix4()
  let recorded = 0, turning = 0

  function place(slot: number, angle: number) {
    const { field, pivot } = cells[slot]
    matrix.makeRotationX(angle).setPosition(pivot).multiply(offset).premultiply(field.placement)
    for (const mesh of objects) mesh.setMatrixAt(slot, matrix)
  }
  for (let slot = 0; slot < cells.length; slot++) place(slot, 0)
  for (const mesh of objects) mesh.instanceMatrix.needsUpdate = true

  return {
    group, objects,
    get status() { return { fields: fields.length, cells: cells.length, recorded, turning, draws: objects.length } },
    update(readings: readonly CoverageReading[], seconds: number, animate: boolean) {
      const byId = new Map(readings.map(reading => [reading.id, reading.tiles]))
      const step = Math.min(.1, Math.max(0, seconds)) / turnSeconds
      let changed = false
      recorded = turning = 0
      for (const [slot, cell] of cells.entries()) {
        const target = byId.get(cell.field.id)?.[cell.index] ? 1 : 0
        recorded += target
        if (target === cell.angle) continue
        cell.angle = !animate ? target : cell.angle < target ? Math.min(target, cell.angle + step) : Math.max(target, cell.angle - step)
        if (cell.angle !== target) turning++
        const t = cell.angle
        place(slot, Math.PI * t * t * (3 - 2 * t))
        changed = true
      }
      if (changed) for (const mesh of objects) mesh.instanceMatrix.needsUpdate = true
      return changed
    },
    dispose() { for (const mesh of objects) mesh.dispose() },
  }
}
