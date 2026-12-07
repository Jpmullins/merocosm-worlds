import catalog from './luma-walkways.json' with { type: 'json' }
import type { SiteLayout, SiteProp } from './society.js'
import { siteFootprintPlacement, turnSiteOffset } from './luma-site-presets.js'
import type { OutdoorPlacement, SiteTurn } from './luma-site-presets.js'

export type WalkwayAsset = keyof typeof catalog.ports
type Point = { x: number; z: number }
export type WalkwayPort = Point & { face: number; y?: number; floorOffset?: number }
export type WalkwayPlacement = OutdoorPlacement

export const isWalkway = (asset: string): asset is WalkwayAsset => Object.hasOwn(catalog.ports, asset)
const heightKey = (y = catalog.deckHeight) => Math.round(y * 10_000)
export const walkwayEndKey = (x: number, z: number, face: number, y?: number) =>
  `${Math.round(x * 10_000)}:${Math.round(z * 10_000)}:${heightKey(y)}:${face}`
const turns = [0, 1, 2, 3] as const
const searchRadius = .88
const cell = 2

export function walkwayPorts(asset: WalkwayAsset, rotation: SiteTurn, x: number, z: number): WalkwayPort[] {
  return catalog.ports[asset].map(port => {
    const [dx,dz] = turnSiteOffset(port.x, port.z, rotation)
    return { x: x + dx, z: z + dz, face: (port.face + rotation) % 4, ...('y' in port && { y: port.y }),
      ...('floorOffset' in port && { floorOffset: port.floorOffset }) }
  })
}

export function walkwayPlacement(asset: WalkwayAsset, x: number, z: number, rotation: SiteTurn = 0, join?: Point): WalkwayPlacement {
  return siteFootprintPlacement(asset, x, z, rotation, join)
}

export function makeWalkwaySnap(items: readonly SiteProp[], exclude?: string, floor = 0, layouts: readonly SiteLayout[] = []) {
  // Layouts store decimal world coordinates. Round only the lookup key so that a
  // floating-point remainder cannot leave an already joined end open for another piece.
  type LocatedPort = WalkwayPort & { floor: number }
  const ends = new Map<string, LocatedPort>()
  for (const layout of [{ floor, items }, ...layouts.filter(layout => layout.floor !== floor)]) for (const item of layout.items) {
    if (layout.floor === floor && item.id === exclude || !isWalkway(item.asset)) continue
    for (const end of walkwayPorts(item.asset, item.rotation as SiteTurn, item.x, item.z)) {
      const level = layout.floor + (end.floorOffset ?? 0)
      if (level <= 100) ends.set(level + ':' + walkwayEndKey(end.x, end.z, end.face, end.y), { ...end, floor: level })
    }
  }
  const near = new Map<string, WalkwayPort[]>()
  for (const end of ends.values()) {
    if (ends.has(end.floor + ':' + walkwayEndKey(end.x, end.z, (end.face + 2) % 4, end.y))) continue
    const key = `${end.floor}:${Math.floor(end.x / cell)}:${Math.floor(end.z / cell)}:${heightKey(end.y)}:${end.face}`
    const group = near.get(key) ?? []
    group.push(end)
    near.set(key, group)
  }
  return (asset: WalkwayAsset, x: number, z: number, rotation?: SiteTurn): WalkwayPlacement => {
    let best: WalkwayPlacement | undefined
    let distance = searchRadius ** 2
    for (const turn of rotation === undefined ? turns : [rotation]) {
      for (const port of walkwayPorts(asset, turn, x, z)) {
        const level = floor + (port.floorOffset ?? 0)
        for (let i = Math.floor((port.x - searchRadius) / cell); i <= Math.floor((port.x + searchRadius) / cell); i++) {
          for (let j = Math.floor((port.z - searchRadius) / cell); j <= Math.floor((port.z + searchRadius) / cell); j++) {
            for (const end of near.get(`${level}:${i}:${j}:${heightKey(port.y)}:${(port.face + 2) % 4}`) ?? []) {
              const dx = end.x - port.x, dz = end.z - port.z
              const delta = dx * dx + dz * dz
              if (delta >= distance - 1e-9) continue
              const next = walkwayPlacement(asset, x + dx, z + dz, turn, { x: end.x, z: end.z })
              if (!next.fits) continue
              best = next
              distance = delta
            }
          }
        }
      }
    }
    return best ?? walkwayPlacement(asset, x, z, rotation)
  }
}
