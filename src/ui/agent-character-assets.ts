import { worldAssetUrl } from './world-asset-url.js'
import { AnimationMixer, Box3, Group, LoopOnce, Mesh, MeshStandardMaterial, Quaternion, SkinnedMesh, Vector3 } from 'three'
import type { AnimationClip, Bone } from 'three'
import { bundledModelLoader } from './bundled-model-loader.js'
import { clone } from 'three/addons/utils/SkeletonUtils.js'
import { characterAssetIds, characterVariation, clipsForCharacter, resolveCharacter } from '../shared/character-assets.js'
import type { CharacterAssetId, CharacterAppearance, CrewMotion } from '../shared/character-assets.js'
type CharacterAsset = { scene: Group; idle: AnimationClip; motions?: ReadonlyMap<string, AnimationClip> }
export type CharacterLibrary = Map<CharacterAssetId, CharacterAsset>
const loading = new Map<CharacterAssetId, Promise<CharacterAsset>>()
function loadCharacter(id: CharacterAssetId) {
  const cached = loading.get(id)
  if (cached) return cached
  const base = worldAssetUrl('character-assets/')
  const result = bundledModelLoader().loadAsync(new URL(id + '.glb', base).href).then(asset => {
    const motions = new Map(asset.animations.map(clip => [clip.name, clip]))
    const idle = motions.get('Idle')
    if (!idle || clipsForCharacter(id).some(name => !motions.has(name))) throw new Error('Character actions are incomplete: ' + id)
    asset.scene.traverse(object => { if (object instanceof Mesh) object.geometry.userData.sharedCharacterAsset = true })
    return { scene: asset.scene, idle, motions }
  }).catch(cause => { loading.delete(id); throw cause })
  loading.set(id, result)
  return result
}
export async function loadCharacterLibrary(ids: readonly CharacterAssetId[] = characterAssetIds) {
  const library: CharacterLibrary = new Map(), queue = [...new Set(ids)]
  await Promise.all(Array.from({ length: Math.min(4, queue.length) }, async () => {
    for (;;) {
      const id = queue.shift(); if (!id) return
      library.set(id, await loadCharacter(id))
    }
  }))
  return library
}
const readers = new WeakMap<CharacterAsset, number>()
export function retainCharacterLibrary(library: CharacterLibrary) {
  const assets = new Set(library.values())
  for (const asset of assets) readers.set(asset, (readers.get(asset) ?? 0) + 1)
  let released = false
  return () => {
    if (released) return
    released = true
    for (const asset of assets) {
      const count = (readers.get(asset) ?? 1) - 1
      if (count) { readers.set(asset, count); continue }
      readers.delete(asset)
      const materials = new Set<MeshStandardMaterial>()
      asset.scene.traverse(object => {
        if (!(object instanceof Mesh)) return
        object.geometry.dispose()
        for (const material of [object.material].flat()) materials.add(material as MeshStandardMaterial)
      })
      for (const material of materials) material.dispose()
    }
  }
}
/** Each visible crew member owns a skeleton. Geometry and materials are shared. */
export function createAssetCharacter(library: CharacterLibrary, id: string, appearance: CharacterAppearance = {}) {
  const assetId = resolveCharacter(appearance.character, id), asset = library.get(assetId)!
  const body = clone(asset.scene) as Group, figure = new Group(); figure.position.set(0, .55, .3); figure.rotation.y = -.12
  const mixer = new AnimationMixer(body)
  let action = mixer.clipAction(asset.idle).play()
  let motion: CrewMotion = 'Idle'
  mixer.setTime((characterVariation(id) % 1000) / 1000 * asset.idle.duration)
  function setMotion(next: CrewMotion, transition = .24) {
    const clip = next === 'Idle' ? asset.idle : asset.motions?.get(next)
    if (next === motion || !clip) return
    const previous = action
    action = mixer.clipAction(clip)
    action.reset().setEffectiveWeight(1).play()
    if (next === 'Acknowledge' || next === 'Guide') {
      action.setLoop(LoopOnce, 1)
      action.clampWhenFinished = true
    }
    if (transition) {
      action.fadeIn(transition)
      previous.fadeOut(transition)
    } else {
      previous.stop()
    }
    motion = next
  }
  mixer.addEventListener('finished', event => { if (event.action === action && (motion === 'Acknowledge' || motion === 'Guide')) setMotion('Idle') })
  body.updateMatrixWorld(true)
  const bounds = new Box3().setFromObject(body), size = bounds.getSize(new Vector3()), center = bounds.getCenter(new Vector3())
  const scale = 2.75 / size.y; body.scale.multiplyScalar(scale); body.position.set(-center.x * scale, -bounds.min.y * scale, -center.z * scale); figure.add(body)
  const skeletons = new Set<SkinnedMesh['skeleton']>()
  body.traverse(object => {
    if (object instanceof SkinnedMesh) skeletons.add(object.skeleton)
    // Animated bounds differ from the exported bind pose. Detailed people are already viewport-bounded.
    if (object instanceof Mesh) object.frustumCulled = false
  })
  const arm = body.getObjectByName('UpperArmR') as Bone, forearm = body.getObjectByName('LowerArmR') as Bone, hand = body.getObjectByName('FistR') as Bone
  const fingertip = body.getObjectByName('FingersR')
  if (!arm || !forearm || !hand) throw new Error('Character communication rig is missing: ' + assetId)
  let baseArm = arm.quaternion.clone(), baseForearm = forearm.quaternion.clone(), amount = 0, direction = 0, receiving = false
  const rotation = new Quaternion(), axis = new Vector3(1, 0, 0)
  function pose() {
    figure.rotation.y = -.12 * (1 - amount) + direction * amount
    arm.quaternion.copy(baseArm).multiply(rotation.setFromAxisAngle(axis, -(receiving ? 1.0 : 1.22) * amount))
    forearm.quaternion.copy(baseForearm).multiply(rotation.setFromAxisAngle(axis, -.5 * amount))
  }
  return { figure, assetId, get motion() { return motion }, setMotion, reach(next: number, facing: number, incoming: boolean) { amount = next; direction = facing; receiving = incoming; pose() },
    touchPoint(target: Vector3) { return fingertip?.localToWorld(target.set(0, .057, 0)) },
    tick(delta: number) { arm.quaternion.copy(baseArm); forearm.quaternion.copy(baseForearm); mixer.update(Math.min(.05, Math.max(0, delta))); baseArm = arm.quaternion.clone(); baseForearm = forearm.quaternion.clone(); pose() },
    handAt(facing: number, incoming: boolean) {
      const prior = { amount, direction, receiving }; amount = 1; direction = facing; receiving = incoming; pose()
      const point = hand.getWorldPosition(new Vector3()); ({ amount, direction, receiving } = prior); pose(); return point
    },
    dispose() { mixer.stopAllAction(); mixer.uncacheRoot(body); for (const skeleton of skeletons) skeleton.dispose() },
  }
}
