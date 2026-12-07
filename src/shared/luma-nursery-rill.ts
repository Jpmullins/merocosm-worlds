import design from './luma-nursery-rill.json' with { type: 'json' }
import { siteFootprintPlacement, turnSiteOffset } from './luma-site-presets.js'
import type { SiteTurn } from './luma-site-presets.js'
import type { SiteLayout, SiteProp } from './society.js'

export type RillAsset = keyof typeof design.pieces
type Piece = { inlet?: string; outlets: string[]; source?: boolean }
type Socket = { x: number; z: number; nx: number; nz: number }
type RillPlacement = { asset: RillAsset; piece: Piece; prop: SiteProp; slot: number }

export const rillSluice = 'luma/nursery-rill-sluice'
export const rillSluiceClip = 'Raise the nursery sluice'
export const rillLiftSeconds = 53 / 24
const halfCell = design.cell / 2
const matingTolerance = .045
const directions: Record<string, [number, number]> = { front: [0, 1], back: [0, -1], left: [-1, 0], right: [1, 0] }
const socket = (prop: SiteProp, side: string): Socket => {
  const [nx, nz] = turnSiteOffset(...directions[side], prop.rotation as SiteTurn)
  return { x: prop.x + nx * halfCell, z: prop.z + nz * halfCell, nx, nz }
}

export function isNurseryRill(asset: string): asset is RillAsset {
  return Object.hasOwn(design.pieces, asset)
}

const bucket = (value: number) => Math.floor(value / matingTolerance)
const key = (x: number, z: number, nx: number, nz: number) => x + ',' + z + ',' + nx + ',' + nz

/** Resolve visible irrigation on each floor. A junction with overlapping inlets is left dry. */
export function planNurseryRills(layouts: readonly SiteLayout[]) {
  const slots = new Map<RillAsset, boolean[]>()
  let sources = 0, connected = 0, pieces = 0
  for (const layout of layouts) {
    const placed: RillPlacement[] = []
    const inlets = new Map<string, { position: Socket; index: number }[]>()
    const flow: number[] = []
    for (const prop of layout.items) {
      const { asset } = prop
      if (!isNurseryRill(asset)) continue
      const piece: Piece = design.pieces[asset]
      const index = placed.length
      const batch = slots.get(asset) ?? []
      placed.push({ asset, piece, prop, slot: batch.length })
      batch.push(false)
      slots.set(asset, batch)
      if (piece.source) { sources++; flow.push(index) }
      if (piece.inlet) {
        const position = socket(prop, piece.inlet)
        const cell = key(bucket(position.x), bucket(position.z), position.nx, position.nz)
        const mates = inlets.get(cell)
        if (mates) mates.push({ position, index })
        else inlets.set(cell, [{ position, index }])
      }
    }
    const visited = new Set<number>()
    for (let head = 0; head < flow.length; head++) {
      const index = flow[head]
      if (visited.has(index)) continue
      visited.add(index)
      const { asset, prop, piece, slot } = placed[index]
      slots.get(asset)![slot] = true
      for (const outlet of piece.outlets) {
        const { x, z, nx, nz } = socket(prop, outlet)
        let target: number | undefined
        let ambiguous = false
        for (let dx = -1; dx <= 1 && !ambiguous; dx++) for (let dz = -1; dz <= 1 && !ambiguous; dz++) {
          for (const { position, index: candidate } of inlets.get(key(bucket(x) + dx, bucket(z) + dz, -nx, -nz)) ?? []) {
            if (candidate === index || Math.hypot(x - position.x, z - position.z) > matingTolerance) continue
            if (target !== undefined) { ambiguous = true; break }
            target = candidate
          }
        }
        if (!ambiguous && target !== undefined && !visited.has(target)) flow.push(target)
      }
    }
    pieces += placed.length
    connected += visited.size
  }
  return { slots, pieces, sources, connected, dry: pieces - connected }
}

type End = Socket & { inlet: boolean }
const turns = [0, 1, 2, 3] as const
function endsOf(asset: RillAsset, prop: SiteProp): End[] {
  const piece: Piece = design.pieces[asset]
  const ends = piece.outlets.map(side => ({ ...socket(prop, side), inlet: false }))
  if (piece.inlet) ends.push({ ...socket(prop, piece.inlet), inlet: true })
  return ends
}

export function makeNurseryRillSnap(items: readonly SiteProp[], exclude?: string) {
  const radius = .73
  const bins = new Map<string, End[]>()
  const bin = (x: number, z: number, end: End) => key(x, z, end.nx, end.nz) + ',' + Number(end.inlet)
  const cell = (value: number) => Math.floor(value / radius)
  for (const prop of items) {
    if (prop.id === exclude || !isNurseryRill(prop.asset)) continue
    for (const end of endsOf(prop.asset, prop)) {
      const id = bin(cell(end.x), cell(end.z), end)
      const entries = bins.get(id)
      if (entries) entries.push(end)
      else bins.set(id, [end])
    }
  }
  function *matches(end: End, tolerance: number) {
    const opposite = { ...end, nx: -end.nx, nz: -end.nz, inlet: !end.inlet }
    for (let i = cell(end.x - tolerance); i <= cell(end.x + tolerance); i++)
      for (let j = cell(end.z - tolerance); j <= cell(end.z + tolerance); j++)
        for (const other of bins.get(bin(i, j, opposite)) ?? []) {
          const distance = Math.hypot(other.x - end.x, other.z - end.z)
          if (distance <= tolerance) yield { other, distance }
        }
  }
  function occupied(end: End) {
    return !matches(end, matingTolerance).next().done
  }
  return (asset: RillAsset, x: number, z: number, rotation?: SiteTurn) => {
    let best = siteFootprintPlacement(asset, x, z, rotation)
    let nearest = radius
    for (const turn of rotation === undefined ? turns : [rotation]) {
      for (const end of endsOf(asset, { asset, id: '', rotation: turn, x, z })) {
        for (const { other, distance } of matches(end, nearest)) {
          if (distance >= nearest || occupied(other)) continue
          const candidate = siteFootprintPlacement(asset, x + other.x - end.x, z + other.z - end.z, turn, other)
          if (candidate.fits) { nearest = distance; best = candidate }
        }
      }
    }
    return best
  }
}
