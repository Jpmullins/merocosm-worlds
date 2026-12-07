import { Vector3 } from 'three'
import saltglass from '../shared/luma-saltglass.json' with { type: 'json' }
import type { SiteLayout } from '../shared/society.js'
import { makeNearbyWildlife } from './luma-nearby-wildlife.js'
import type { PlaceRig } from './organization-place-models.js'

export const harborSeal = 'luma/saltglass-harbor-seal'
export const sealLedge = 'luma/saltglass-seal-ledge'
const up = new Vector3(0, 1, 0)

export function harborSealPerches(layouts: readonly SiteLayout[]) {
  return layouts.flatMap(({ floor, items }) => items.filter(item => item.asset === sealLedge).flatMap(item => {
    const turn = item.rotation * Math.PI / 2
    const base = new Vector3(item.x, floor * 7 + saltglass.bed, item.z)
    return saltglass.sealLedge.seats.map(({ x, y, z, yaw, scale }) => ({
      position: new Vector3(x, y, z).applyAxisAngle(up, turn).add(base),
      rotation: turn + yaw, scale,
    }))
  }))
}

export function makeHarborSeals(rig: Pick<PlaceRig, 'model' | 'clip'>, layouts: readonly SiteLayout[]) {
  return makeNearbyWildlife(rig, harborSealPerches(layouts), {
    anchor: 'SealHead', groupName: 'Saltglass harbor seals', radius: 56, limit: 8, phaseStep: 5.13,
  })
}
