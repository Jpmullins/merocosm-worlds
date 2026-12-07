import { Color, DynamicDrawUsage, Group, InstancedMesh, Matrix4 } from 'three'
import type { BufferGeometry, Material, Vector3 } from 'three'
import { nearestSurveyYard, surveyPadKey } from './luma-flight-yard.js'
import type { SurveyDock, SurveyDockMode, SurveyPadPosition } from './luma-flight-yard.js'

export const dispatchBoard = 'luma/survey-dispatch-board'
export const dispatchDrumCount = 24
export const dispatchDrumName = (slot: number) => 'DispatchDrum' + String(slot + 1).padStart(2, '0')

type DrumPart = { geometry: BufferGeometry; material: Material | Material[] }
type Board = SurveyPadPosition & { placement: Matrix4 }
const quarterTurn = Math.PI / 2
const turnTime = .32
const still = new Color('#ffffff'), unassigned = new Color('#454e59')
const face: Record<SurveyDockMode, number> = { standby: 0, ready: 0, launch: 1, away: 1, return: 2, charge: 3 }
const empty: readonly SurveyDock[] = []

/** Each board shares one set of Blender meshes. Its cells follow only their nearest yard's physical pad order. */
export function makeSurveyDispatch(boards: readonly Board[], pivots: readonly Vector3[], parts: readonly DrumPart[]) {
  if (!boards.length || pivots.length !== dispatchDrumCount || !parts.length) return
  const group = new Group()
  group.name = 'Survey dispatch drums'
  const size = boards.length * pivots.length
  const objects = parts.map(({ geometry, material }) => {
    const mesh = new InstancedMesh(geometry, material, size)
    mesh.instanceMatrix.setUsage(DynamicDrawUsage)
    // A single bound is shared across every board. The moving parts retain the usable bound at any angle.
    mesh.frustumCulled = false
    group.add(mesh)
    return mesh
  })
  const cells = boards.flatMap(board => pivots.map(pivot => ({
    board, pivot, key: undefined as string | undefined, mode: 'standby' as SurveyDockMode,
    dock: undefined as SurveyDock | undefined, start: 0, goal: 0, angle: 0, elapsed: turnTime,
  })))
  const built = new Matrix4(), spin = new Matrix4(), offset = new Matrix4()
  const first = pivots[0]
  let linked = 0, turning = 0, previousDocks: readonly SurveyDock[] | undefined
  let modes: Record<SurveyDockMode, number>
  const noModes = () => ({ standby: 0, ready: 0, launch: 0, away: 0, return: 0, charge: 0 })
  modes = noModes()

  function place(slot: number, angle: number) {
    const { board, pivot } = cells[slot]
    spin.makeRotationX(angle)
    offset.makeTranslation(-first.x, -first.y, -first.z)
    built.makeTranslation(pivot.x, pivot.y, pivot.z).multiply(spin).multiply(offset).premultiply(board.placement)
    for (const mesh of objects) mesh.setMatrixAt(slot, built)
  }

  for (let slot = 0; slot < size; slot++) {
    place(slot, 0)
    for (const mesh of objects) mesh.setColorAt(slot, unassigned)
  }
  for (const mesh of objects) mesh.instanceColor!.setUsage(DynamicDrawUsage).needsUpdate = true

  return {
    group, objects,
    get status() { return { boards: boards.length, linked, draws: objects.length, turning, ...modes } },
    connect(yards: readonly (readonly SurveyPadPosition[])[]) {
      linked = 0
      boards.forEach((board, index) => {
        const pads = nearestSurveyYard(board, yards)
        if (pads) linked++
        for (let slot = 0; slot < pivots.length; slot++) {
          const pad = pads?.[slot]
          cells[index * pivots.length + slot].key = pad && surveyPadKey(pad)
        }
      })
      previousDocks = undefined
    },
    update(docks = empty, seconds = 0, animate = false) {
      if (docks !== previousDocks) {
        const byPad = new Map(docks.map(dock => [surveyPadKey(dock.pad), dock]))
        for (const cell of cells) cell.dock = cell.key && byPad.get(cell.key) || undefined
        previousDocks = docks
      }
      modes = noModes()
      turning = 0
      let changedColor = false, changedAngle = false
      for (const [slot, cell] of cells.entries()) {
        const mode = cell.dock?.mode ?? 'standby'
        modes[mode]++
        if (mode !== cell.mode) {
          if ((mode === 'standby') !== (cell.mode === 'standby')) {
            for (const mesh of objects) mesh.setColorAt(slot, mode === 'standby' ? unassigned : still)
            changedColor = true
          }
          if (face[mode] !== face[cell.mode]) {
            const from = cell.angle / quarterTurn
            const steps = face[mode] - from
            cell.start = cell.angle
            cell.goal = (face[mode] - 4 * Math.floor((steps + 2) / 4)) * quarterTurn
            cell.elapsed = 0
          }
          cell.mode = mode
        }
        if (cell.elapsed === turnTime) continue
        cell.elapsed = animate ? Math.min(turnTime, cell.elapsed + Math.max(0, seconds)) : turnTime
        const t = cell.elapsed / turnTime
        if (t < 1) turning++
        cell.angle = t === 1 ? face[mode] * quarterTurn : cell.start + (cell.goal - cell.start) * t * t * (3 - 2 * t)
        place(slot, cell.angle)
        changedAngle = true
      }
      for (const mesh of objects) {
        if (changedColor) mesh.instanceColor!.needsUpdate = true
        if (changedAngle) mesh.instanceMatrix.needsUpdate = true
      }
    },
    dispose() { for (const mesh of objects) mesh.dispose() },
  }
}
