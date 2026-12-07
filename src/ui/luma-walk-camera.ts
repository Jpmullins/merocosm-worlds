import { pedestrianLiftAt, samplePedestrianRoute } from '../shared/luma-pedestrian-route.js'
import type { PedestrianRoute } from '../shared/luma-pedestrian-route.js'

export const walkEyeHeight = 1.62

export function walkCameraFrame(route: PedestrianRoute, metres: number) {
  const point = samplePedestrianRoute(route, metres)
  const behind = samplePedestrianRoute(route, metres - .65)
  const ahead = samplePedestrianRoute(route, metres + 1.8)
  const dx = ahead.x - behind.x, dz = ahead.z - behind.z
  const span = Math.hypot(dx, dz)
  const heading = span > .0001 ? Math.atan2(dx, dz) : point.yaw
  const pitch = span > .0001 && !pedestrianLiftAt(route, metres) ? Math.max(-.14, Math.min(.14, (ahead.y - behind.y) / span)) : 0
  const y = point.y + walkEyeHeight
  return {
    position: [point.x, y, point.z] as const,
    target: [point.x + 6 * Math.sin(heading), y + 6 * pitch, point.z + 6 * Math.cos(heading)] as const,
  }
}
