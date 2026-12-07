import settings from '../shared/luma-coverage-field.json' with { type: 'json' }
import type { SiteLayout } from '../shared/society.js'
import type { SurveyBase } from './luma-sector-survey.js'
import { samplingId } from './luma-survey-samples.js'

export const coverageField = 'luma/survey-coverage-field'
export const surveyPadSpacing = settings.spacing
export const coverageTileCount = settings.columns * settings.rows
export const coverageTileName = (index: number) => 'CoverageTile' + String(index + 1).padStart(2, '0')

type Point = { x: number; z: number }
export type CoverageField = Point & { id: string; propId: string; floor: number; rotation: number }
export type CoverageTile = Point & { slot: number; completesAfter: number }
export type CoverageReading = { id: string; tiles: readonly boolean[]; recorded: number }

export const coverageObservationSeconds = settings.readSeconds + (settings.rows - 1) * settings.rowDelay +
  (settings.columns - 1) * settings.columnDelay
export const overCoverageTile = (point: Point, tile: Point) => Math.hypot(point.x - tile.x, point.z - tile.z) <= .18

export function coverageFields(layouts: readonly SiteLayout[]): CoverageField[] {
  return layouts.flatMap(({ floor, items }) => items.filter(item => item.asset === coverageField).map(item => ({
    id: samplingId(floor, item.id), propId: item.id, floor, x: item.x, z: item.z, rotation: item.rotation,
  })))
}

export function coverageTiles(field: CoverageField): CoverageTile[] {
  const angle = field.rotation * Math.PI / 2
  const c = Math.cos(angle), s = Math.sin(angle)
  return Array.from({ length: coverageTileCount }, (_, slot) => {
    const row = Math.floor(slot / settings.columns), column = slot % settings.columns
    const x = (column - (settings.columns - 1) / 2) * settings.spacing
    // Blender's local Y points into Three's negative Z.
    const z = ((settings.rows - 1) / 2 - row) * settings.spacing
    return { slot, x: field.x + x * c + z * s, z: field.z + z * c - x * s,
      completesAfter: settings.readSeconds + row * settings.rowDelay + column * settings.columnDelay }
  })
}

export function assignCoverageField(base: SurveyBase, field: CoverageField) {
  const { apron, pads } = base.layout
  if (apron.floor !== field.floor || pads.length !== coverageTileCount) return
  const tiles = coverageTiles(field)
  const assigned = pads.flatMap(pad => {
    const projection = { x: field.x + pad.x - apron.x, z: field.z + pad.z - apron.z }
    const tile = tiles.find(candidate => overCoverageTile(projection, candidate))
    return tile ? [tile] : []
  })
  if (assigned.length !== coverageTileCount || new Set(assigned.map(tile => tile.slot)).size !== coverageTileCount) return
  return assigned
}
