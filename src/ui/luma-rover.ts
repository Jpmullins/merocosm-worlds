import { worldAssetUrl } from './world-asset-url.js'
import { Group, Mesh, Texture, Vector3 } from 'three'
import type { BufferGeometry, Material, Scene } from 'three'
import type { WorldHandoff } from '../shared/world-work.js'
import { createAssetCharacter, loadCharacterLibrary, retainCharacterLibrary } from './agent-character-assets.js'
import { bundledModelLoader } from './bundled-model-loader.js'
import { planLumaRover, roverScale } from './luma-rover-route.js'
import type { RoverCampus } from './luma-rover-route.js'
import type { CampusCrossing } from './luma-grounds.js'

const wheelRadius = .223 * roverScale

export function disposeRoverModels(models: Group[]) {
  const geometries = new Set<BufferGeometry>(), materials = new Set<Material>(), textures = new Set<Texture>()
  for (const model of models) model.traverse(object => {
    if (!(object instanceof Mesh)) return
    geometries.add(object.geometry)
    for (const material of [object.material].flat()) materials.add(material)
  })
  for (const geometry of geometries) geometry.dispose()
  for (const material of materials) {
    for (const value of Object.values(material)) if (value instanceof Texture) textures.add(value)
    material.dispose()
  }
  for (const texture of textures) texture.dispose()
}

export function assembleLumaRover(body: Group, wheel: Group) {
  const points: unknown = body.userData.lumaWheelPivots
  if (!Array.isArray(points) || points.length !== 4 || !points.every(point =>
    Array.isArray(point) && point.length === 3 && point.every(Number.isFinite))) throw new Error('LUMA rover is missing its four wheel pivots')
  const group = new Group()
  group.scale.setScalar(roverScale)
  group.add(body)
  const wheels = points.map(point => {
    const pivot = new Group(), spin = wheel.clone()
    pivot.position.fromArray(point)
    pivot.add(spin)
    group.add(pivot)
    return { pivot, spin }
  })
  return {
    group,
    update(distance: number, steering = 0) {
      for (const { pivot, spin } of wheels) {
        if (pivot.position.z > 0) pivot.rotation.y = steering
        spin.rotation.x = distance / wheelRadius
      }
    },
    dispose() { disposeRoverModels([body, wheel]) },
  }
}

export function poseRoverCrossing(technician: ReturnType<typeof createAssetCharacter>, crossing: CampusCrossing | undefined,
  progress: number | undefined, seconds: number, axis: Vector3) {
  technician.figure.visible = !!crossing && progress !== undefined
  if (!crossing || progress === undefined) return
  axis.set(Math.cos(crossing.rotation), 0, -Math.sin(crossing.rotation))
  technician.figure.position.set(crossing.position.x, crossing.position.floor * 7 + .065, crossing.position.z)
    .addScaledVector(axis, (progress * 2 - 1) * 1.53)
  technician.figure.rotation.y = Math.atan2(axis.x, axis.z) - .12
  technician.setMotion(progress === 0 || progress === 1 ? 'Idle' : 'Walk')
  technician.tick(Math.min(seconds, .075))
}

type Trip = { route: WorldHandoff; plan: NonNullable<ReturnType<typeof planLumaRover>> }
export function makeLumaRover(scene: Scene, campus: RoverCampus, fallback: (handoffs: WorldHandoff[]) => void) {
  const pending: Trip[] = []
  let model: ReturnType<typeof assembleLumaRover> | undefined
  let pedestrian: ReturnType<typeof createAssetCharacter> | undefined
  let releaseCrew: (() => void) | undefined
  let trip: Trip | undefined
  let started = 0, loading = false, closed = false, unavailable = false
  let phase: ReturnType<Trip['plan']['sample']>['phase'] | undefined
  const crossingAxis = new Vector3()

  async function load() {
    loading = true
    const base = worldAssetUrl('luma-assets/')
    const loader = bundledModelLoader()
    try {
      const [body, wheel, library] = await Promise.all([
        loader.loadAsync(new URL('service-rover.glb', base).href),
        loader.loadAsync(new URL('service-rover-wheel.glb', base).href),
        loadCharacterLibrary(),
      ])
      if (closed) { disposeRoverModels([body.scene, wheel.scene]); return }
      model = assembleLumaRover(body.scene, wheel.scene)
      model.group.visible = false
      scene.add(model.group)
      releaseCrew = retainCharacterLibrary(library)
      pedestrian = createAssetCharacter(library, 'campus-crossing-technician', { character: 'luma-field' })
      pedestrian.figure.position.set(0, 0, 0)
      pedestrian.figure.scale.setScalar(.57)
      pedestrian.figure.visible = false
      scene.add(pedestrian.figure)
    } catch {
      unavailable = true
      if (!closed) fallback(pending.splice(0).map(item => item.route))
    } finally {
      loading = false
    }
  }

  function clear() {
    pending.length = 0
    trip = undefined
    phase = undefined
    if (model) model.group.visible = false
    if (pedestrian) pedestrian.figure.visible = false
  }

  return {
    enqueue(route: WorldHandoff) {
      if (unavailable) return false
      const plan = planLumaRover(campus, route)
      if (!plan) return false
      pending.push({ route, plan })
      if (pending.length > 2) pending.shift()
      if (!model && !loading) void load()
      return true
    },
    tick(now: number, seconds: number) {
      if (!model || !pedestrian) return
      if (trip && now - started >= trip.plan.duration) {
        trip = undefined
        phase = undefined
        model.group.visible = pedestrian.figure.visible = false
      }
      if (!trip && pending.length) { trip = pending.shift(); started = now }
      if (!trip) return
      const elapsed = now - started
      const pose = trip.plan.sample(elapsed)
      const next = trip.plan.sample(elapsed + .18)
      const steer = Math.atan2(Math.sin(next.yaw - pose.yaw), Math.cos(next.yaw - pose.yaw))
      phase = pose.phase
      model.group.visible = true
      model.group.position.set(pose.x, pose.y, pose.z)
      model.group.rotation.y = pose.yaw
      model.update(pose.distance, Math.max(-.48, Math.min(.48, steer * 1.9)))
      poseRoverCrossing(pedestrian, trip.plan.crossing, pose.crossingProgress, seconds, crossingAxis)
    },
    clear,
    get phase() { return phase },
    dispose() {
      closed = true
      clear()
      if (model) { scene.remove(model.group); model.dispose() }
      if (pedestrian) { scene.remove(pedestrian.figure); pedestrian.dispose() }
      releaseCrew?.()
    },
  }
}
