import type { SocietyNode } from '../shared/society.js'
import type { GroundRect } from './luma-grounds.js'
import { nodePosition } from './organization-map-layout.js'

type Position = NonNullable<SocietyNode['position']>
type Axis = { x: number; z: number }
type Stop = Position & { id: string; name: string; turns: number; side: Axis }
type RailEnd = Position & { id: string; name: string; doors: 'Left' | 'Right' }
export type TramLine = { id: string; ends: readonly [RailEnd, RailEnd]; length: number; yaw: number; track: GroundRect }
export type TramPhase = 'parked' | 'closing' | 'travelling' | 'opening' | 'boarding'
export type TramPose = Position & { yaw: number; wheelDistance: number; doorOpening: number; doorSide: RailEnd['doors'] }
export const tramStationSize = { width: 3.24, length: 7.76, height: 3.005 }
export const tramTrackWidth = 2.16
export const tramTrackModuleLength = 4
export const tramEndClearance = 3.45
export const tramPlatformOffset = 2.5
const directions: readonly Axis[] = [{ x: 1, z: 0 }, { x: 0, z: -1 }, { x: -1, z: 0 }, { x: 0, z: 1 }]
const overlaps = (a: GroundRect, b: GroundRect) => a.floor === b.floor &&
  Math.abs(a.x-b.x) < (a.width+b.width)/2 + .08 && Math.abs(a.z-b.z) < (a.depth+b.depth)/2 + .08

export function tramStationFootprint(position: Position, turns: number): GroundRect {
  const { width, length } = tramStationSize
  return { ...position, width: turns % 2 ? length : width, depth: turns % 2 ? width : length }
}

export function campusTramLines(nodes: readonly SocietyNode[], obstacles: readonly (GroundRect & { owner?: string })[]): TramLine[] {
  const stops = nodes.flatMap((node, index) => {
    if (node.kind === 'agent' || node.appearance?.asset !== 'luma/tram-station') return []
    const turns = node.appearance.rotation ?? 0
    return [{ ...nodePosition(node, index, nodes.length), id: node.id, name: node.name, turns, side: directions[turns] }]
  })
  const candidates = stops.flatMap((start, index) => stops.slice(index + 1).flatMap(end => {
    const line = connect(start, end)
    return line ? [line] : []
  })).sort((a,b) => a.length-b.length || a.id.localeCompare(b.id))
  const occupied = new Set<string>(), lines: TramLine[] = []
  for (const line of candidates) {
    const [start, end] = line.ends
    if (occupied.has(start.id) || occupied.has(end.id) || lines.some(other => overlaps(other.track, line.track))) continue
    if (obstacles.some(obstacle => obstacle.owner !== start.id && obstacle.owner !== end.id && overlaps(obstacle, line.track))) continue
    occupied.add(start.id); occupied.add(end.id)
    lines.push(line)
  }
  return lines
}

function connect(start: Stop, end: Stop): TramLine | undefined {
  if (start.floor !== end.floor || start.turns % 2 !== end.turns % 2) return
  const locate = (stop: Stop): RailEnd => ({ x: stop.x + stop.side.x * tramPlatformOffset, z: stop.z + stop.side.z * tramPlatformOffset,
    id: stop.id, name: stop.name, floor: stop.floor, doors: stop.turns === start.turns ? 'Left' : 'Right' })
  const a = locate(start), b = locate(end)
  const parallelX = start.side.x === 0
  if ((parallelX ? a.z !== b.z : a.x !== b.x)) return
  const length = Math.hypot(b.x-a.x, b.z-a.z)
  if (length < 10) return
  const footprint = length + tramEndClearance*2
  const track = { x: (a.x+b.x)/2, z: (a.z+b.z)/2, floor: a.floor, width: parallelX ? footprint : tramTrackWidth, depth: parallelX ? tramTrackWidth : footprint }
  return { id: a.id + ':' + b.id, ends: [a,b], length, yaw: start.turns*Math.PI/2, track }
}

export function newCampusTramStops(nodes: readonly SocietyNode[], obstacles: readonly GroundRect[], floor: number) {
  const plot = nodes.map((node,index) => ({ ...nodePosition(node,index,nodes.length), width: 19, depth: 19 }))
  const sameFloor = [...obstacles,...plot].filter(item => item.floor === floor)
  const minX = Math.min(0, ...sameFloor.map(item => item.x-item.width/2)), maxX = Math.max(0, ...sameFloor.map(item => item.x+item.width/2))
  const minZ = Math.min(0, ...sameFloor.map(item => item.z-item.depth/2)), maxZ = Math.max(0, ...sameFloor.map(item => item.z+item.depth/2))
  const center = (low: number, high: number) => Math.round((low+high)/2)
  const offset = sameFloor.length ? 4 : 0
  const x = center(minX,maxX), z = center(minZ,maxZ)
  const choices = [
    { a: { x: x-16, z: Math.ceil(maxZ)+offset }, b: { x: x+16, z: Math.ceil(maxZ)+offset }, turns: 3 },
    { a: { x: x-16, z: Math.floor(minZ)-offset }, b: { x: x+16, z: Math.floor(minZ)-offset }, turns: 1 },
    { a: { x: Math.ceil(maxX)+offset, z: z-16 }, b: { x: Math.ceil(maxX)+offset, z: z+16 }, turns: 0 },
    { a: { x: Math.floor(minX)-offset, z: z-16 }, b: { x: Math.floor(minX)-offset, z: z+16 }, turns: 2 },
  ]
  const choice = choices.find(({ a,b,turns }) => [a,b].every(p => {
    const section = tramStationFootprint({ ...p, floor }, turns)
    return Math.abs(section.x)+section.width/2+tramPlatformOffset+tramTrackWidth/2 <= 10000 &&
      Math.abs(section.z)+section.depth/2+tramPlatformOffset+tramTrackWidth/2 <= 10000
  }))
  return choice && { a: { ...choice.a, floor }, b: { ...choice.b, floor }, rotation: choice.turns }
}

export type TramStatus = { phase: TramPhase; stop: string; keepingService: boolean; arrivals: number }

export function createCampusTram(line: TramLine) {
  let phase: TramPhase = 'parked', endpoint = 0, elapsed = 0, keepingService = false, arrivals = 0
  const travelSeconds = Math.max(3, line.length/4.2)
  const duration: Record<TramPhase,number> = { parked: Infinity, closing: .9, travelling: travelSeconds, opening: .9, boarding: 2.7 }
  const direction = Math.sign((line.ends[1].x-line.ends[0].x)*Math.sin(line.yaw) + (line.ends[1].z-line.ends[0].z)*Math.cos(line.yaw))
  const ease = (t: number) => t*t*(3-2*t)
  const other = () => 1-endpoint
  const statusStop = () => line.ends[phase === 'travelling' || phase === 'closing' ? other() : endpoint]
  function enter(next: TramPhase) { phase = next; elapsed = 0 }
  return {
    line,
    get pose(): TramPose {
      const here = line.ends[endpoint], to = line.ends[other()], t = elapsed/duration[phase]
      const travelled = phase === 'travelling' ? ease(t) : 0
      const offset = endpoint === 0 ? travelled : 1-travelled
      const doorOpening = phase === 'travelling' ? 0 : phase === 'opening' ? ease(t) : phase === 'closing' ? 1-ease(t) : 1
      return { x: here.x+(to.x-here.x)*travelled, z: here.z+(to.z-here.z)*travelled, floor: here.floor,
        yaw: line.yaw, wheelDistance: direction*line.length*offset, doorOpening, doorSide: here.doors }
    },
    get status(): TramStatus {
      return { phase, stop: statusStop().name, keepingService, arrivals }
    },
    get stopId() { return statusStop().id },
    run() {
      keepingService = true
      if (phase === 'parked') enter('closing')
    },
    park() {
      keepingService = false
      if (phase === 'boarding') enter('parked')
    },
    advance(seconds: number) {
      if (!Number.isFinite(seconds) || seconds <= 0) return
      while (seconds > 0 && phase !== 'parked') {
        const used = Math.min(seconds,duration[phase]-elapsed)
        elapsed = Math.min(duration[phase],elapsed+used)
        seconds -= used
        if (elapsed < duration[phase]) break
        switch (phase) {
          case 'closing': enter('travelling'); break
          case 'travelling': endpoint = other(); arrivals++; enter('opening'); break
          case 'opening': enter(keepingService ? 'boarding' : 'parked'); break
          case 'boarding': enter(keepingService ? 'closing' : 'parked'); break
        }
      }
    },
  }
}
