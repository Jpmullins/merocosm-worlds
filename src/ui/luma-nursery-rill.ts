import { Matrix4 } from 'three'
import type { InstancedMesh } from 'three'
import { isNurseryRill, planNurseryRills, rillLiftSeconds, rillSluice } from '../shared/luma-nursery-rill.js'
import type { SiteLayout } from '../shared/society.js'
import { isNurseryWater } from './luma-environment-finishes.js'
import { bindOutdoorPose } from './luma-outdoor-ambient.js'
import type { PlaceRig } from './organization-place-models.js'

export function makeNurseryRills(layouts: readonly SiteLayout[], meshes: readonly InstancedMesh[], rig?: PlaceRig) {
  const { slots, ...status } = planNurseryRills(layouts)
  if (!status.pieces) return
  const hidden = new Matrix4().makeScale(0, 0, 0)
  let wetSurfaces = 0
  for (const mesh of meshes) {
    const asset: string = mesh.userData.assetId
    if (!isNurseryRill(asset) || ![mesh.material].flat().some(material => isNurseryWater(material.name))) continue
    const supplied = slots.get(asset) ?? []
    if (!supplied.some(Boolean)) {
      mesh.count = 0
      continue
    }
    wetSurfaces += supplied.filter(Boolean).length
    supplied.forEach((wet, slot) => { if (!wet) mesh.setMatrixAt(slot, hidden) })
    mesh.instanceMatrix.needsUpdate = true
    mesh.boundingSphere = null
  }
  const gates = slots.get(rillSluice)?.flatMap((wet, slot) => wet ? [slot] : []) ?? []
  const pose = rig && gates.length ? bindOutdoorPose(rig, meshes.filter(mesh => mesh.userData.assetId === rillSluice)) : undefined
  let time = 0
  return {
    get status() { return { ...status, wetSurfaces, suppliedGates: gates.length, gateSeconds: time } },
    update(seconds: number) {
      if (!pose || time === rillLiftSeconds || seconds <= 0) return false
      time = Math.min(rillLiftSeconds, time + seconds)
      pose.mixer.setTime(time)
      for (const gate of gates) pose.apply(gate)
      return true
    },
    dispose() { pose?.dispose() },
  }
}
