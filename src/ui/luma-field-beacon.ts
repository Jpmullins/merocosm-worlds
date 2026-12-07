import { worldAssetUrl } from './world-asset-url.js'
import { Group, Mesh, Texture } from 'three'
import type { Material } from 'three'
import { lumaAssetFiles } from '../shared/luma-assets.js'
import { bundledModelLoader } from './bundled-model-loader.js'
import type { FieldBeaconPlacement } from './luma-grounds.js'

export async function loadFieldBeacons(placements: readonly FieldBeaconPlacement[]) {
  const base = worldAssetUrl('luma-assets/')
  const gltf = await bundledModelLoader().loadAsync(new URL(lumaAssetFiles['luma/field-beacon'], base).href)
  return makeFieldBeacons(gltf.scene, placements)
}

export function makeFieldBeacons(template: Group, placements: readonly FieldBeaconPlacement[]) {
  if (!template.getObjectByName('FieldBeaconRotor')) throw new Error('The field beacon is missing its animated head.')
  const group = new Group()
  const beacons = placements.map(placement => {
    const beacon = template.clone(true)
    beacon.position.set(placement.x, placement.floor * 7 + .03 + placement.elevation, placement.z)
    beacon.rotation.y = placement.rotation
    group.add(beacon)
    return { owner: placement.owner, rotor: beacon.getObjectByName('FieldBeaconRotor')! }
  })
  let activeCount = 0
  return {
    group,
    get count() { return beacons.length },
    get activeCount() { return activeCount },
    get angles() { return beacons.map(({ rotor }) => rotor.rotation.y) },
    update(seconds: number, active: readonly string[], animate: boolean) {
      activeCount = 0
      for (const { owner, rotor } of beacons) {
        if (!active.includes(owner)) continue
        activeCount++
        if (animate) rotor.rotation.y = (rotor.rotation.y + seconds * Math.PI) % (2 * Math.PI)
      }
    },
    dispose() {
      const geometries = new Set<Mesh['geometry']>(), materials = new Set<Material>(), textures = new Set<Texture>()
      template.traverse(object => {
        if (!(object instanceof Mesh)) return
        geometries.add(object.geometry)
        for (const material of [object.material].flat()) materials.add(material)
      })
      for (const geometry of geometries) geometry.dispose()
      for (const material of materials) {
        for (const value of Object.values(material)) if (value instanceof Texture) textures.add(value)
        material.dispose()
      }
      for (const texture of textures) texture.dispose()
    },
  }
}
