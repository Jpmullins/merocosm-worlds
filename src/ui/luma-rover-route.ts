import { CurvePath, LineCurve3, QuadraticBezierCurve3, Vector3 } from 'three'
import type { WorldHandoff } from '../shared/world-work.js'
import type { CampusCrossing, CampusRoute, GroundPoint, RoverStop } from './luma-grounds.js'

export type RoverCampus = { routes: readonly CampusRoute[]; roverStops: ReadonlyMap<string, RoverStop> }
type GroundRoute = { path: CurvePath<Vector3>; crossing?: CampusCrossing; crossingDistance?: number }
const pathHeight = .044
const bayHeight = .110
const idleAtCrossing = 3.6
const dwell = 1.45
const cruiseSpeed = 3.6
export const roverScale = .82
export const freightCargoMount = { y: .872 * roverScale, z: -.177 * roverScale }
const smooth = (x: number) => { x = Math.max(0, Math.min(1, x)); return x * x * (3 - 2 * x) }

function throughCampus(campus: RoverCampus, from: string, to: string) {
  const queue = [from]
  const edges = new Map<string, { before: string; edge: CampusRoute }>()
  for (let index = 0; index < queue.length; index++) {
    const id = queue[index]
    if (id === to) break
    for (const edge of campus.routes) {
      const next = edge.from === id ? edge.to : edge.to === id ? edge.from : undefined
      if (!next || next === from || edges.has(next)) continue
      queue.push(next)
      edges.set(next, { before: id, edge })
    }
  }
  if (!edges.has(to)) return []
  const journey: { from: string; edge: CampusRoute }[] = []
  for (let id = to; id !== from;) {
    const { before, edge } = edges.get(id)!
    journey.unshift({ from: before, edge })
    id = before
  }
  return journey
}

function roundPath(points: Vector3[], crossing: CampusCrossing | undefined): GroundRoute {
  let head = points[0]
  const path = new CurvePath<Vector3>()
  const cross = crossing && new Vector3(crossing.position.x, head.y, crossing.position.z)
  let traversed = 0
  let crossingDistance: number | undefined

  function line(to: Vector3) {
    const length = head.distanceTo(to)
    if (length > .001) {
      if (cross && Math.abs(head.distanceTo(cross) + cross.distanceTo(to) - length) < .001) {
        crossingDistance = traversed + head.distanceTo(cross)
      }
      path.add(new LineCurve3(head, to))
      traversed += length
    }
    head = to
  }

  for (let i = 1; i < points.length - 1; i++) {
    const [before, corner, after] = [points[i - 1], points[i], points[i + 1]]
    const approach = before.clone().sub(corner)
    const exit = after.clone().sub(corner)
    const rounding = Math.min(.66, approach.length() / 3, exit.length() / 3)
    const entry = corner.clone().add(approach.setLength(rounding))
    const leave = corner.clone().add(exit.setLength(rounding))
    line(entry)
    const turn = new QuadraticBezierCurve3(entry, corner, leave)
    path.add(turn)
    traversed += turn.getLength()
    head = leave
  }
  line(points.at(-1)!)
  return { path, crossing, crossingDistance }
}

/** Visual parcel movement follows the same paved centerlines used by the campus map. */
export function planLumaRover(campus: RoverCampus, handoff: WorldHandoff) {
  if (handoff.kind !== 'delivery') return undefined
  return planRover(campus, handoff.fromPlaceId, handoff.toPlaceId)
}

export function freightDockPose(stop: RoverStop, arriving: boolean) {
  const yaw = stop.rotation + (arriving ? -Math.PI / 2 : Math.PI / 2)
  return { x: stop.position.x - Math.sin(yaw) * freightCargoMount.z, y: stop.position.floor * 7 + bayHeight,
    z: stop.position.z - Math.cos(yaw) * freightCargoMount.z, yaw, distance: 0, phase: 'arrived' as const, crossingProgress: undefined }
}

export function planFreightRover(campus: RoverCampus, from: string, to: string) {
  const arrivalDock = campus.roverStops.get(to)
  if (!arrivalDock) return
  return planRover(campus, from, to, arrivalDock)
}

function planRover(campus: RoverCampus, fromId: string, toId: string, arrivalDock?: RoverStop) {
  const stop = campus.roverStops.get(fromId)
  if (!stop) return undefined
  if (arrivalDock && arrivalDock.position.floor !== stop.position.floor) return
  const journey = throughCampus(campus, fromId, toId)
  if (!journey.length) return undefined
  const floor = stop.position.floor * 7
  const point = ({ x, z }: GroundPoint) => new Vector3(x, floor + pathHeight, z)
  const points = [point(arrivalDock ? freightDockPose(stop, false) : stop.position)]
  let crossing: CampusCrossing | undefined
  for (const { from, edge } of journey) {
    const ordered = edge.from === from ? edge.points : [...edge.points].reverse()
    for (const position of ordered) {
      if (points.at(-1)!.distanceToSquared(point(position)) > 1e-6) points.push(point(position))
    }
    crossing ??= edge.crossing
  }
  if (arrivalDock) points.push(point(freightDockPose(arrivalDock, true)))
  const route = roundPath(points, crossing)
  const length = route.path.getLength()
  const yieldAt = route.crossingDistance === undefined ? undefined : Math.max(0, route.crossingDistance - 1.55)
  const first = (yieldAt ?? length) / cruiseSpeed + .5
  const waitUntil = first + (yieldAt === undefined ? 0 : idleAtCrossing)
  const finish = yieldAt === undefined ? first : waitUntil + (length - yieldAt) / cruiseSpeed + .5
  const start = new Vector3(), heading = new Vector3()

  return {
    duration: finish + dwell,
    crossing: yieldAt !== undefined ? crossing : undefined,
    sample(seconds: number) {
      const yielding = yieldAt !== undefined && seconds >= first && seconds < waitUntil
      const progress = seconds < first ? (yieldAt ?? length) * smooth(seconds / first)
        : yielding ? yieldAt! : (yieldAt ?? length) + (length - (yieldAt ?? length)) * smooth((seconds - waitUntil) / Math.max(finish - waitUntil, .001))
      const t = progress / Math.max(.001, length)
      route.path.getPoint(t, start)
      route.path.getPoint(Math.min(1, t + .001), heading).sub(route.path.getPoint(Math.max(0, t - .001)))
      const yaw = Math.atan2(heading.x, heading.z)
      const startRamp = (bayHeight - pathHeight) * (1 - smooth(progress / 1.45))
      const endRamp = arrivalDock ? (bayHeight - pathHeight) * (1 - smooth((length - progress) / 1.45)) : 0
      return {
        x: start.x, y: start.y + Math.max(startRamp, endRamp), z: start.z, yaw, distance: progress,
        phase: seconds >= finish ? 'arrived' : yielding ? 'yielding' : 'driving',
        crossingProgress: yielding ? smooth((seconds - first - .45) / 2.7) : undefined,
      } as const
    },
  }
}
