import layouts from './luma-site-layouts.json' with { type: 'json' }
import { siteFinishPalette, siteKit } from './luma-site-kit.js'
import type { SiteKitAsset } from './luma-site-kit.js'
import type { SiteProp } from './society.js'

export type SitePresetId = keyof typeof layouts
export type SiteTurn = 0 | 1 | 2 | 3
export const sitePresetIds = Object.keys(layouts) as SitePresetId[]
export const sitePresets = layouts

export function turnSiteOffset(x: number, z: number, rotation: SiteTurn): [number, number] {
  if (rotation === 1) return [z, -x]
  if (rotation === 2) return [-x, -z]
  if (rotation === 3) return [-z, x]
  return [x, z]
}

function isSiteKitAsset(asset: string): asset is SiteKitAsset {
  return Object.hasOwn(siteKit, asset)
}

export type OutdoorPlacement = { x: number; z: number; rotation: SiteTurn; width: number; depth: number; fits: boolean; join?: { x: number; z: number } }

export function siteFootprintPlacement(asset: SiteKitAsset, x: number, z: number, rotation: SiteTurn = 0, join?: OutdoorPlacement['join']): OutdoorPlacement {
  const shape = siteKit[asset]
  const [width, depth] = rotation % 2 ? [shape.depth, shape.width] : [shape.width, shape.depth]
  const fits = Math.abs(x) + width / 2 <= 10_000 && Math.abs(z) + depth / 2 <= 10_000
  return { x, z, rotation, width, depth, fits, join }
}

export function stampSitePreset(preset: SitePresetId, rotation: SiteTurn, x: number, z: number, prefix: string, available: number): SiteProp[] | undefined {
  const { items } = sitePresets[preset]
  if (items.length > available || !Number.isFinite(x) || !Number.isFinite(z)) return
  const placed: SiteProp[] = []
  for (const item of items) {
    const asset = item.asset
    if (!isSiteKitAsset(asset)) return
    const [offsetX, offsetZ] = turnSiteOffset(item.x, item.z, rotation)
    const nextX = x + offsetX, nextZ = z + offsetZ
    const nextRotation = (item.rotation + rotation) % 4
    const shape = siteKit[asset]
    const [width, depth] = nextRotation % 2 ? [shape.depth, shape.width] : [shape.width, shape.depth]
    if (Math.abs(nextX) + width / 2 > 10_000 || Math.abs(nextZ) + depth / 2 > 10_000) return
    const finish = 'finish' in item ? item.finish : undefined
    if (finish !== undefined && !siteFinishPalette(asset)?.options.some(option => option.id === finish)) return
    placed.push({ id: prefix + '-' + (placed.length + 1), asset, x: nextX, z: nextZ, rotation: nextRotation, ...(finish && { finish }) })
  }
  return placed
}
