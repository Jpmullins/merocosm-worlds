import packing from './luma-orchard-packing.json' with { type: 'json' }
import { siteFootprintPlacement, turnSiteOffset } from './luma-site-presets.js'
import type { SiteTurn } from './luma-site-presets.js'
import type { SiteLayout, SiteProp } from './society.js'

export const packingTray = 'luma/orchard-packing-tray'
export const packingStations = packing.stations
export type PackingStation = keyof typeof packingStations
type Stop = { asset: PackingStation; x: number; z: number; floor: number; rotation: SiteTurn; slot: number; start: number }
type PackingLine = { stops: Stop[]; duration: number; period: number }
export const isPackingStation = (asset: string): asset is PackingStation => Object.hasOwn(packingStations, asset)
export const packingInlet = 'luma/orchard-packing-intake'
export const packingOutfeed = 'luma/orchard-packing-collection'

const stationKey = (x: number, z: number, rotation: number) =>
  Math.round(x * 1000) + ',' + Math.round(z * 1000) + ',' + rotation

export function planPackingLines(layouts: readonly SiteLayout[]) {
  const lines: PackingLine[] = []
  const slots = new Map<PackingStation, number>()
  for (const { floor, items } of layouts) {
    const grid = new Map<string, Stop | null>()
    const intakes: Stop[] = []
    for (const { asset, x, z, rotation } of items) {
      if (!isPackingStation(asset)) continue
      const slot = slots.get(asset) ?? 0
      slots.set(asset, slot + 1)
      const key = stationKey(x, z, rotation)
      const stop = { asset, x, z, floor, rotation: rotation as SiteTurn, slot, start: 0 }
      grid.set(key, grid.has(key) ? null : stop)
      if (asset === packingInlet) intakes.push(stop)
    }
    for (const intake of intakes) {
      let stop = grid.get(stationKey(intake.x, intake.z, intake.rotation))
      const [dx, dz] = turnSiteOffset(0, packing.length, intake.rotation)
      const stops: Stop[] = []
      let duration = 0
      while (stop) {
        stops.push({ ...stop, start: duration })
        duration += packingStations[stop.asset].duration
        if (stop.asset === packingOutfeed) {
          lines.push({ stops, duration, period: duration + 1.9 })
          break
        }
        stop = grid.get(stationKey(stop.x + dx, stop.z + dz, stop.rotation))
        if (stop?.asset === packingInlet) break
      }
    }
  }
  return lines
}

export function samplePackingTray(line: PackingLine, seconds: number) {
  const time = seconds % line.period
  if (time >= line.duration) return
  const stop = line.stops.findLast(item => item.start <= time)!
  const { tray } = packingStations[stop.asset]
  const age = time - stop.start
  const index = tray.findIndex(frame => frame[0] > age)
  const [a, z, h] = tray[index > 0 ? index - 1 : tray.length - 1]
  const [b, targetZ, targetH] = tray[index > 0 ? index : tray.length - 1]
  const progress = b === a ? 0 : (age - a) / (b - a)
  const blend = progress * progress * (3 - 2 * progress)
  return { stop, age, travel: z + (targetZ - z) * blend, height: h + (targetH - h) * blend }
}

/** Offer the centers of the compatible, open conveyor ends under the placement cursor. */
export function makePackingSnap(items: readonly SiteProp[], exclude?: string) {
  const radius = .76
  type Join = { x: number; z: number; rotation: SiteTurn; before: boolean; seam: { x: number; z: number } }
  const openEnds = new Map<string, Join[]>()
  const cell = (x: number, z: number) => Math.floor(x / radius) + ',' + Math.floor(z / radius)
  const position = (x: number, z: number) => stationKey(x, z, 0)
  const stations = items.filter(item => item.id !== exclude && isPackingStation(item.asset))
  const occupied = new Set(stations.map(item => position(item.x, item.z)))
  for (const station of stations) {
    const rotation = station.rotation as SiteTurn
    const [dx, dz] = turnSiteOffset(0, packing.length, rotation)
    for (const side of [-1, 1]) {
      const before = side < 0
      if (before ? station.asset === packingInlet : station.asset === packingOutfeed) continue
      const x = station.x + dx * side, z = station.z + dz * side
      if (occupied.has(position(x, z))) continue
      const bucket = cell(x, z)
      const ends = openEnds.get(bucket) ?? []
      ends.push({ x, z, rotation, before, seam: { x: (station.x + x) / 2, z: (station.z + z) / 2 } })
      openEnds.set(bucket, ends)
    }
  }
  return (asset: PackingStation, x: number, z: number, rotation?: SiteTurn) => {
    let nearest = radius
    let placement = siteFootprintPlacement(asset, x, z, rotation)
    for (let i = Math.floor((x - radius) / radius); i <= Math.floor((x + radius) / radius); i++)
      for (let j = Math.floor((z - radius) / radius); j <= Math.floor((z + radius) / radius); j++)
        for (const end of openEnds.get(i + ',' + j) ?? []) {
          if (rotation !== undefined && end.rotation !== rotation) continue
          if (end.before ? asset === packingOutfeed : asset === packingInlet) continue
          const distance = Math.hypot(end.x - x, end.z - z)
          if (distance >= nearest) continue
          const next = siteFootprintPlacement(asset, end.x, end.z, end.rotation, end.seam)
          if (next.fits) { nearest = distance; placement = next }
        }
    return placement
  }
}
