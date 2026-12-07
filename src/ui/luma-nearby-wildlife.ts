import { AnimationMixer, Group, SkinnedMesh, Vector3 } from 'three'
import type { Skeleton } from 'three'
import { clone } from 'three/addons/utils/SkeletonUtils.js'
import type { PlaceRig } from './organization-place-models.js'

type WildlifePerch = { position: Vector3; rotation: number; scale?: number }
type WildlifeOptions = { anchor: string; groupName: string; radius: number; limit: number; phaseStep: number }

/** Nearby animals share mesh and texture data while each skeleton follows its own phase. */
export function makeNearbyWildlife(rig: Pick<PlaceRig, 'model' | 'clip'>, perches: readonly WildlifePerch[], options: WildlifeOptions) {
  if (!perches.length || !rig.model.getObjectByName(options.anchor)) return

  const group = new Group()
  group.name = options.groupName
  const slots = Array.from({ length: Math.min(perches.length, options.limit) }, () => {
    const animal = clone(rig.model)
    const mount = new Group()
    const skeletons = new Set<Skeleton>()
    animal.traverse(node => {
      if (node instanceof SkinnedMesh) {
        node.frustumCulled = false
        skeletons.add(node.skeleton)
      }
    })
    const track = animal.getObjectByName(options.anchor)!
    const mixer = new AnimationMixer(animal)
    mixer.clipAction(rig.clip).play()
    mount.add(animal)
    mount.visible = false
    group.add(mount)
    return { animal, mount, skeletons, track, mixer }
  })
  const lastCamera = new Vector3()
  let hadCamera: boolean | undefined
  let previous = -1
  let nearby: { perch: WildlifePerch; ordinal: number }[] = []
  const position = new Vector3()

  function tick(seconds: number, camera?: Vector3) {
    const hasCamera = !!camera
    const reselect = hadCamera !== hasCamera || camera && camera.distanceToSquared(lastCamera) > 4
    if (reselect) {
      if (camera) lastCamera.copy(camera)
      hadCamera = hasCamera
      nearby = perches.map((perch, ordinal) => ({ perch, ordinal, distance: camera?.distanceToSquared(perch.position) ?? 0 }))
        .filter(({ distance }) => distance <= options.radius ** 2)
        .sort((a, b) => a.distance - b.distance || a.ordinal - b.ordinal)
        .slice(0, slots.length)
    }
    if (!reselect && seconds === previous) return
    previous = seconds
    for (const [index, slot] of slots.entries()) {
      const choice = nearby[index]
      slot.mount.visible = !!choice
      if (!choice) continue
      if (reselect) {
        slot.mount.position.copy(choice.perch.position)
        slot.mount.rotation.y = choice.perch.rotation
        slot.mount.scale.setScalar(choice.perch.scale ?? 1)
      }
      const phase = choice.ordinal * options.phaseStep
      slot.mixer.setTime((seconds + phase) % rig.clip.duration)
    }
  }

  return {
    group, tick,
    visitVisible(visitor: (slot: number, ordinal: number, phase: number) => void) {
      for (const [index, { ordinal }] of nearby.entries()) {
        visitor(index, ordinal, (previous + ordinal * options.phaseStep) % rig.clip.duration)
      }
    },
    get status() {
      const lead = nearby[0] && slots[0].track.getWorldPosition(position).toArray()
      return { sites: perches.length, visible: nearby.length, rigLimit: slots.length, seconds: previous, lead }
    },
    dispose() {
      for (const { animal, skeletons, mixer } of slots) {
        mixer.stopAllAction()
        mixer.uncacheRoot(animal)
        for (const skeleton of skeletons) skeleton.dispose()
      }
    },
  }
}
