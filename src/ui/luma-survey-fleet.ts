import { worldAssetUrl } from './world-asset-url.js'
import { BufferAttribute, BufferGeometry, Color, DynamicDrawUsage, Group, InstancedMesh, LineBasicMaterial, LineSegments, Matrix4, Mesh, MeshStandardMaterial, Object3D, Texture, Vector3 } from 'three'
import type { Material } from 'three'
import { bundledModelLoader } from './bundled-model-loader.js'
import { surveyAirframes, surveyLiveryMaterials } from './luma-airframes.js'
import type { SurveyAirframe, SurveyFleetLayout } from './luma-airframes.js'
import type { SurveyDock } from './luma-flight-yard.js'
import type { SurveySample } from './luma-survey-samples.js'
import type { SurveyUplinkSight } from './luma-survey-uplink.js'
import { surveyLiveries, surveyLiveryIds } from '../shared/luma-survey-liveries.js'
import type { SurveyLivery } from '../shared/luma-survey-liveries.js'
import type { CoverageReading } from './luma-coverage-grid.js'

export type SurveyDronePose = { x: number; y: number; z: number; yaw: number; bank?: number; rotorAngle?: number; sensorAngle?: number;
  airframe?: SurveyAirframe; livery?: SurveyLivery }
export type SurveyFormation = { id: string; name: string; poses: readonly SurveyDronePose[]; livery?: SurveyLivery }
type LiveryCounts = Partial<Record<SurveyLivery, number>>
const liveryColors = new Map(surveyLiveryIds.map(id => [id, new Color(surveyLiveries[id].color)]))

export const surveyDetailLimit = 48

export function selectSurveyDetail(poses: readonly SurveyDronePose[], camera: Vector3, count = poses.length) {
  const near: { pose: SurveyDronePose; distance: number }[] = []
  for (let i = 0; i < Math.min(poses.length, count); i++) {
    const pose = poses[i]
    const distance = (camera.x - pose.x) ** 2 + (camera.y - pose.y) ** 2 + (camera.z - pose.z) ** 2
    if (distance <= 53 ** 2) near.push({ pose, distance })
  }
  if (near.length > surveyDetailLimit) near.sort((a, b) => a.distance - b.distance)
  return new Set(near.slice(0, surveyDetailLimit).map(({ pose }) => pose))
}
export function surveyFleetCapacities(poses: readonly SurveyDronePose[] = []): SurveyFleetLayout {
  const counts: SurveyFleetLayout = {}
  for (const { airframe = 'survey' } of poses) counts[airframe] = (counts[airframe] ?? 0) + 1
  return counts
}
type SignalPoint = Pick<SurveyDronePose, 'x' | 'y' | 'z'>
export type SurveySignal = { from: SignalPoint; to: SignalPoint; relayed: boolean }
export type SurveyFlight = {
  poses: readonly SurveyDronePose[]
  formations?: readonly SurveyFormation[]
  docks?: readonly SurveyDock[]
  advance: (seconds: number) => void
  report: () => void
  signals?: () => readonly SurveySignal[]
  uplink?: () => SurveyUplinkSight | undefined
  samples?: () => readonly SurveySample[]
  coverage?: () => readonly CoverageReading[]
  activeYards?: () => readonly string[]
}

export function makeSurveySignals(capacity: number) {
  const geometry = new BufferGeometry()
  const position = new BufferAttribute(new Float32Array(capacity * 6), 3).setUsage(DynamicDrawUsage)
  const color = new BufferAttribute(new Float32Array(capacity * 6), 3).setUsage(DynamicDrawUsage)
  geometry.setAttribute('position', position)
  geometry.setAttribute('color', color)
  const material = new LineBasicMaterial({ vertexColors: true, transparent: true, opacity: .64, depthWrite: false, toneMapped: false })
  const mesh = new LineSegments(geometry, material)
  mesh.frustumCulled = false
  mesh.visible = false
  geometry.setDrawRange(0, 0)
  const direct = new Color('#168878'), relay = new Color('#6955ad')
  return {
    mesh,
    get count() { return geometry.drawRange.count / 2 },
    update(signals: readonly SurveySignal[]) {
      const size = Math.min(capacity, signals.length)
      for (let index = 0; index < size; index++) {
        const { from, to, relayed } = signals[index]
        const finish = relayed ? relay : direct
        position.setXYZ(index * 2, from.x, from.y + .26, from.z)
        position.setXYZ(index * 2 + 1, to.x, to.y + .26, to.z)
        color.setXYZ(index * 2, finish.r, finish.g, finish.b)
        color.setXYZ(index * 2 + 1, finish.r, finish.g, finish.b)
      }
      geometry.setDrawRange(0, size * 2)
      mesh.visible = size > 0
      position.needsUpdate = color.needsUpdate = size > 0
    },
    dispose() { geometry.dispose(); material.dispose() },
  }
}

export async function loadSurveyFleet(layout: SurveyFleetLayout) {
  const base = worldAssetUrl('luma-assets/')
  const loader = bundledModelLoader()
  const load = (name: string) => loader.loadAsync(new URL(name + '.glb', base).href)
  const impeller = load('survey-impeller')
  const group = new Group()
  const batches: { airframe: SurveyAirframe; poses: SurveyDronePose[]; fleet: ReturnType<typeof makeSurveyFleet> }[] = []
  try {
    const airframes = Object.keys(surveyAirframes) as SurveyAirframe[]
    const settled = await Promise.allSettled(airframes.map(async airframe => {
      const capacity = layout[airframe]
      if (!capacity) return
      const spec = surveyAirframes[airframe]
      const [body, overview, rotor, optics] = await Promise.all([
        load(spec.model), load(spec.model + '-overview'), impeller, 'optics' in spec ? load(spec.optics) : undefined,
      ])
      const fleet = makeSurveyFleet(body.scene, overview.scene, rotor.scene, capacity, spec.fanScale, optics?.scene)
      batches.push({ airframe, poses: [], fleet })
      group.add(fleet.group)
    }))
    const failure = settled.find(result => result.status === 'rejected')
    if (failure) throw failure.reason
  } catch (cause) {
    for (const { fleet } of batches) fleet.dispose()
    throw cause
  }
  const byAirframe = new Map(batches.map(batch => [batch.airframe, batch.poses]))
  return {
    group,
    get count() { return batches.reduce((count, { fleet }) => count + fleet.count, 0) },
    get detailed() { return batches.reduce((count, { fleet }) => count + fleet.detailed, 0) },
    get draws() { return batches.reduce((count, { fleet }) => count + fleet.draws, 0) },
    get scouts() { return batches.find(batch => batch.airframe === 'scout')?.fleet.count ?? 0 },
    get kingfishers() { return batches.find(batch => batch.airframe === 'kingfisher')?.fleet.count ?? 0 },
    get skylarks() { return batches.find(batch => batch.airframe === 'skylark')?.fleet.count ?? 0 },
    get sweepingOptics() { return batches.reduce((count, { fleet }) => count + fleet.sweepingOptics, 0) },
    get relays() { return batches.find(batch => batch.airframe === 'relay')?.fleet.count ?? 0 },
    get liveries() {
      const counts: LiveryCounts = {}
      for (const { fleet } of batches) for (const id of surveyLiveryIds) {
        if (fleet.liveries[id]) counts[id] = (counts[id] ?? 0) + fleet.liveries[id]!
      }
      return counts
    },
    update(poses: readonly SurveyDronePose[], camera: Vector3, seconds: number) {
      for (const batch of batches) batch.poses.length = 0
      for (const pose of poses) byAirframe.get(pose.airframe ?? 'survey')?.push(pose)
      const detailed = selectSurveyDetail(poses, camera)
      for (const batch of batches) batch.fleet.update(batch.poses, camera, seconds, detailed)
    },
    dispose() { for (const { fleet } of batches) fleet.dispose() },
  }
}

/** Display samples from a simulation. The renderer owns neither the routes nor flight state. */
export function makeSurveyFleet(body: Group, overview: Group, impeller: Group, capacity: number, fanScale = 1, optics?: Group) {
  const group = new Group()
  const materials = new Set<Material>()
  const finishes = new Map<InstancedMesh, { authored: Color; slots: Color[]; changed: boolean }>()
  const data: unknown = body.userData.lumaRotorPivots
  if (!Array.isArray(data) || ![2, 4].includes(data.length) || !data.every(point =>
    Array.isArray(point) && point.length === 3 && point.every(Number.isFinite))) throw new Error('Invalid survey rotor markers')
  const pivots = data.map(value => new Vector3(...value as [number, number, number]))
  const opticsPivot: unknown = body.userData.lumaSurveyOpticsPivot
  if (optics && (!Array.isArray(opticsPivot) || opticsPivot.length !== 3 || !opticsPivot.every(Number.isFinite))) {
    throw new Error('Invalid survey optics pivot')
  }

  function batch(source: Group, size: number, paint = false) {
    const meshes: InstancedMesh[] = []
    source.updateMatrixWorld(true)
    source.traverse(node => {
      if (!(node instanceof Mesh)) return
      const geometry = node.geometry.clone().applyMatrix4(node.matrixWorld)
      for (const material of [node.material].flat()) materials.add(material)
      const glaze = paint && node.material instanceof MeshStandardMaterial &&
        surveyLiveryMaterials.has(node.material.name.replace(/\.\d{3}$/, '')) ? node.material : undefined
      const material = glaze?.clone() ?? node.material
      const mesh = new InstancedMesh(geometry, material, size)
      if (glaze && material instanceof MeshStandardMaterial) {
        material.color.set('#ffffff')
        materials.add(material)
        const authored = glaze.color.clone()
        mesh.setColorAt(0, authored)
        mesh.instanceColor!.setUsage(DynamicDrawUsage)
        finishes.set(mesh, { authored, slots: [], changed: false })
      }
      mesh.instanceMatrix.setUsage(DynamicDrawUsage)
      mesh.count = 0
      mesh.frustumCulled = false
      group.add(mesh)
      meshes.push(mesh)
    })
    return meshes
  }

  const closeCapacity = Math.min(capacity, surveyDetailLimit)
  const close = batch(body, closeCapacity, true)
  const distant = batch(overview, capacity, true)
  const fans = batch(impeller, closeCapacity * pivots.length)
  const sensors = optics ? batch(optics, closeCapacity) : []
  const pose = new Object3D(), rotor = new Object3D(), sensor = new Object3D(), world = new Matrix4()
  if (optics && Array.isArray(opticsPivot)) sensor.position.fromArray(opticsPivot)
  pose.rotation.order = 'YXZ'
  rotor.scale.setScalar(fanScale)
  let detailed = 0, simplified = 0, sweepingOptics = 0
  let liveries: LiveryCounts = {}

  function placeAirframe(meshes: InstancedMesh[], index: number, livery?: SurveyLivery) {
    const tint = livery && liveryColors.get(livery)
    if (livery && finishes.size) liveries[livery] = (liveries[livery] ?? 0) + 1
    for (const mesh of meshes) {
      mesh.setMatrixAt(index, pose.matrix)
      const paint = finishes.get(mesh)
      if (!paint) continue
      const color = tint || paint.authored
      if (paint.slots[index] === color) continue
      mesh.setColorAt(index, color)
      paint.slots[index] = color
      paint.changed = true
    }
  }

  function settle(meshes: InstancedMesh[], count: number) {
    for (const mesh of meshes) {
      mesh.count = count
      mesh.instanceMatrix.needsUpdate = count > 0
      const paint = finishes.get(mesh)
      if (paint?.changed) {
        mesh.instanceColor!.needsUpdate = true
        paint.changed = false
      }
    }
  }

  return {
    group,
    get count() { return detailed + simplified },
    get detailed() { return detailed },
    get sweepingOptics() { return sweepingOptics },
    get liveries() { return liveries },
    get draws() { return (detailed ? close.length + fans.length + sensors.length : 0) + (simplified ? distant.length : 0) },
    update(poses: readonly SurveyDronePose[], camera: Vector3, seconds: number, closePoses = selectSurveyDetail(poses, camera, capacity)) {
      detailed = 0
      simplified = 0
      sweepingOptics = 0
      liveries = {}
      for (let index = 0; index < poses.length && index < capacity; index++) {
        const drone = poses[index]
        pose.position.set(drone.x, drone.y, drone.z)
        pose.rotation.set(0, drone.yaw, drone.bank ?? 0)
        pose.updateMatrix()
        if (!closePoses.has(drone) || detailed >= closeCapacity) {
          placeAirframe(distant, simplified, drone.livery)
          simplified++
          continue
        }
        placeAirframe(close, detailed, drone.livery)
        if (sensors.length) {
          sensor.rotation.z = drone.sensorAngle ?? 0
          if (Math.abs(sensor.rotation.z) > .01) sweepingOptics++
          sensor.updateMatrix()
          world.multiplyMatrices(pose.matrix, sensor.matrix)
          for (const mesh of sensors) mesh.setMatrixAt(detailed, world)
        }
        for (const [index, pivot] of pivots.entries()) {
          rotor.position.copy(pivot)
          rotor.rotation.y = (index === 0 || index === 3 ? 1 : -1) * (drone.rotorAngle ?? seconds * 31)
          rotor.updateMatrix()
          world.multiplyMatrices(pose.matrix, rotor.matrix)
          for (const mesh of fans) mesh.setMatrixAt(detailed * pivots.length + index, world)
        }
        detailed++
      }
      settle(close, detailed)
      settle(distant, simplified)
      settle(fans, detailed * pivots.length)
      settle(sensors, detailed)
    },
    dispose() {
      for (const mesh of [...close, ...distant, ...fans, ...sensors]) {
        mesh.geometry.dispose()
        mesh.dispose()
      }
      const textures = new Set<Texture>()
      for (const material of materials) {
        for (const value of Object.values(material)) if (value instanceof Texture) textures.add(value)
        material.dispose()
      }
      for (const texture of textures) texture.dispose()
    },
  }
}
