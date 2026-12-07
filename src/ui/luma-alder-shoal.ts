import { Box3, Color, DynamicDrawUsage, Group, InstancedMesh, Matrix4, Mesh, Vector3 } from 'three'
import type { SiteLayout } from '../shared/society.js'
import creek from '../shared/luma-alder-run.json' with { type: 'json' }
import type { PlaceRig } from './organization-place-models.js'
import type { HeronStrike } from './luma-alder-herons.js'

export const alderMinnow = 'luma/alder-minnow'
export const alderShoalPool = 'luma/alder-shoal-pool'
export const alderShoalPreview = 'alder-minnow-shoal'
export const minnowClip = 'Minnow tail strokes'
export const fishPerShoal = 9
const maxShoals = 4
const viewDistance = 31
const rippleReach = 2.65
const tau = Math.PI * 2
const waterline = creek.waterLevel

function dart(age: number) {
  if (age <= 0 || age >= 1.15) return 0
  const departure = Math.sin(Math.PI * age / 1.15)
  return departure * Math.exp(-age * 1.8) * 1.86
}

/** The school shares a course. Longitudinal gaps and three side lanes keep bodies distinct. */
export function shoalPosition(index: number, seconds: number, alarmAge: number, result: Vector3) {
  const lane = (index % 3) - 1
  const row = Math.floor(index / 3)
  const alarm = dart(alarmAge - row * .042)
  const phase = seconds * (tau / 10) - row * .51 - lane * .17 +
    alarm * (.61 + row * .20 + lane * .29)
  const width = .268 + lane * .049 + alarm * (.07 + lane * .018)
  return result.set(.59 + lane * .054 + Math.sin(phase) * width,
    waterline - .127 - .034 * lane - .029 * alarm + .012 * Math.sin(2 * phase + index * .61),
    .79 + Math.cos(phase) * (1.10 + lane * .078 + alarm * .105) + .027 * Math.sin(index * 2.40 + phase))
}

export function makeAlderShoals(rig: Pick<PlaceRig, 'model'>, layouts: readonly SiteLayout[]) {
  const pools = layouts.flatMap(({ floor, items }) => items.filter(item => item.asset === alderShoalPool).map(item => ({
    floor, position: new Vector3(item.x, floor * 7, item.z),
    turn: new Matrix4().makeRotationY(item.rotation * Math.PI / 2).setPosition(item.x, floor * 7, item.z),
  })))
  if (!pools.length) return
  const root = rig.model.getObjectByName('MinnowOrigin')
  if (!root) return
  rig.model.updateMatrixWorld(true)
  const pivot = root.getWorldPosition(new Vector3())
  const align = new Matrix4().makeTranslation(-pivot.x, -pivot.y, -pivot.z)
  const capacity = fishPerShoal * Math.min(pools.length, maxShoals)
  const group = new Group()
  group.name = 'Alder minnows under clear water'
  const objects: { mesh: InstancedMesh; bind: Matrix4; weights: Mesh; left: number; right: number }[] = []
  const bodyTints = ['#faf6ed', '#c1d9d8', '#e1d3b0', '#edede3'].map(color => new Color(color))
  rig.model.traverse(part => {
    if (!(part instanceof Mesh)) return
    const mesh = new InstancedMesh(part.geometry, part.material, capacity)
    mesh.frustumCulled = false
    mesh.instanceMatrix.setUsage(DynamicDrawUsage)
    const weights = new Mesh(part.geometry)
    const left = part.morphTargetDictionary?.TailLeft ?? -1
    const right = part.morphTargetDictionary?.TailRight ?? -1
    if (left >= 0 && right >= 0) mesh.setMorphAt(capacity - 1, weights)
    for (let slot = 0; slot < capacity; slot++) mesh.setColorAt(slot, bodyTints[slot % bodyTints.length])
    mesh.count = 0
    group.add(mesh)
    objects.push({ mesh, weights, left, right, bind: new Matrix4().multiplyMatrices(align, part.matrixWorld) })
  })
  if (!objects.length) return
  const at = new Vector3(), ahead = new Vector3(), lead = new Vector3(), lastCamera = new Vector3()
  const scale = new Vector3(), local = new Matrix4(), fish = new Matrix4(), matrix = new Matrix4()
  let visible: { pool: (typeof pools)[number]; ordinal: number }[] = []
  let lastSeconds = -1, hadCamera: boolean | undefined
  let alarmed = 0
  const previewBounds = new Box3().setFromCenterAndSize(pools[0].position.clone().add(new Vector3(-.09, -.02, -.22)),
    new Vector3(4.15, 2.10, 4.54))
  const influence = 1 / (rippleReach * rippleReach)

  return {
    group, previewBounds,
    get status() {
      return { pools: pools.length, fish: visible.length * fishPerShoal, draws: objects.length, alarmed, lead: visible.length ? lead.toArray() : undefined }
    },
    tick(seconds: number, camera?: Vector3, strikes: readonly HeronStrike[] = []) {
      const reselect = hadCamera !== !!camera || camera && camera.distanceToSquared(lastCamera) > 2.25
      if (reselect) {
        hadCamera = !!camera
        if (camera) lastCamera.copy(camera)
        visible = pools.map((pool, ordinal) => ({ pool, ordinal, distance: camera?.distanceToSquared(pool.position) ?? 0 }))
          .filter(({ distance }) => distance <= viewDistance ** 2)
          .sort((a, b) => a.distance - b.distance || a.ordinal - b.ordinal).slice(0, maxShoals)
      }
      if (!reselect && seconds === lastSeconds) return
      lastSeconds = seconds
      let slot = 0
      alarmed = 0
      for (const { pool, ordinal } of visible) {
        let age = -1, closest = 1
        for (const splash of strikes) {
          if (splash.floor !== pool.floor) continue
          const distance = ((splash.position.x - pool.position.x) ** 2 + (splash.position.z - pool.position.z) ** 2) * influence
          if (distance < closest) {
            closest = distance
            age = splash.elapsed - .055 * Math.sqrt(distance)
          }
        }
        if (age > .015 && age < 1.14) alarmed += fishPerShoal
        for (let index = 0; index < fishPerShoal; index++, slot++) {
          const time = seconds + ordinal * .87
          const alarm = dart(age)
          shoalPosition(index, time, age, at)
          shoalPosition(index, time + .038, age + .038, ahead)
          const yaw = Math.atan2(ahead.x - at.x, ahead.z - at.z)
          const size = .81 + .052 * ((index * 5 + ordinal) % 7)
          local.makeRotationY(yaw).scale(scale.setScalar(size)).setPosition(at)
          fish.multiplyMatrices(pool.turn, local)
          if (slot === 0) lead.setFromMatrixPosition(fish)
          const stroke = Math.sin(time * 11.6 + index * .93 + alarm * 3.4) * (.70 + alarm * .27)
          for (const { mesh, weights, bind, left, right } of objects) {
            mesh.setMatrixAt(slot, matrix.multiplyMatrices(fish, bind))
            if (left < 0 || right < 0) continue
            weights.morphTargetInfluences![left] = Math.max(0, stroke)
            weights.morphTargetInfluences![right] = Math.max(0, -stroke)
            mesh.setMorphAt(slot, weights)
          }
        }
      }
      for (const { mesh } of objects) {
        mesh.count = slot
        if (slot) mesh.instanceMatrix.needsUpdate = true
        if (slot && mesh.morphTexture) mesh.morphTexture.needsUpdate = true
      }
    },
    dispose() { for (const { mesh } of objects) mesh.dispose() },
  }
}
