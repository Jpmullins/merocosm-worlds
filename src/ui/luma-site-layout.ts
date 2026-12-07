import { vegetationOverview } from '../shared/luma-woodland.js'
import { siteKit } from '../shared/luma-site-kit.js'
import { isWalkway } from '../shared/luma-walkways.js'
import waterfront from '../shared/luma-waterfront.json' with { type: 'json' }
import alder from '../shared/luma-alder-run.json' with { type: 'json' }
import saltglass from '../shared/luma-saltglass.json' with { type: 'json' }
import tideFerry from '../shared/luma-tide-ferry.json' with { type: 'json' }
import type { SiteLayout, SiteProp } from '../shared/society.js'
import type { GroundRect } from './luma-grounds.js'
import { routeFootprint } from '../shared/generated-route.js'

export const turfSurfaceHeight = -.075
export const siteMountHeight = .03
export const tideSampler = 'luma/tide-sampler'
export const waterline = waterfront.waterLevel
export const floatingSamplerBase = waterline - waterfront.buoyDraft
const canalShape: Partial<Record<SiteProp['asset'], { width: number; depth: number }>> = {
  ...waterfront.cuts, 'luma/tide-ferry-crossing': { width: tideFerry.waterWidth, depth: tideFerry.waterDepth },
}
const creekShape: typeof canalShape = alder.cuts
const harborShape: typeof canalShape = saltglass.cuts
const waterShape = { ...canalShape, ...creekShape, ...harborShape }

export function sitePropElevation(asset: SiteProp['asset']) {
  if (asset === 'luma/tide-ferry-crossing') return siteMountHeight + tideFerry.basinBottom
  if (canalShape[asset]) return waterfront.canalFloor
  if (creekShape[asset] || asset === 'luma/alder-heron-shelf') return alder.bed
  if (harborShape[asset]) return saltglass.bed
  if (asset === saltglass.sealLedge.asset) return saltglass.bed
  if (asset === saltglass.dock.asset) return saltglass.dock.bottom
  if (asset === 'luma/quay-pier') return waterfront.pierBottom
  return asset.startsWith('luma/meadow-') || vegetationOverview(asset) ? turfSurfaceHeight : siteMountHeight
}

export function canalWaterCuts(layouts: readonly SiteLayout[]) {
  return waterCutsFor(layouts, canalShape)
}

export function alderWaterCuts(layouts: readonly SiteLayout[]) {
  return waterCutsFor(layouts, creekShape)
}

export function siteWaterCuts(layouts: readonly SiteLayout[]) {
  return waterCutsFor(layouts, waterShape)
}

function waterCutsFor(layouts: readonly SiteLayout[], shapes: typeof canalShape) {
  const cuts: GroundRect[] = []
  for (const { floor, items } of layouts) for (const { asset, x, z, rotation } of items) {
    const shape = shapes[asset]
    if (shape) cuts.push({ floor, x, z, width: rotation % 2 ? shape.depth : shape.width, depth: rotation % 2 ? shape.width : shape.depth })
  }
  function merge(items: GroundRect[], along: 'x' | 'z', across: 'x' | 'z', span: 'width' | 'depth', breadth: 'width' | 'depth') {
    const result: GroundRect[] = []
    items.sort((a,b) => a.floor-b.floor || a[across]-b[across] || a[breadth]-b[breadth] ||
      (a[along]-a[span]/2) - (b[along]-b[span]/2))
    for (const item of items) {
      const last = result.at(-1)
      if (!last || last.floor !== item.floor || last[across] !== item[across] || last[breadth] !== item[breadth] ||
        item[along]-item[span]/2 > last[along]+last[span]/2 + 1e-8) {
        result.push({ ...item })
        continue
      }
      const low = last[along]-last[span]/2
      const high = Math.max(last[along]+last[span]/2, item[along]+item[span]/2)
      last[along] = (low+high)/2
      last[span] = high-low
    }
    return result
  }
  return cuts.length > 1 ? merge(merge(cuts, 'z', 'x', 'depth', 'width'), 'x', 'z', 'width', 'depth') : cuts
}

export function onCanalWater(cuts: readonly GroundRect[], floor: number, x: number, z: number) {
  return cuts.some(cut => cut.floor === floor && Math.abs(cut.x - x) <= cut.width/2 && Math.abs(cut.z - z) <= cut.depth/2)
}

export function cutLandRects(rects: readonly GroundRect[], cuts: readonly GroundRect[]): GroundRect[] {
  if (!cuts.length) return [...rects]
  const onFloor = new Map<number, GroundRect[]>()
  for (const cut of cuts) {
    const group = onFloor.get(cut.floor) ?? []
    group.push(cut)
    onFloor.set(cut.floor, group)
  }
  return rects.flatMap(rect => {
    let land = [rect]
    for (const cut of onFloor.get(rect.floor) ?? []) land = land.flatMap(piece => {
      const x0 = piece.x-piece.width/2, x1 = piece.x+piece.width/2, z0 = piece.z-piece.depth/2, z1 = piece.z+piece.depth/2
      const a = Math.max(x0,cut.x-cut.width/2), b = Math.min(x1,cut.x+cut.width/2)
      const c = Math.max(z0,cut.z-cut.depth/2), d = Math.min(z1,cut.z+cut.depth/2)
      if (a >= b-1e-8 || c >= d-1e-8) return [piece]
      const rest: GroundRect[] = []
      for (const [left,right,front,back] of [[x0,a,z0,z1],[b,x1,z0,z1],[a,b,z0,c],[a,b,d,z1]]) {
        if (right-left > 1e-8 && back-front > 1e-8) rest.push({ x: (left+right)/2, z: (front+back)/2,
          floor: piece.floor, width: right-left, depth: back-front })
      }
      return rest
    })
    return land
  })
}

export function sitePropBounds({ asset, x, z, rotation }: SiteProp, floor: number): GroundRect {
  const { width, depth } = siteKit[asset]
  return { x, z, floor, width: rotation % 2 ? depth : width, depth: rotation % 2 ? width : depth }
}

export function siteWalkwayBounds(layouts: readonly SiteLayout[]): GroundRect[] {
  return layouts.flatMap(({ floor, items }) => items.filter(({ asset }) => isWalkway(asset)).map(item => sitePropBounds(item, floor)))
}

export function siteLayoutBounds(layouts: readonly SiteLayout[]): GroundRect[] {
  return layouts.flatMap(({ floor, items, generated }) => {
    if (!items.length && !generated?.length) return []
    let minX = Infinity, maxX = -Infinity, minZ = Infinity, maxZ = -Infinity
    const props = items.map(item=>sitePropBounds(item,floor))
    for (const item of generated ?? []) {
      if (item.route) {
        const { minX,maxX,minZ,maxZ } = routeFootprint(item.route,item.rotation,item.design.size)
        props.push({ floor,x:item.x+(minX+maxX)/2,z:item.z+(minZ+maxZ)/2,width:maxX-minX,depth:maxZ-minZ })
        continue
      }
      const [w,,d] = item.design.size
      props.push({ floor,x:item.x,z:item.z,width:item.rotation%2?d:w,depth:item.rotation%2?w:d })
    }
    for (const { x,z,width,depth } of props) {
      const halfX = width / 2, halfZ = depth / 2
      minX = Math.min(minX, x - halfX); maxX = Math.max(maxX, x + halfX)
      minZ = Math.min(minZ, z - halfZ); maxZ = Math.max(maxZ, z + halfZ)
    }
    return [{ floor, x: (minX + maxX) / 2, z: (minZ + maxZ) / 2, width: maxX - minX, depth: maxZ - minZ }]
  })
}
