import { Vector3 } from 'three'
import type { SiteLayout } from '../shared/society.js'
import { sitePropElevation } from './luma-site-layout.js'
import { makeNearbyWildlife } from './luma-nearby-wildlife.js'
import type { PlaceRig } from './organization-place-models.js'

export const meadowHare = 'luma/windward-hare'
export const hareRefuge = 'luma/windward-hare-refuge'
export const meadowHareLimit = 8

export function makeMeadowHares(rig: Pick<PlaceRig, 'model' | 'clip'>, layouts: readonly SiteLayout[]) {
  const refuges = layouts.flatMap(({ floor, items }) => items.filter(item => item.asset === hareRefuge).map(item => ({
    rotation: item.rotation * Math.PI / 2,
    position: new Vector3(item.x, floor * 7 + sitePropElevation(item.asset), item.z),
  })))
  return makeNearbyWildlife(rig, refuges, {
    anchor: 'WindwardHareTrack', groupName: 'Windward meadow hares', radius: 44, limit: meadowHareLimit, phaseStep: 3.71,
  })
}
