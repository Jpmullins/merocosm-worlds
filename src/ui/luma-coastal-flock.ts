import { AnimationMixer, DynamicDrawUsage, Euler, Group, InstancedMesh, Matrix4, Mesh, Quaternion, Vector3 } from 'three'
import type { BufferGeometry, Material } from 'three'
import type { SiteLayout } from '../shared/society.js'
import saltglass from '../shared/luma-saltglass.json' with { type: 'json' }
import type { PlaceRig } from './organization-place-models.js'

export const coastalTern = 'luma/saltglass-tern'
export const usesCoastalFlock = (asset: string) => asset === 'luma/saltglass-inlet'
const capacity = 14
const poseRate = 48
const tau = Math.PI * 2
const leads = [
  [0, -.91, .25], [.25, .32, -.22], [.50, 1.19, .22], [.64, -1.35, -.36],
  [.92, .49, -.40], [1.18, -1.49, .43], [1.40, .95, -.09],
] as const
type Route = {
  x: number; z: number; floor: number; turn: number; phase: number; lane: number; height: number; seed: number
}
type BodyPart = { geometry: BufferGeometry; material: Material | Material[] }
const { width, depth } = saltglass.cuts['luma/saltglass-inlet']

export function coastalFlightRoutes(layouts: readonly SiteLayout[]) {
  const routes: Route[] = []
  for (const { floor, items } of layouts) for (const item of items) {
    if (!usesCoastalFlock(item.asset)) continue
    const turn = item.rotation * Math.PI / 2
    for (const [phase, lane, height] of leads) {
      routes.push({ x: item.x, z: item.z, floor, turn, phase, lane, height, seed: routes.length })
      if (routes.length === capacity) return routes
    }
  }
  return routes
}

/** Trace the protected waterline, climbing on the turn and easing into a low glide on the long side. */
export function sampleCoastalFlight(route: Route, seconds: number, position: Vector3, orientation: Euler) {
  const phase = 1.18 + seconds * .39 + route.phase
  const side = width * .30 + route.lane, length = depth * .352 + route.lane * .4
  const x = side * Math.sin(phase) + .30 * Math.sin(phase * 2)
  const z = length * Math.cos(phase) + .19 * Math.cos(phase * 3)
  const dx = side * Math.cos(phase) + .60 * Math.cos(phase * 2)
  const dz = -length * Math.sin(phase) - .57 * Math.sin(phase * 3)
  const dy = -.59 * Math.sin(phase - .21) + .31 * Math.cos(phase * 2 + route.seed)
  const turn = route.turn
  position.set(route.x + x * Math.cos(turn) + z * Math.sin(turn),
    route.floor * 7 + 3.38 + route.height + .59 * Math.cos(phase - .21) + .155 * Math.sin(phase * 2 + route.seed),
    route.z + z * Math.cos(turn) - x * Math.sin(turn))
  orientation.set(-Math.atan2(dy, Math.hypot(dx, dz)), Math.atan2(dx, dz) + turn,
    -.27 + .13 * Math.cos(phase * 2 + .17), 'YXZ')
}

/** Sample the exported Blender action once. Instances can use different animation phases without their own mixers. */
function bakeTern(rig: PlaceRig) {
  const model = rig.model.clone()
  const center = model.getObjectByName('TernBodyCenter')
  if (!center) return
  model.updateMatrixWorld(true)
  const normalize = new Matrix4().makeScale(1 / rig.footprint, 1 / rig.footprint, 1 / rig.footprint)
    .multiply(new Matrix4().makeTranslation(-rig.origin.x, -rig.origin.y, -rig.origin.z))
  const pivot = center.getWorldPosition(new Vector3()).applyMatrix4(normalize)
  const nodes: Mesh[] = []
  model.traverse(node => { if (node instanceof Mesh) nodes.push(node) })
  const rests = nodes.map(node => new Matrix4().multiplyMatrices(normalize, node.matrixWorld).invert())
  const sampler = new AnimationMixer(model)
  sampler.clipAction(rig.clip).play()
  const frameCount = Math.max(2, Math.round(rig.clip.duration * poseRate))
  const poses = Array.from({ length: frameCount }, (_, frame) => {
    sampler.setTime(frame / frameCount * rig.clip.duration)
    model.updateMatrixWorld(true)
    return nodes.map((node, i) => new Matrix4().multiplyMatrices(normalize, node.matrixWorld).multiply(rests[i]))
  })
  sampler.stopAllAction()
  sampler.uncacheRoot(model)
  return { pivot, poses, footprint: rig.footprint, duration: rig.clip.duration }
}

export function makeCoastalFlock(parts: BodyPart[], rig: PlaceRig, routes: readonly Route[]) {
  if (!routes.length) return
  const cycle = bakeTern(rig)
  if (!cycle || cycle.poses[0].length !== parts.length) return
  const { poses, footprint, duration } = cycle
  const group = new Group()
  group.name = 'Saltglass tern flock'
  const batches = parts.map(({ geometry, material }) => {
    const mesh = new InstancedMesh(geometry, material, routes.length)
    mesh.instanceMatrix.setUsage(DynamicDrawUsage)
    mesh.frustumCulled = false
    group.add(mesh)
    return mesh
  })
  const position = new Vector3(), angles = new Euler(), rotation = new Quaternion(), size = new Vector3()
  const base = new Matrix4(), placed = new Matrix4()
  const centered = new Matrix4().makeTranslation(-cycle.pivot.x, -cycle.pivot.y, -cycle.pivot.z)
  const lead = new Vector3()
  let time = -1, leadFrame = 0
  function tick(seconds: number) {
    if (seconds === time) return
    time = seconds
    for (const [slot, route] of routes.entries()) {
      sampleCoastalFlight(route, seconds, position, angles)
      rotation.setFromEuler(angles)
      size.setScalar(footprint * (.95 + .095 * Math.cos(route.seed * 3.1)))
      base.compose(position, rotation, size).multiply(centered)
      const beat = seconds * (.93 + Math.sin(route.seed * 1.64) * .09) + route.seed * .31
      const frame = Math.floor(beat / duration * poses.length) % poses.length
      const pose = poses[frame]
      batches.forEach((mesh, index) => mesh.setMatrixAt(slot, placed.multiplyMatrices(base, pose[index])))
      if (slot === 0) { lead.copy(position); leadFrame = frame }
    }
    for (const mesh of batches) {
      mesh.instanceMatrix.needsUpdate = true
      mesh.boundingSphere = null
    }
  }
  tick(0)
  return { group, get status() { return { count: routes.length, draws: batches.length, seconds: time, lead: lead.toArray(), leadFrame } },
    tick, dispose() { for (const mesh of batches) mesh.dispose() } }
}
