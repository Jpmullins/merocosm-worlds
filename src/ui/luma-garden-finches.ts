import { Vector3 } from 'three'
import type { SiteLayout } from '../shared/society.js'
import { makeNearbyWildlife } from './luma-nearby-wildlife.js'
import { sitePropElevation } from './luma-site-layout.js'
import type { PlaceRig } from './organization-place-models.js'

export const gardenFinch = 'luma/garden-finch'
export const finchBirdbath = 'luma/finch-birdbath'
export const gardenFinchClip = 'Bathe and take flight'
export const gardenFinchLimit = 10

export function makeGardenFinches(rig: Pick<PlaceRig, 'model' | 'clip'>, layouts: readonly SiteLayout[]) {
  const socket = rig.model.getObjectByName('FinchBathOrigin')?.getWorldPosition(new Vector3())
  if (!socket) return
  const up = new Vector3(0, 1, 0)
  const baths = layouts.flatMap(({ floor, items }) => items.filter(item => item.asset === finchBirdbath).map(item => {
    const rotation = item.rotation * Math.PI / 2
    const position = new Vector3(item.x, floor * 7 + sitePropElevation(item.asset), item.z)
    // The exported wildlife model is normalized for the gallery. Rejoin its authored
    // bath origin before placing the whole cycle on the outdoor prop.
    position.sub(socket.clone().applyAxisAngle(up, rotation))
    return { position, rotation }
  }))
  return makeNearbyWildlife(rig, baths, {
    anchor: 'FinchFlightTrack', groupName: 'Garden finches', radius: 31, limit: gardenFinchLimit, phaseStep: 4.13,
  })
}
