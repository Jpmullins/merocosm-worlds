import { AnimationMixer, DynamicDrawUsage, Matrix4, Mesh, PropertyBinding, Vector3 } from 'three'
import type { InstancedMesh, Object3D } from 'three'
import type { PlaceLibrary, PlaceRig } from './organization-place-models.js'
import { publishedAssetMotion } from '../shared/luma-assets.js'

function animatedBy(node: Object3D, targets: ReadonlySet<object>): boolean {
  for (let parent: Object3D | null = node; parent; parent = parent.parent) {
    if (targets.has(parent)) return true
  }
  return false
}

type AmbientCondition = 'always' | 'rain' | 'dry' | 'dusk'
export type BeaconEmitter = { center: Vector3; sample(origin: Vector3, target: Vector3): void }

export function bindOutdoorPose(rig: PlaceRig, meshes: readonly InstancedMesh[]) {
  const model = rig.model.clone()
  model.updateMatrixWorld(true)
  const normal = new Matrix4().makeScale(1 / rig.footprint, 1 / rig.footprint, 1 / rig.footprint)
    .multiply(new Matrix4().makeTranslation(-rig.origin.x, -rig.origin.y, -rig.origin.z))
  const targets = new Set(rig.clip.tracks.flatMap(track => {
    const { nodeName } = PropertyBinding.parseTrackName(track.name)
    const target = PropertyBinding.findNode(model, nodeName ?? '')
    return target ? [target] : []
  }))
  const nodes: Mesh[] = []
  model.traverse(node => { if (node instanceof Mesh) nodes.push(node) })
  // Site batches follow the same mesh traversal used to bake the rest geometry.
  const bindings = nodes.flatMap((node, index) => {
    if (!animatedBy(node, targets)) return []
    const mesh = meshes[index]
    if (!mesh) return []
    mesh.frustumCulled = false
    mesh.instanceMatrix.setUsage(DynamicDrawUsage)
    const slots = Array.from({ length: mesh.count }, (_, slot) => {
      const matrix = new Matrix4()
      mesh.getMatrixAt(slot, matrix)
      return matrix
    })
    return [{ node, mesh, slots, inverse: new Matrix4().multiplyMatrices(normal, node.matrixWorld).invert() }]
  })
  if (!bindings.length) return
  const mixer = new AnimationMixer(model)
  mixer.clipAction(rig.clip).play()
  const relative = new Matrix4(), instance = new Matrix4()
  return {
    model, nodes, mixer, normal, slots: bindings[0].slots,
    apply(slot?: number | readonly number[]) {
      model.updateMatrixWorld(true)
      for (const { node, mesh, slots, inverse } of bindings) {
        // Geometry already contains the normalized rest transform. Apply only its change.
        relative.multiplyMatrices(normal, node.matrixWorld).multiply(inverse)
        if (slot === undefined) slots.forEach((base, index) => mesh.setMatrixAt(index, instance.multiplyMatrices(base, relative)))
        else if (typeof slot === 'number') mesh.setMatrixAt(slot, instance.multiplyMatrices(slots[slot], relative))
        else for (const index of slot) mesh.setMatrixAt(index, instance.multiplyMatrices(slots[index], relative))
        mesh.instanceMatrix.needsUpdate = true
        mesh.boundingSphere = null
      }
    },
    dispose() { mixer.stopAllAction(); mixer.uncacheRoot(model) },
  }
}

function bindOutdoorClip(rig: PlaceRig, meshes: readonly InstancedMesh[], condition: AmbientCondition) {
  const animation = bindOutdoorPose(rig, meshes)
  if (!animation) return
  const { model, mixer, normal, slots } = animation
  const aperture = model.getObjectByName('BeaconBeamOrigin'), aim = model.getObjectByName('BeaconBeamEnd')
  const emitters: BeaconEmitter[] = aperture && aim ? slots.map(base => {
    const placement = new Matrix4().multiplyMatrices(base, normal)
    return {
      center: new Vector3().setFromMatrixPosition(base),
      sample(origin, target) {
        aperture.getWorldPosition(origin).applyMatrix4(placement)
        aim.getWorldPosition(target).applyMatrix4(placement)
      },
    }
  }) : []
  let active = false
  return {
    slots: meshes[0].count, condition, emitters,
    get parked() { return !active },
    update(seconds: number, enabled: boolean) {
      if (!enabled) {
        if (!active) return false
        if (condition === 'dusk' && seconds <= 0) return false
        const time = condition === 'dusk' ? mixer.time % rig.clip.duration + seconds * 3 : rig.clip.duration
        // Dusk instruments finish their authored closing movement before returning to rest.
        active = time < rig.clip.duration
        mixer.setTime(active ? time : 0)
      } else {
        if (seconds <= 0) return false
        mixer.update(seconds)
        active = true
      }
      animation.apply()
      return true
    },
    dispose: animation.dispose,
  }
}

/** Outdoor props share one Blender clip mixer per asset and keep their instanced meshes. */
export function makeOutdoorAmbient(library: PlaceLibrary, objects: readonly InstancedMesh[]) {
  const batches = new Map<string, InstancedMesh[]>()
  for (const mesh of objects) {
    const asset: string = mesh.userData.assetId
    const matches = batches.get(asset) ?? []
    matches.push(mesh)
    batches.set(asset, matches)
  }
  const animations = [...library].flatMap(([id, templates]) => {
    const rig = templates[0]?.ambient, meshes = batches.get(id)
    const metadata = publishedAssetMotion(id)
    const weather = metadata?.ambientWeather
    const condition = weather === 'rain' || weather === 'dry' ? weather : metadata?.ambientLighting === 'dusk' ? 'dusk' : 'always'
    const animation = rig && meshes && bindOutdoorClip(rig, meshes, condition)
    return animation ? [animation] : []
  })
  if (!animations.length) return
  const count = animations.reduce((sum, animation) => sum + animation.slots, 0)
  const weatherCount = animations.reduce((sum, { condition, slots }) => sum + (condition === 'rain' ? slots : 0), 0)
  const dry = animations.filter(animation => animation.condition === 'dry')
  const dryCount = dry.reduce((sum, animation) => sum + animation.slots, 0)
  const dusk = animations.filter(animation => animation.condition === 'dusk')
  const duskCount = dusk.reduce((sum, animation) => sum + animation.slots, 0)
  let seconds = 0
  let rainSeconds = 0
  let drySeconds = 0
  let duskSeconds = 0
  return {
    emitters: animations.flatMap(animation => animation.emitters),
    get status() {
      const duskParked = dusk.reduce((sum, animation) => sum + (animation.parked ? animation.slots : 0), 0)
      const dryParked = dry.reduce((sum, animation) => sum + (animation.parked ? animation.slots : 0), 0)
      return { count, mixers: animations.length, seconds, ...(weatherCount ? { weatherCount, rainSeconds } : {}),
        ...(dryCount ? { dryCount, drySeconds, dryParked } : {}),
        ...(duskCount ? { duskCount, duskSeconds, duskParked } : {}) }
    },
    update(delta: number, animate: boolean, raining = false, observing = false) {
      const step = animate ? delta : 0
      let changed = false
      const enabled = { always: true, rain: raining, dry: !raining, dusk: observing }
      if (step > 0 && animations.some(({ condition }) => enabled[condition])) seconds += step
      if (step > 0 && raining && weatherCount) rainSeconds += step
      if (step > 0 && !raining && dryCount) drySeconds += step
      if (step > 0 && observing && duskCount) duskSeconds += step
      for (const animation of animations) changed = animation.update(step, enabled[animation.condition]) || changed
      return changed
    },
    dispose() { for (const animation of animations) animation.dispose() },
  }
}
