import { Matrix4 } from 'three'
import type { InstancedMesh, Vector3 } from 'three'
import type { LumaAssetId } from '../shared/luma-assets.js'

export type RenewableJoint = { axis: 'wind' | 'solar'; pivot: Vector3 }
type ArrayPlacement = { asset: LumaAssetId; x: number; z: number; rotation: number }
export type SunDirection = Readonly<Pick<Vector3, 'x' | 'y' | 'z'>>

export function solarCanopyTilt(sun: SunDirection, across: number, along: number) {
  return Math.max(-.63, Math.min(.63, Math.atan2(sun.x * across + sun.z * along, sun.y)))
}

export function makeRenewables(meshes: InstancedMesh[], placements: readonly ArrayPlacement[]) {
  function binding(axis: RenewableJoint['axis'], asset: LumaAssetId) {
    const batch = meshes.filter(mesh => (mesh.userData.renewableJoint as RenewableJoint | undefined)?.axis === axis)
    if (!batch.length) return
    const { pivot } = batch[0].userData.renewableJoint as RenewableJoint
    const offset = new Matrix4().makeTranslation(pivot.x, pivot.y, pivot.z)
    const inverse = new Matrix4().makeTranslation(-pivot.x, -pivot.y, -pivot.z)
    const slots = placements.filter(part => part.asset === asset).map((part, index) => {
      const base = new Matrix4()
      batch[0].getMatrixAt(index, base)
      return { base, angle: 0, phase: (part.x * .39 + part.z * .24) % (2 * Math.PI),
        across: Math.sin(part.rotation), along: Math.cos(part.rotation) }
    })
    const transform = new Matrix4(), instance = new Matrix4()
    return {
      slots,
      update(angleFor: (slot: typeof slots[number]) => number) {
        let changed = false
        for (const [index, slot] of slots.entries()) {
          const angle = angleFor(slot)
          if (Math.abs(angle - slot.angle) < .0001) continue
          slot.angle = angle
          if (axis === 'wind') transform.makeRotationY(angle)
          else transform.makeRotationX(angle)
          transform.premultiply(offset).multiply(inverse)
          instance.multiplyMatrices(slot.base, transform)
          for (const mesh of batch) mesh.setMatrixAt(index, instance)
          changed = true
        }
        if (changed) for (const mesh of batch) mesh.instanceMatrix.needsUpdate = true
        return changed
      },
    }
  }

  const wind = binding('wind', 'luma/wind-rotor')
  const solar = binding('solar', 'luma/solar-canopy')
  if (!wind && !solar) return
  const windCount = wind?.slots.length ?? 0
  const solarCount = solar?.slots.length ?? 0
  let rotorAngle = 0
  return {
    get status() { return { windCount, solarCount, rotorAngle, solarTilt: solar?.slots[0]?.angle ?? 0 } },
    update(seconds: number, windSpeed: number, sun: SunDirection, animate: boolean) {
      if (!animate) return false
      let moving = false
      if (wind && windSpeed > 0 && seconds > 0) {
        rotorAngle = (rotorAngle + Math.min(.1, seconds) * Math.min(3.4, windSpeed * .33)) % (2 * Math.PI)
        moving = wind.update(slot => rotorAngle + slot.phase)
      }
      const tracking = solar?.update(slot => solarCanopyTilt(sun, slot.across, slot.along))
      return moving || !!tracking
    },
  }
}
