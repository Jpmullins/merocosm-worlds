import type { SiteProp } from '../shared/society.js'
import type { SiteTurn } from '../shared/luma-site-presets.js'
import type { GroundRect } from './luma-grounds.js'
import { sitePropBounds } from './luma-site-layout.js'

export const meadowWidths = [12, 24, 40] as const
export type MeadowWidth = typeof meadowWidths[number]
export const woodlandWidths = [24, 40, 64] as const
export type WoodlandWidth = typeof woodlandWidths[number]
export type PlantingBrush = { kind: 'meadow'; width: MeadowWidth } | { kind: 'woodland'; width: WoodlandWidth }

const meadowPlants = [
  { asset: 'luma/meadow-bank', space: 0 },
  { asset: 'luma/meadow-birch', space: 1 },
  { asset: 'luma/meadow-limestone', space: 2 },
  { asset: 'luma/meadow-fern', space: 3 },
  { asset: 'luma/meadow-silvergrass', space: 3 },
  { asset: 'luma/meadow-daisies', space: 3 },
  { asset: 'luma/meadow-silvergrass', space: 3 },
  { asset: 'luma/meadow-fern', space: 3 },
  { asset: 'luma/meadow-daisies', space: 3 },
  { asset: 'luma/meadow-silvergrass', space: 3 },
  { asset: 'luma/meadow-daisies', space: 3 },
  { asset: 'luma/meadow-fern', space: 3 },
] as const

const woodlandPlants = [
  { asset: 'luma/wind-pine-copse', space: 0 },
  { asset: 'luma/copperleaf-grove', space: 0 },
  { asset: 'luma/silver-alder', space: 0 },
  { asset: 'luma/alder-coppice', space: 0 },
  { asset: 'luma/stratified-limestone', space: 1 },
  { asset: 'luma/woodland-fallen-log', space: 1 },
  { asset: 'luma/woodland-juniper', space: 2 },
  { asset: 'luma/woodland-lady-fern', space: 2 },
  { asset: 'luma/woodland-lupine', space: 2 },
  { asset: 'luma/woodland-juniper', space: 2 },
  { asset: 'luma/woodland-lupine', space: 2 },
  { asset: 'luma/woodland-lupine', space: 2 },
  { asset: 'luma/woodland-juniper', space: 2 },
  { asset: 'luma/woodland-lupine', space: 2 },
  { asset: 'luma/woodland-juniper', space: 2 },
] as const

const round = (value: number) => Math.round(value * 100) / 100
const overlaps = (a: GroundRect, b: GroundRect, clearance: number) =>
  Math.abs(a.x - b.x) < (a.width + b.width) / 2 + clearance && Math.abs(a.z - b.z) < (a.depth + b.depth) / 2 + clearance

type PlantingOrigin = { x: number; z: number; floor: number }

export function plantMeadow(origin: PlantingOrigin, width: MeadowWidth, prefix: string, available: number,
  blocked: readonly GroundRect[], existing: readonly SiteProp[]) {
  return plantLandscape(origin, { kind: 'meadow', width }, prefix, available, blocked, existing)
}

export function plantLandscape(origin: PlantingOrigin, { kind, width }: PlantingBrush, prefix: string, available: number,
  blocked: readonly GroundRect[], existing: readonly SiteProp[]) {
  const plants = kind === 'woodland' ? woodlandPlants : meadowPlants
  const half = width / 2
  if (![origin.x, origin.z].every(Number.isFinite) || Math.abs(origin.x) + half > 10_000 || Math.abs(origin.z) + half > 10_000) return
  if (available < 1) return []
  const vicinity = { ...origin, width, depth: width }
  const obstacles = blocked.filter(box => box.floor === origin.floor && overlaps(box, vicinity, .28))
  const plantings = existing.map(part => sitePropBounds(part, origin.floor)).filter(box => overlaps(box, vicinity, .12))

  // A fixed seed per point keeps the same arrangement across retries and renders.
  let seed = Math.imul(Math.round(origin.x * 100), 73856093) ^ Math.imul(Math.round(origin.z * 100), 19349663) ^ origin.floor ^ width
  function random() {
    seed = (Math.imul(seed, 1664525) + 1013904223) | 0
    return (seed >>> 0) / 2 ** 32
  }
  const cells = Math.max(1, Math.floor(width / (kind === 'woodland' ? 3 : 2.5)))
  const spacing = width / cells
  const candidates = Array.from({ length: cells * cells }, (_, index) => {
    const col = index % cells, row = Math.floor(index / cells)
    const x = round(origin.x - half + spacing * (col + .21 + random() * .58))
    const z = round(origin.z - half + spacing * (row + .21 + random() * .58))
    const choice = plants[Math.floor(random() * plants.length)]
    const prop = { id: prefix + '-' + (index + 1), asset: choice.asset, x, z, rotation: Math.floor(random() * 4) as SiteTurn }
    return { prop, box: sitePropBounds(prop, origin.floor), space: choice.space }
  }).sort((a, b) => a.space - b.space)
  const placed: SiteProp[] = []
  // Reserve some ground for smaller plants before permitting more canopy clusters.
  const canopyLimit = kind === 'woodland' ? Math.max(1, Math.round(width * width / 285)) : Infinity
  let canopy = 0
  for (const { prop, box, space } of candidates) {
    if (space === 0 && canopy >= canopyLimit) continue
    if (Math.abs(box.x - origin.x) + box.width / 2 > half || Math.abs(box.z - origin.z) + box.depth / 2 > half ||
      obstacles.some(other => overlaps(box, other, .28)) || plantings.some(other => overlaps(box, other, .12))) continue
    placed.push(prop)
    if (space === 0) canopy++
    plantings.push(box)
    if (placed.length >= available) break
  }
  return placed
}
