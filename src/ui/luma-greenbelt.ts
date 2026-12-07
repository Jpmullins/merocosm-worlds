import { BufferGeometry, Float32BufferAttribute } from 'three'
import { siteKit } from '../shared/luma-site-kit.js'
import type { GreenbeltOverviewAsset } from '../shared/luma-greenbelt.js'
import type { GroundRect } from './luma-grounds.js'
import { turfSurfaceHeight } from './luma-site-layout.js'

const tau = Math.PI * 2
const steps = 160
const offsets = [0, 5, 11, 17, 25, 33, 44, 56, 71, 91, 115, 145, 183, 233, 303, 400, 480]
const models = [
  ['luma/wind-pine-copse-overview', 'luma/wind-pine-copse'],
  ['luma/copperleaf-grove-overview', 'luma/copperleaf-grove'],
  ['luma/stratified-limestone-overview', 'luma/stratified-limestone'],
] as const
export type GreenbeltPart = {
  asset: GreenbeltOverviewAsset
  owner: string
  position: { x: number; z: number; floor: 0 }
  width: number
  depth: number
  height: number
  rotation: number
  elevation: number
  surfaceIndex: number
}

export function greenbeltGround(core: GroundRect | undefined, occupied: readonly GroundRect[] = []) {
  if (!core || core.floor !== 0) return
  let minX = core.x - core.width / 2, maxX = core.x + core.width / 2
  let minZ = core.z - core.depth / 2, maxZ = core.z + core.depth / 2
  for (const rect of occupied) {
    if (rect.floor) continue
    minX = Math.min(minX, rect.x - rect.width / 2 - 5)
    maxX = Math.max(maxX, rect.x + rect.width / 2 + 5)
    minZ = Math.min(minZ, rect.z - rect.depth / 2 - 5)
    maxZ = Math.max(maxZ, rect.z + rect.depth / 2 + 5)
  }
  const width = maxX - minX, depth = maxZ - minZ
  if (Math.max(width, depth) > 380) return
  return { x: (minX + maxX) / 2, z: (minZ + maxZ) / 2, floor: 0, width, depth }
}

function fade(distance: number, first: number, last: number) {
  const t = Math.max(0, Math.min(1, (distance - first) / (last - first)))
  return t * t * (3 - 2 * t)
}

function heightAt(x: number, z: number, distance: number) {
  const bank = Math.sin(.036 * x + .017 * z) * Math.cos(.028 * z - .009 * x)
  const pockets = Math.sin(.082 * x - .055 * z + .3) * Math.sin(.072 * z + .028 * x)
  const hills = Math.max(0, .5 + .46 * Math.sin(.019 * x + .026 * z + 2.1)) ** 2
  const crest = Math.max(0, .48 + .5 * Math.cos(.014 * x - .019 * z)) ** 2
  const low = fade(distance, 7, 41) * (2.3 + 2.8 * bank + 1.4 * pockets)
  const high = fade(distance, 30, 146) * (1.7 + 30 * hills + 20 * crest + 5.4 * bank)
  return turfSurfaceHeight + low + high
}

function random(slot: number) {
  let mixed = Math.imul(slot + 73, 0x9e3779b1)
  mixed ^= mixed >>> 16
  mixed = Math.imul(mixed, 0x846ca68b)
  return ((mixed ^ mixed >>> 16) >>> 0) / 0x100000000
}

export function makeGreenbelt(core: GroundRect) {
  const halfX = core.width / 2, halfZ = core.depth / 2
  const corner = Math.atan2(halfZ, halfX)
  // The four inner corners are explicit vertices so the turf and hill mesh share exactly the same boundary.
  const angles = [...Array.from({ length: steps }, (_, index) => index * tau / steps),
    corner, Math.PI - corner, Math.PI + corner, tau - corner].sort((a, b) => a - b)
    .filter((angle, index, all) => index === 0 || angle - all[index - 1] > 1e-7)
  const directions = angles.map(angle => {
    const x = Math.cos(angle), z = Math.sin(angle)
    const edge = Math.min(halfX / Math.abs(x), halfZ / Math.abs(z))
    return { x, z, edge }
  })
  const vertices: number[] = [], tint: number[] = [], indices: number[] = []
  const trees: GreenbeltPart[] = []
  const scale = Math.max(1, Math.hypot(halfX, halfZ) / 85)
  const cross = directions.length
  for (const [ring, offset] of offsets.entries()) {
    const distance = offset * scale
    for (const [column, dir] of directions.entries()) {
      const index = ring * cross + column
      const x = core.x + dir.x * (distance + dir.edge), z = core.z + dir.z * (distance + dir.edge)
      const y = heightAt(x, z, distance)
      vertices.push(x, y, z)
      const terrain = (.55 + .34 * Math.sin(.061 * x + .099 * z) * Math.cos(.12 * z - .043 * x)) * fade(distance, 0, 19)
      tint.push(1 - terrain * .23, 1 - terrain * .35, 1 - terrain * .09)
      if (ring) {
        const behind = index - cross, next = (column + 1) % cross + ring * cross
        indices.push(behind, next, index, behind, next - cross, next)
      }
      if (ring < 3 || ring > 11) continue
      const step = ring < 6 ? 11 : 15
      const bandSlot = (column + ring * 4) % cross
      const cell = Math.floor(bandSlot / step)
      if (bandSlot % step !== Math.floor(random(ring * 23 + cell) * step)) continue
      const scatter = random(index)
      const patch = .48 + .43 * Math.sin(.055 * x + .04 * z) * Math.cos(.015 * x - .064 * z + .2)
      if (scatter > patch + .18) continue
      const [asset, full] = models[scatter < .16 ? 2 : Math.sin(x * .085 + z * .032) > -.17 ? 0 : 1]
      const dimensions = siteKit[full]
      const size = .70 + random(index * 3 + 9) * .72
      trees.push({ asset, owner: 'greenbelt-' + index, position: { x, z, floor: 0 },
        width: dimensions.width * size, depth: dimensions.depth * size, height: dimensions.height * size,
        rotation: random(index * 7) * tau, elevation: y - .24, surfaceIndex: index })
    }
  }
  const geometry = new BufferGeometry()
  geometry.setAttribute('position', new Float32BufferAttribute(vertices, 3))
  geometry.setAttribute('color', new Float32BufferAttribute(tint, 3))
  geometry.setIndex(indices)
  geometry.computeVertexNormals()
  geometry.computeBoundingSphere()
  return { geometry, trees, fogStart: 126 + Math.hypot(halfX, halfZ) * .79, fogEnd: 290 * scale + Math.max(halfX, halfZ) }
}
