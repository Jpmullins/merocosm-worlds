import { Euler, Matrix4, Vector3 } from 'three'
import type { InstancedMesh } from 'three'
import { tideSampler } from './luma-site-layout.js'

export function makeTideSamplers(objects: readonly InstancedMesh[], wetSlots: readonly number[]) {
  if (!wetSlots.length) return
  const meshes = objects.filter(mesh => mesh.userData.assetId === tideSampler)
  if (!meshes.length) return
  const slots = wetSlots.map(slot => {
    const base = new Matrix4()
    meshes[0].getMatrixAt(slot, base)
    const location = new Vector3().setFromMatrixPosition(base)
    return { slot, base, location, phase: location.x * .36 + location.z * .22 }
  })
  for (const mesh of meshes) mesh.frustumCulled = false
  const rotation = new Matrix4(), pose = new Matrix4(), tilt = new Euler()
  let last = NaN
  let bob = 0
  return {
    get status() { return { floating: slots.length, bob } },
    update(clock: number) {
      if (clock === last) return false
      last = clock
      for (const [index, { slot, base, location, phase }] of slots.entries()) {
        const motion = clock * 1.67 + phase
        const lift = Math.sin(motion) * .047 + Math.sin(motion * 1.44 + .3) * .012
        tilt.set(Math.sin(motion * .85 + .6) * .043, 0, Math.cos(motion * .91) * .050)
        pose.multiplyMatrices(base, rotation.makeRotationFromEuler(tilt))
        pose.setPosition(location.x, location.y + lift, location.z)
        for (const mesh of meshes) mesh.setMatrixAt(slot, pose)
        if (index === 0) bob = lift
      }
      for (const mesh of meshes) mesh.instanceMatrix.needsUpdate = true
      return true
    },
  }
}
