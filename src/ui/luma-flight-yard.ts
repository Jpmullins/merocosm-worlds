import type { SocietyNode } from '../shared/society.js'
import { nodePosition } from './organization-map-layout.js'
import type { GroundRect } from './luma-grounds.js'
import { isFlightYardAsset, surveyHubSize } from '../shared/luma-assets.js'
import { surveyPadSpacing } from './luma-coverage-grid.js'

type FloorPosition = { x: number; z: number; floor: number }
export type SurveyPadPosition = FloorPosition
export type SurveyDockMode = 'standby' | 'ready' | 'launch' | 'away' | 'return' | 'charge'
export type SurveyDock = {
  pad: FloorPosition
  readonly mode: SurveyDockMode
  readonly charge: number
}

export const surveyPadKey = ({ floor, x, z }: SurveyPadPosition) => `${floor}/${x}/${z}`

export function nearestSurveyYard(position: SurveyPadPosition, yards: readonly (readonly SurveyPadPosition[])[]) {
  let nearest: readonly SurveyPadPosition[] | undefined, distance = 9 ** 2
  for (const yard of yards) for (const pad of yard) {
    if (pad.floor !== position.floor) continue
    const next = (pad.x - position.x) ** 2 + (pad.z - position.z) ** 2
    if (next < distance) { nearest = yard; distance = next }
  }
  return nearest
}

export const flightApronHeight = .144
export const fieldApronHeight = .161062
export const surveyHubApronHeight = .159
export const flightApronSurface = .136
export const surveyPadWidth = 2.38
export const surveyPadHeight = .273
export const weatherStationClearance = 1.84
export const fieldOutpostSize = { width: 6.22, depth: 4.741, height: 3.1375 }
export const surveyHubDoorX = -6.04
const apronStyles: Record<'hangar' | 'outpost' | 'hub', {
  width: number; depth: number; x: number; z: number; columns: number; rows: number;
  asset: 'luma/flight-apron' | 'luma/field-apron' | 'luma/survey-hub-apron'
}> = {
  hangar: { width: 11.20, depth: 8.24, x: 3.39, z: 8.6, columns: 4, rows: 3, asset: 'luma/flight-apron' },
  outpost: { width: 6.50, depth: 6.36, x: 1.1, z: 5.6, columns: 2, rows: 2, asset: 'luma/field-apron' },
  hub: { width: 17.16, depth: 11.50, x: 3.75, z: 10.42, columns: 6, rows: 4, asset: 'luma/survey-hub-apron' },
}
const surveySkidOffset = .192
const mapAssetInset = .03
export const parkedSurveyHeight = mapAssetInset + flightApronSurface + surveyPadHeight + surveySkidOffset

export function fieldOutpostFootprint(origin: FloorPosition, turns: number) {
  const { width, depth } = fieldOutpostSize
  return { ...origin, width: turns % 2 ? depth : width, depth: turns % 2 ? width : depth }
}

export function surveyHubFootprint(origin: FloorPosition, turns: number) {
  const { width, depth } = surveyHubSize
  return { ...origin, width: turns % 2 ? depth : width, depth: turns % 2 ? width : depth }
}

export function flightYardLayout(origin: FloorPosition, quarterTurns = 0, style: keyof typeof apronStyles = 'hangar') {
  const rotation = quarterTurns * Math.PI / 2
  const point = (x: number, z: number) => ({
    x: origin.x + x * Math.cos(rotation) + z * Math.sin(rotation),
    z: origin.z - x * Math.sin(rotation) + z * Math.cos(rotation),
    floor: origin.floor,
  })
  const { x: centerX, z: centerZ, width, depth, columns, rows, asset: apronAsset } = apronStyles[style]
  const apron = {
    ...point(centerX, centerZ),
    width: quarterTurns % 2 ? depth : width,
    depth: quarterTurns % 2 ? width : depth,
    assetWidth: width,
  }
  const pads = Array.from({ length: rows * columns }, (_, slot) => ({
    ...point(centerX + (slot % columns - (columns - 1) / 2) * surveyPadSpacing, centerZ + (Math.floor(slot / columns) - (rows - 1) / 2) * surveyPadSpacing),
    y: origin.floor * 7 + parkedSurveyHeight,
    yaw: rotation + Math.PI,
  }))
  const weatherSites = style === 'hub' ? [point(13.72, 9.30), point(3.75, 17.55)]
    : style === 'outpost' ? [point(5.64, 5.6), point(1.1, 10.06)] : [point(10.35, 8.60), point(3.39, 14.08)]
  const controller = style === 'hub' ? point(11.82, 5.05) : style === 'outpost' ? point(-1.72, 3.16) : point(8.66, 5.16)
  const beacon = style === 'outpost' ? { ...point(2.18, -.94), elevation: 3.068, rotation } : undefined
  return { apron, pads, columns, controller, weatherSites, rotation, beacon, apronAsset }
}

function clearFootprint(box: GroundRect, blocked: readonly GroundRect[]) {
  return Math.abs(box.x) + box.width/2 <= 10000 && Math.abs(box.z) + box.depth/2 <= 10000 &&
    blocked.every(other => other.floor !== box.floor || Math.abs(other.x-box.x) >= (other.width+box.width)/2+.2 ||
      Math.abs(other.z-box.z) >= (other.depth+box.depth)/2+.2)
}

export function newSurveyHubPosition(blocked: readonly GroundRect[], floor: number, hubs: readonly FloorPosition[]) {
  const plots = blocked.filter(plot => plot.floor === floor)
  const east = Math.max(0, ...plots.map(plot => plot.x + plot.width/2))
  const west = Math.min(0, ...plots.map(plot => plot.x - plot.width/2))
  const north = Math.min(0, ...plots.map(plot => plot.z - plot.depth/2))
  const south = Math.max(0, ...plots.map(plot => plot.z + plot.depth/2))
  const centerX = Math.round((east + west)/2)
  const centerZ = Math.round((north + south)/2)
  const candidates = plots.length ? [
    { position: { x: Math.ceil(east+9), z: centerZ, floor }, rotation: 1 },
    { position: { x: Math.floor(west-9), z: centerZ, floor }, rotation: 3 },
    { position: { x: centerX, z: Math.ceil(south+9), floor }, rotation: 0 },
    { position: { x: centerX, z: Math.floor(north-9), floor }, rotation: 2 },
  ] : [{ position: { x: 0, z: 0, floor }, rotation: 0 }]
  const nearbyHubs = hubs.filter(hub => hub.floor === floor)
  if (nearbyHubs.length) {
    const separation = (site: FloorPosition) => Math.min(...nearbyHubs.map(hub => Math.hypot(hub.x-site.x, hub.z-site.z)))
    candidates.sort((a, b) => separation(b.position) - separation(a.position))
  }
  return candidates.find(({ position, rotation }) => clearFootprint(surveyHubFootprint(position, rotation), plots) &&
    clearFootprint(flightYardLayout(position, rotation, 'hub').apron, plots))
}

export function newFieldOutpostPosition(nodes: readonly SocietyNode[], blocked: readonly GroundRect[], home: FloorPosition) {
  const range = (point: FloorPosition) => Math.hypot(point.x-home.x, point.z-home.z)
  const sites = nodes.flatMap((node, index) => {
    const p = nodePosition(node, index, nodes.length)
    return p.floor === home.floor && node.kind !== 'agent' && !isFlightYardAsset(node.appearance?.asset) &&
      node.appearance?.asset !== 'luma/tram-station' ? [p] : []
  }).sort((a, b) => range(b)-range(a))
  for (const site of [...sites, home]) {
    const steps = [{x: 1,z: 0}, {x: -1,z: 0}, {x: 0,z: 1}, {x: 0,z: -1}]
      .sort((a, b) => (b.x-a.x)*(site.x-home.x) + (b.z-a.z)*(site.z-home.z))
    for (const distance of [10, 14, 21, 29]) for (const step of steps) {
      const position = { x: Math.round(site.x+step.x*distance), z: Math.round(site.z+step.z*distance), floor: home.floor }
      const turns = step.x ? [0,2,1,3] : [1,3,0,2]
      for (const rotation of turns) {
        const { apron } = flightYardLayout(position, rotation, 'outpost')
        if (range(apron) >= 18 && clearFootprint(fieldOutpostFootprint(position, rotation), blocked) &&
          clearFootprint(apron, blocked)) return { position, rotation }
      }
    }
  }
}

export function newFlightYardPosition(nodes: SocietyNode[], floor: number): FloorPosition | undefined {
  const points = nodes.map((node, index) => nodePosition(node, index, nodes.length)).filter(point => point.floor === floor)
  if (!points.length) return { x: 0, z: 0, floor }
  let east = points[0], west = east, south = east, north = east
  for (const point of points) {
    if (point.x > east.x) east = point
    if (point.x < west.x) west = point
    if (point.z > south.z) south = point
    if (point.z < north.z) north = point
  }
  const margin = 25
  return [{ ...east, x: east.x + margin }, { ...west, x: west.x - margin },
    { ...south, z: south.z + margin }, { ...north, z: north.z - margin }]
    .find(point => Math.abs(point.x) <= 10000 && Math.abs(point.z) <= 10000)
}
