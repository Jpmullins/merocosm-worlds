import { Euler, Group, InstancedMesh, Matrix4, Quaternion, Vector3 } from 'three'
import type { BufferGeometry, Material } from 'three'
import { siteKit } from '../shared/luma-site-kit.js'
import type { SiteLayout } from '../shared/society.js'
import { sitePropElevation } from './luma-site-layout.js'

export const meadowButterfly = 'luma/meadow-butterfly'
const flowerBeds = new Set(['luma/coneflower-bed', 'luma/foxglove-bed', 'luma/yarrow-bed', 'luma/meadow-daisies', 'luma/woodland-lupine'])
export const isMeadowBed = (asset: string) => flowerBeds.has(asset)
export const meadowCapacity = 12

type MeadowPlant = { height: number; forage?: readonly Vector3[] }
type ButterflyPart = { geometry: BufferGeometry; material: Material | Material[]; wing?: { pivot: Vector3; side: -1 | 1 } }
type Route = { stops: Vector3[]; offset: number; beat: number; seconds: number }

function seedFor(id: string, floor: number) {
  let value = floor + 1
  for (const char of id) value = Math.imul(value ^ char.charCodeAt(0), 16777619)
  return (value >>> 0) / 2 ** 32
}

export function meadowRoutes(layouts: readonly SiteLayout[], plant: (asset: keyof typeof siteKit) => MeadowPlant | undefined): Route[] {
  const patches = layouts.flatMap(({ floor, items }) => items.flatMap(item => {
    if (!isMeadowBed(item.asset)) return []
    const model = plant(item.asset)
    if (!model?.forage || model.forage.length < 2) return []
    const { width, depth, height } = siteKit[item.asset]
    const wide = Math.max(width, depth), angle = item.rotation * Math.PI / 2
    const stops = model.forage.map(point => point.clone().multiply(new Vector3(wide, height / model.height, wide))
      .applyAxisAngle(new Vector3(0, 1, 0), angle).add(new Vector3(item.x, floor * 7 + sitePropElevation(item.asset), item.z)))
    return [{ id: item.id, floor, stops }]
  }))
  return patches.slice(0, meadowCapacity).map(patch => {
    const seed = seedFor(patch.id, patch.floor)
    const stops = [...patch.stops]
    let nearest = 5.3 ** 2
    for (const neighbor of patches) {
      if (neighbor === patch || neighbor.floor !== patch.floor) continue
      const distance = neighbor.stops[0].distanceToSquared(stops[1])
      if (distance >= nearest) continue
      nearest = distance
      stops[2] = neighbor.stops[0]
    }
    return { stops, offset: seed * 3, beat: 6.2 + seed * 2.1, seconds: 2.1 + seed * .55 }
  })
}

export function sampleMeadowFlight(route: Route, time: number, position: Vector3, rotation: Euler) {
  const progress = time / route.seconds + route.offset
  const leg = Math.floor(progress), stops = route.stops
  const from = stops[leg % stops.length], to = stops[(leg + 1) % stops.length]
  const approachedFrom = stops[(leg + stops.length - 1) % stops.length]
  const dx = to.x - from.x, dz = to.z - from.z, span = Math.hypot(dx, dz)
  const travel = Math.min(1, (progress - leg) / .76)
  const ease = travel * travel * (3 - 2 * travel)
  const arch = Math.sin(Math.PI * ease)
  position.lerpVectors(from, to, ease)
  const ripples = Math.sin(time * 9.6 + route.offset) * arch
  position.x += arch * dz * .12
  position.z -= arch * dx * .12
  position.y += arch * Math.min(1.1, .30 + span * .19) + ripples * .086
  const heading = Math.atan2(from.x - approachedFrom.x, from.z - approachedFrom.z)
  const change = Math.atan2(dx, dz) - heading
  const yaw = heading + Math.atan2(Math.sin(change), Math.cos(change)) * Math.min(1, ease * 3)
  rotation.set(-.22 * Math.sin(Math.PI * 2 * ease), yaw, ripples * .27, 'YXZ')
  if (travel === 1) return .95 + Math.sin(time * 5 + route.offset) * .04
  const effort = Math.min(1, arch * 2.8)
  return .74 - .43 * effort + Math.sin(time * Math.PI * 2 * route.beat + route.offset) * .82 * effort
}

export function makeMeadowButterflies(parts: ButterflyPart[], routes: Route[]) {
  const group = new Group()
  const batches = parts.map(({ geometry, material, wing }) => {
    const mesh = new InstancedMesh(geometry, material, routes.length)
    mesh.frustumCulled = false
    group.add(mesh)
    const offset = wing && new Matrix4().makeTranslation(wing.pivot.x, wing.pivot.y, wing.pivot.z)
    return { mesh, wing, offset, inverse: offset?.clone().invert() }
  })
  const position = new Vector3(), rotation = new Euler(), orientation = new Quaternion(), size = new Vector3()
  const base = new Matrix4(), local = new Matrix4(), instance = new Matrix4()
  let lastTime = -1
  function tick(time: number) {
    if (time === lastTime) return
    lastTime = time
    for (const [slot, route] of routes.entries()) {
      const angle = sampleMeadowFlight(route, time, position, rotation)
      orientation.setFromEuler(rotation)
      size.setScalar(.59 + (route.offset % 1) * .18)
      base.compose(position, orientation, size)
      for (const { mesh, wing, offset, inverse } of batches) {
        if (wing && offset && inverse) {
          local.makeRotationZ(wing.side * angle).premultiply(offset).multiply(inverse)
          instance.multiplyMatrices(base, local)
        } else instance.copy(base)
        mesh.setMatrixAt(slot, instance)
      }
    }
    for (const { mesh } of batches) mesh.instanceMatrix.needsUpdate = true
  }
  tick(0)
  return { group, count: routes.length, tick, dispose() { for (const { mesh } of batches) mesh.dispose() } }
}
