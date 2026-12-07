export type FloorPoint = { x: number; z: number }
export type RoomFootprint = { minX: number; maxX: number; minZ: number; maxZ: number }

export function floorDistance(a: FloorPoint, b: FloorPoint) {
  return Math.hypot(b.x - a.x, b.z - a.z)
}

function contains(rect: RoomFootprint, point: FloorPoint) {
  return point.x >= rect.minX && point.x <= rect.maxX && point.z >= rect.minZ && point.z <= rect.maxZ
}

export function intersectsFurniture(from: FloorPoint, to: FloorPoint, rect: RoomFootprint) {
  let first = 0, last = 1
  for (const [position, direction, low, high] of [
    [from.x, to.x - from.x, rect.minX, rect.maxX],
    [from.z, to.z - from.z, rect.minZ, rect.maxZ],
  ]) {
    if (Math.abs(direction) < 1e-7) {
      if (position < low || position > high) return false
      continue
    }
    const a = (low - position) / direction, b = (high - position) / direction
    first = Math.max(first, Math.min(a, b))
    last = Math.min(last, Math.max(a, b))
    if (first > last) return false
  }
  return true
}

/** Route a crew member's center between the inflated furniture rectangles. */
export function routeAcrossRoom(start: FloorPoint, destination: FloorPoint, floor: RoomFootprint, furniture: RoomFootprint[]) {
  if (!contains(floor, start) || !contains(floor, destination) ||
      furniture.some(rect => contains(rect, start) || contains(rect, destination))) return undefined
  const unobstructed = (a: FloorPoint, b: FloorPoint) => !furniture.some(rect => intersectsFurniture(a, b, rect))
  if (unobstructed(start, destination)) return [destination]
  const clearance = .055
  const corners = furniture.flatMap(rect => [rect.minX - clearance, rect.maxX + clearance].flatMap(x =>
    [rect.minZ - clearance, rect.maxZ + clearance].map(z => ({ x, z }))))
    .filter(point => contains(floor, point) && !furniture.some(rect => contains(rect, point)))
  const points = [start, destination, ...corners]
  const costs = points.map((_point, i) => i === 0 ? 0 : Infinity)
  const from = new Array<number>(points.length).fill(-1)
  const visited = new Set<number>()
  for (;;) {
    let current = -1, best = Infinity
    for (let i = 0; i < costs.length; i++) {
      if (costs[i] < best && !visited.has(i)) { best = costs[i]; current = i }
    }
    if (current < 0) return undefined
    if (current === 1) {
      const path: FloorPoint[] = []
      for (let i = 1; i !== 0; i = from[i]) path.push(points[i])
      return path.reverse()
    }
    visited.add(current)
    for (let i = 1; i < points.length; i++) {
      if (visited.has(i)) continue
      const tentative = costs[current] + floorDistance(points[current], points[i])
      if (tentative < costs[i] && unobstructed(points[current], points[i])) {
        costs[i] = tentative
        from[i] = current
      }
    }
  }
}
