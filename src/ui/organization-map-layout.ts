import type { SocietyNode } from '../shared/society.js'
import type { GroundRect } from './luma-grounds.js'
import { configuredFacade, isModularFacade, modularFootprint } from '../shared/luma-architecture-kit.js'

export function nodePosition(node: SocietyNode, index: number, count: number) {
  const width = Math.max(1, Math.ceil(Math.sqrt(count)))
  return node.position ? { ...node.position } : { x: (index % width - (width - 1) / 2) * 19, z: (Math.floor(index / width) - (width - 1) / 2) * 19, floor: 0 }
}

export function organizationBounds(nodes: SocietyNode[], heights: ReadonlyMap<string, number>, furnishedScope?: SocietyNode, grounds?: readonly GroundRect[]) {
  const points = nodes.map((node, index) => {
    const position = nodePosition(node, index, nodes.length), asset = node.appearance?.asset
    if (!furnishedScope && node.kind !== 'agent' && isModularFacade(asset)) {
      const extent = modularFootprint(asset, node.appearance?.rotation ?? 0)
      return { ...position, height: configuredFacade(asset, node.appearance?.facadeModules).height, width: extent.width/2, depth: extent.depth/2 }
    }
    const width = node.kind === 'agent' ? (furnishedScope ? 1.5 : 3) : 9
    return { ...position, height: node.kind === 'agent' ? 3 : heights.get(node.id) ?? 7, width, depth: width }
  })
  if (furnishedScope) points.push({ ...nodePosition(furnishedScope, 0, 1), height: 3.25, width: 5, depth: 5 })
  for (const { x, z, floor, width, depth } of grounds ?? []) {
    points.push({ x: x - width / 2, z: z - depth / 2, floor, height: 0, width: 0, depth: 0 },
      { x: x + width / 2, z: z + depth / 2, floor, height: 0, width: 0, depth: 0 })
  }
  return {
    minX: points.length ? Math.min(...points.map(point => point.x - point.width)) : -8,
    maxX: points.length ? Math.max(...points.map(point => point.x + point.width)) : 8,
    minZ: points.length ? Math.min(...points.map(point => point.z - point.depth)) : -8,
    maxZ: points.length ? Math.max(...points.map(point => point.z + point.depth)) : 8,
    minY: points.length ? Math.min(...points.map(point => point.floor * 7)) : 0,
    maxY: points.length ? Math.max(...points.map(point => point.floor * 7 + point.height + 3)) : 8,
  }
}

/** Fit every bounding-box corner in camera coordinates, including both fields of view. */
export function fitOrganizationCamera(nodes: SocietyNode[], heights: ReadonlyMap<string, number>, aspect: number, furnishedScope?: SocietyNode, grounds?: readonly GroundRect[]) {
  const bounds = organizationBounds(nodes, heights, furnishedScope, grounds)
  const target: [number, number, number] = [(bounds.minX + bounds.maxX) / 2, (bounds.minY + bounds.maxY) / 2, (bounds.minZ + bounds.maxZ) / 2]
  // View a furnished room from its open side, using the same turn as its panoramic back wall.
  const turn = (furnishedScope?.appearance?.rotation ?? 0) * Math.PI / 2
  const sine = Math.sin(turn), cosine = Math.cos(turn)
  const length = Math.hypot(.8, 1.1, 1.2)
  const direction = [.8 * cosine + 1.2 * sine, 1.1, 1.2 * cosine - .8 * sine].map(value => value / length)
  const horizontalLength = Math.hypot(direction[0], direction[2]); const right = [direction[2] / horizontalLength, 0, -direction[0] / horizontalLength]
  const up = [-direction[1] * direction[0] / horizontalLength, horizontalLength, -direction[1] * direction[2] / horizontalLength]
  const verticalTangent = Math.tan(45 * Math.PI / 360); const horizontalTangent = verticalTangent * Math.max(.05, aspect)
  const dot = (a: number[], b: number[]) => a.reduce((sum, value, index) => sum + value * b[index], 0)
  let distance = 16
  for (const x of [bounds.minX, bounds.maxX]) for (const y of [bounds.minY, bounds.maxY]) for (const z of [bounds.minZ, bounds.maxZ]) {
    const corner = [x - target[0], y - target[1], z - target[2]]
    distance = Math.max(distance, dot(direction, corner) + Math.max(Math.abs(dot(right, corner)) / horizontalTangent, Math.abs(dot(up, corner)) / verticalTangent) * 1.12)
  }
  const position = target.map((value, index) => value + direction[index] * distance) as [number, number, number]
  return { position, target, bounds }
}

export type OrganizationProjection = { id: string; agent: boolean; visible: boolean; heightPixels: number; centerDistance: number }
/** Detail and labels follow the viewport, not insertion order; hysteresis reduces boundary churn. */
export function organizationDetailSelection(points: OrganizationProjection[], selected?: string, previous: ReadonlySet<string> = new Set()) {
  const priority = (a: OrganizationProjection, b: OrganizationProjection) => Number(b.id === selected) - Number(a.id === selected) || a.centerDistance - b.centerDistance || b.heightPixels - a.heightPixels || a.id.localeCompare(b.id)
  return {
    agents: points.filter(point => point.agent && (point.id === selected || point.visible && point.heightPixels >= (points.length <= 24 ? previous.has(point.id) ? 8 : 12 : previous.has(point.id) ? 20 : 28))).sort(priority).slice(0, points.length <= 24 ? 24 : 12).map(point => point.id),
    labels: points.filter(point => point.id === selected || point.visible && point.heightPixels >= 6).sort(priority).slice(0, 64).map(point => point.id),
  }
}

export type OrganizationLabelRect = { x: number; y: number; w: number; h: number }
export function placeOrganizationLabel(anchor: OrganizationLabelRect, occupied: OrganizationLabelRect[], width: number, height: number, maxLanes = 3): OrganizationLabelRect | undefined {
  if (width < anchor.w + 12 || height < anchor.h + 12) return
  const x = Math.min(width - anchor.w / 2 - 6, Math.max(anchor.w / 2 + 6, anchor.x))
  for (const lane of [0, ...Array.from({ length: Math.max(0, Math.min(3, maxLanes)) }, (_, i) => [-i - 1, i + 1]).flat()]) {
    const rect = { ...anchor, x, y: anchor.y + lane * (anchor.h + 8) }
    if (rect.y - rect.h / 2 < 6 || rect.y + rect.h / 2 > height - 6) continue
    if (!occupied.some(other => Math.abs(other.x - rect.x) < (other.w + rect.w) / 2 + 4 && Math.abs(other.y - rect.y) < (other.h + rect.h) / 2 + 4)) return rect
  }
}
