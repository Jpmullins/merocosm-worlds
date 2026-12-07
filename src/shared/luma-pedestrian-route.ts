import design from './luma-walkways.json' with { type: 'json' }
import waterfront from './luma-waterfront.json' with { type: 'json' }
import alder from './luma-alder-run.json' with { type: 'json' }
import promenade from './luma-moving-promenade.json' with { type: 'json' }
import skyGarden from './luma-sky-garden.json' with { type: 'json' }
import tideFerry from './luma-tide-ferry.json' with { type: 'json' }
import type { SiteLayout } from './society.js'
import { turnSiteOffset } from './luma-site-presets.js'
import type { SiteTurn } from './luma-site-presets.js'
import { isWalkway, walkwayEndKey, walkwayPorts } from './luma-walkways.js'
import type { WalkwayAsset } from './luma-walkways.js'

type Point = { x: number; y: number; z: number }
type Lift = { key: string; baseY: number }
type Ferry = { key: string; bank: 1 | -1 }
type Edge = { to: number; points: readonly Point[]; length: number; belt: number; lift?: Lift; ferry?: Ferry }
export type WalkwayLiftRide = Lift & { segment: number }
export type WalkwayFerryRide = Ferry & { segment: number }
type Vertex = { location: Point; floor: number; edges: Edge[]; kind?: string }
export type WalkwayEndpoint = { index: number; floor: number; label: string }
export type PedestrianRoute = { from: WalkwayEndpoint; to: WalkwayEndpoint; points: readonly Point[]; distances: readonly number[];
  length: number; belts?: readonly number[]; lifts?: readonly WalkwayLiftRide[]; ferries?: readonly WalkwayFerryRide[] }
const floorHeight = 7
const deckOffset = .03
const courses: Partial<Record<WalkwayAsset, { path: readonly Point[]; terminal?: string }>> = design.courses
const distance = (a: Point, b: Point) => Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z)
const beltSpeed = promenade.treadPitch * promenade.framesPerSecond / promenade.framesPerTread

function distancesAlong(points: readonly Point[]) {
  let length = 0
  return points.map((point, i) => i ? (length += distance(points[i - 1], point)) : 0)
}

export function planWalkwayRoutes(layouts: readonly SiteLayout[]) {
  const vertices: Vertex[] = []
  const ports = new Map<string, { vertices: number[]; opposite: string }>()
  function vertex(location: Point, floor: number, kind?: Vertex['kind']) {
    vertices.push({ location, floor, kind, edges: [] })
    return vertices.length - 1
  }
  function link(from: number, to: number, inside: Point[] = [], belt = 0, mechanism?: { lift: Lift } | { ferry: Ferry }) {
    const points = [vertices[from].location, ...inside, vertices[to].location]
    const length = distancesAlong(points).at(-1) ?? 0
    vertices[from].edges.push({ to, points, length, belt, ...mechanism })
    const reverse = mechanism && 'ferry' in mechanism
      ? { ferry: { key: mechanism.ferry.key, bank: mechanism.ferry.bank === 1 ? -1 as const : 1 as const } } : mechanism
    vertices[to].edges.push({ to: from, points: [...points].reverse(), length, belt: -belt, ...reverse })
  }
  for (const { floor, items } of layouts) for (const item of items) {
    if (!isWalkway(item.asset)) continue
    if (floor === 100 && (item.asset === 'luma/sky-garden-lift' || item.asset === 'luma/sky-garden-terrace')) continue
    const rotation = item.rotation as SiteTurn
    const y = floor * floorHeight + deckOffset
    function local(x: number, z: number, height = design.deckHeight): Point {
      const [dx,dz] = turnSiteOffset(x,z,rotation)
      return { x: item.x + dx, y: y + height, z: item.z + dz }
    }
    const ends = walkwayPorts(item.asset, rotation, item.x, item.z).map(port => {
      const level = floor + (port.floorOffset ?? 0)
      const index = vertex({ x: port.x, y: level * floorHeight + deckOffset + (port.y ?? design.deckHeight), z: port.z }, level, 'Open end')
      const key = level + ':' + walkwayEndKey(port.x, port.z, port.face, port.y)
      const record = ports.get(key) ?? { vertices: [], opposite: level + ':' + walkwayEndKey(port.x, port.z, (port.face + 2) % 4, port.y) }
      record.vertices.push(index)
      ports.set(key,record)
      return index
    })
    const course = courses[item.asset]
    if (course) {
      const last = course.path.at(-1)!
      const end = course.terminal ? vertex(local(last.x,last.z,last.y),vertices[ends[0]].floor,course.terminal) : ends[1]
      link(ends[0],end,course.path.slice(1,-1).map(point => local(point.x,point.z,point.y)))
    } else if (item.asset === 'luma/sky-garden-lift') {
      const lower = vertex(local(0, 0, skyGarden.deckY), floor)
      const upper = vertex(local(0, 0, skyGarden.deckY + skyGarden.rise), floor + 1)
      link(ends[0], lower)
      link(lower, upper, [], 0, { lift: { key: floor + ':' + item.id, baseY: vertices[lower].location.y } })
      link(upper, ends[1])
    } else if (item.asset === 'luma/tide-ferry-crossing') {
      const south = vertex(local(0,tideFerry.berthZ),floor)
      const north = vertex(local(0,-tideFerry.berthZ),floor)
      link(ends[0],south)
      link(south,north,[],0,{ ferry: { key: floor + ':' + item.id, bank: 1 } })
      link(north,ends[1])
    } else if (item.asset === 'luma/walkway-junction') {
      const meeting = vertex(local(design.junction.x,design.junction.z), floor)
      for (const end of ends) link(end,meeting)
    } else if (item.asset === 'luma/walkway-landing' || item.asset === 'luma/promenade-landing') {
      const ground = design.landing.at(-1)!
      link(ends[0],vertex(local(0,ground.z,ground.y),floor,'Landing'),design.landing.slice(1,-1).map(point => local(0,point.z,point.y)))
    } else if (item.asset === 'luma/walkway-corner') {
      const { x, z, radius } = design.corner
      const curve = Array.from({ length: 15 }, (_, index) => {
        const angle = Math.PI + (index + 1) * Math.PI / 32
        return local(x + radius * Math.cos(angle),z + radius * Math.sin(angle))
      })
      link(ends[0],ends[1],curve)
    } else if (item.asset === 'luma/promenade-moving-walk') {
      const entry = vertex(local(0, promenade.rideHalfLength), floor)
      const exit = vertex(local(0, -promenade.rideHalfLength), floor)
      link(ends[0], entry)
      link(entry, exit, [], beltSpeed)
      link(exit, ends[1])
    } else if (item.asset === 'luma/quay-bridge' || item.asset === 'luma/alder-footbridge') {
      const profile = item.asset === 'luma/quay-bridge' ? waterfront.bridge : alder.bridge
      link(ends[0],ends[1],profile.slice(1,-1).map(point => local(point.x,0,point.y)))
    } else link(ends[0],ends[1])
  }
  for (const [key, entry] of ports) {
    if (key >= entry.opposite || entry.vertices.length !== 1) continue
    const other = ports.get(entry.opposite)
    if (other?.vertices.length === 1) link(entry.vertices[0],other.vertices[0])
  }

  const components: WalkwayEndpoint[][] = [], componentOf = new Int32Array(vertices.length).fill(-1)
  for (let first = 0; first < vertices.length; first++) {
    if (componentOf[first] !== -1) continue
    const members = [first], ends: number[] = []
    componentOf[first] = components.length
    for (let i = 0; i < members.length; i++) {
      const index = members[i], node = vertices[index]
      if (node.edges.length === 1 && node.kind) ends.push(index)
      for (const edge of node.edges) {
        if (componentOf[edge.to] !== -1) continue
        componentOf[edge.to] = components.length
        members.push(edge.to)
      }
    }
    if (ends.length < 2) {
      // A closed loop has no open ends. Use two separated points on its deck.
      const start = ends[0] ?? first
      const far = members.reduce((best, next) => distance(vertices[start].location, vertices[next].location) >
        distance(vertices[start].location, vertices[best].location) ? next : best, start)
      ends.splice(0,ends.length,start,far)
    }
    const names = [...new Set(ends)].map(index => {
      const spot = vertices[index]
      return { index, floor: spot.floor,
        label: `${spot.edges.length === 1 ? spot.kind : 'Walkway'} · ${Math.round(spot.location.x * 10) / 10}, ${Math.round(spot.location.z * 10) / 10} · Floor ${spot.floor + 1}` }
    })
    components.push(names.length > 1 ? names : [])
  }

  return {
    endpoints: components.flat(),
    destinations(from: WalkwayEndpoint) {
      return (components[componentOf[from.index]] ?? []).filter(end => end.index !== from.index)
    },
    route(from: WalkwayEndpoint, to: WalkwayEndpoint): PedestrianRoute | undefined {
      if (from.index === to.index || componentOf[from.index] !== componentOf[to.index]) return
      const { points, belts, lifts, ferries } = shortestWalk(vertices,from.index,to.index)
      const distances = distancesAlong(points), length = distances.at(-1) ?? 0
      if (length > 0) return { from, to, points, distances, length, ...(belts.some(Boolean) && { belts }),
        ...(lifts.length && { lifts }), ...(ferries.length && { ferries }) }
    },
  }
}

function shortestWalk(vertices: Vertex[], from: number, to: number) {
  type Candidate = { index: number; length: number }
  const heap: Candidate[] = []
  function enqueue(item: Candidate) {
    let i = heap.length
    heap.push(item)
    while (i > 0) {
      const parent = (i - 1) >> 1
      if (heap[parent].length <= item.length) break
      heap[i] = heap[parent]
      i = parent
    }
    heap[i] = item
  }
  function dequeue() {
    const first = heap[0], last = heap.pop()!
    if (!heap.length) return first
    let i = 0
    while (i * 2 + 1 < heap.length) {
      let child = i * 2 + 1
      if (child + 1 < heap.length && heap[child + 1].length < heap[child].length) child++
      if (last.length <= heap[child].length) break
      heap[i] = heap[child]
      i = child
    }
    heap[i] = last
    return first
  }
  const lengths = new Float64Array(vertices.length).fill(Infinity)
  const previous: ({ from: number; edge: Edge } | undefined)[] = new Array(vertices.length)
  lengths[from] = 0
  enqueue({ index: from, length: 0 })
  while (heap.length) {
    const current = dequeue()
    if (current.index === to) break
    if (current.length !== lengths[current.index]) continue
    for (const edge of vertices[current.index].edges) {
      const length = current.length + edge.length
      if (length >= lengths[edge.to]) continue
      lengths[edge.to] = length
      previous[edge.to] = { from: current.index, edge }
      enqueue({ index: edge.to, length })
    }
  }
  const chain: Edge[] = []
  for (let index = to; index !== from;) {
    const step = previous[index]
    if (!step) return { points: [], belts: [], lifts: [], ferries: [] }
    chain.push(step.edge)
    index = step.from
  }
  const points = [vertices[from].location], belts: number[] = [], lifts: WalkwayLiftRide[] = [], ferries: WalkwayFerryRide[] = []
  for (const edge of chain.reverse()) for (const next of edge.points.slice(1)) {
    if (distance(next,points[points.length - 1]) > .0001) {
      if (edge.lift) lifts.push({ ...edge.lift, segment: points.length - 1 })
      if (edge.ferry) ferries.push({ ...edge.ferry, segment: points.length - 1 })
      points.push(next)
      belts.push(edge.belt)
    }
  }
  return { points, belts, lifts, ferries }
}

function segmentAt(route: PedestrianRoute, along: number) {
  let low = 0, high = route.points.length - 1
  while (high - low > 1) {
    const mid = (low + high) >> 1
    if (route.distances[mid] > along) high = mid
    else low = mid
  }
  return low
}

export function pedestrianBeltSpeed(route: PedestrianRoute, metres: number) {
  return route.belts && metres < route.length ? route.belts[segmentAt(route, metres)] || 0 : 0
}

export function pedestrianLiftAt(route: PedestrianRoute, metres: number) {
  return route.lifts?.find(lift => metres >= route.distances[lift.segment] && metres < route.distances[lift.segment + 1])
}

export function pedestrianFerryAt(route: PedestrianRoute, metres: number) {
  return route.ferries?.find(ride => metres >= route.distances[ride.segment] && metres < route.distances[ride.segment + 1])
}

export function ferryBoardingLimit(route: PedestrianRoute, metres: number, ready?: (key: string, bank: Ferry['bank']) => boolean) {
  const waiting = route.ferries?.find(ride => metres <= route.distances[ride.segment] - tideFerry.boardingDistance + 1e-6 &&
    ready && !ready(ride.key,ride.bank))
  return waiting ? route.distances[waiting.segment] - tideFerry.boardingDistance : Infinity
}

export const easeLift = (progress: number) => {
  const t = Math.max(0, Math.min(1, progress))
  return t * t * (3 - 2 * t)
}

export function walkwayLiftPosition(route: PedestrianRoute, lift: WalkwayLiftRide, metres: number) {
  const { segment, baseY } = lift
  const start = route.distances[segment], end = route.distances[segment + 1]
  const goingUp = route.points[segment + 1].y > route.points[segment].y
  const amount = easeLift((metres - start) / (end - start))
  const height = goingUp ? amount * skyGarden.rise : (1 - amount) * skyGarden.rise
  const before = metres < start, after = metres >= end
  const opening = before ? easeLift((start - metres) / skyGarden.doorClearance)
    : after ? easeLift((metres - end) / skyGarden.doorClearance) : 0
  return { y: baseY + height, height, lower: (before && goingUp || after && !goingUp) ? opening : 0,
    upper: (before && !goingUp || after && goingUp) ? opening : 0 }
}

export function walkwayFerryPosition(route: PedestrianRoute, ride: WalkwayFerryRide, metres: number) {
  const { segment, bank } = ride
  const start = route.distances[segment], end = route.distances[segment + 1]
  const t = (metres - start) / (end - start)
  const offset = bank * tideFerry.berthZ * (1 - 2 * easeLift(t))
  const atDeparture = metres < start ? easeLift((start - metres - .36) / .81) : 0
  const atArrival = metres >= end ? easeLift((metres - end) / .72) : 0
  const wake = t > 0 && t < 1 ? Math.sin(Math.PI * t) ** .61 : 0
  return { offset, south: bank === 1 ? atDeparture : atArrival, north: bank === -1 ? atDeparture : atArrival,
    wakeSouth: bank === 1 ? wake : 0, wakeNorth: bank === -1 ? wake : 0 }
}

export function advancePedestrianRoute(route: PedestrianRoute, metres: number, seconds: number, pace: number, boardingLimit = Infinity) {
  if (!route.belts && !route.lifts && !route.ferries) return Math.min(route.length, metres + seconds * pace)
  for (let segment = segmentAt(route, metres); seconds > 0 && segment < route.points.length - 1; segment++) {
    const end = Math.min(route.distances[segment + 1],boardingLimit)
    const speed = route.lifts?.some(ride => ride.segment === segment) ? skyGarden.rideSpeed
      : route.ferries?.some(ride => ride.segment === segment) ? tideFerry.voyageSpeed : pace + (route.belts?.[segment] ?? 0)
    if (speed <= 0) return metres
    const time = (end - metres) / speed
    if (seconds < time) return metres + seconds * speed
    metres = end
    if (metres >= boardingLimit) return metres
    seconds -= time
  }
  return metres
}

function pointAt(route: PedestrianRoute, metres: number): Point {
  const along = Math.max(0,Math.min(metres,route.length))
  const low = segmentAt(route, along), high = low + 1
  const from = route.points[low], to = route.points[high]
  const lift = route.lifts?.find(ride => ride.segment === low)
  if (lift) return { x: from.x, y: walkwayLiftPosition(route, lift, along).y, z: from.z }
  const fraction = (along - route.distances[low]) / (route.distances[high] - route.distances[low])
  const progress = route.ferries?.some(ride => ride.segment === low) ? easeLift(fraction) : fraction
  return { x: from.x + (to.x - from.x) * progress, y: from.y + (to.y - from.y) * progress, z: from.z + (to.z - from.z) * progress }
}

export function samplePedestrianRoute(route: PedestrianRoute, metres: number) {
  const lift = pedestrianLiftAt(route, metres)
  if (lift) {
    const point = pointAt(route, metres)
    const exit = route.points[lift.segment + 2] ?? route.points[lift.segment + 1]
    return { ...point, yaw: Math.atan2(exit.x - point.x, exit.z - point.z) }
  }
  const lead = pointAt(route,metres+.38), trail = pointAt(route,metres-.23)
  return { ...pointAt(route,metres), yaw: Math.atan2(lead.x - trail.x,lead.z - trail.z) }
}
