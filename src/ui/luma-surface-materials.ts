import { worldAssetUrl } from './world-asset-url.js'
import { Mesh, MeshStandardMaterial, RepeatWrapping, SRGBColorSpace, TextureLoader } from 'three'
import type { Group, Texture } from 'three'
import catalog from '../shared/luma-surface-materials.json' with { type: 'json' }

type SurfaceId = keyof typeof catalog
const surfaceIds = Object.keys(catalog) as SurfaceId[]
const byMaterial = new Map(surfaceIds.flatMap(id => catalog[id].materials.map(name => [name, id] as const)))
const kinds = ['color', 'normal', 'roughness'] as const
type Finish = Record<typeof kinds[number], Texture>
const library = new Map<SurfaceId, Promise<Finish>>()
const retained = new WeakSet<Texture>()

export function isSharedSurfaceTexture(texture: Texture) {
  return retained.has(texture)
}

export function loadLumaSurface(id: SurfaceId) {
  const cached = library.get(id)
  if (cached) return cached
  const loader = new TextureLoader()
  const base = worldAssetUrl('luma-materials/')
  const loading = Promise.allSettled(kinds.map(async kind => {
    const texture = await loader.loadAsync(new URL(id + '-' + kind + '.png', base).href)
    texture.wrapS = texture.wrapT = RepeatWrapping
    texture.flipY = false
    texture.anisotropy = 4
    if (kind === 'color') texture.colorSpace = SRGBColorSpace
    return [kind, texture] as const
  })).then(results => {
    const loaded = results.flatMap(result => result.status === 'fulfilled' ? [result.value] : [])
    const failure = results.find(result => result.status === 'rejected')
    if (failure) {
      for (const [, texture] of loaded) texture.dispose()
      library.delete(id)
      throw failure.reason
    }
    for (const [, texture] of loaded) retained.add(texture)
    return Object.fromEntries(loaded) as Finish
  })
  library.set(id, loading)
  return loading
}

export async function applyLumaSurfaceMaterials(scene: Group) {
  const materials = new Map<MeshStandardMaterial, SurfaceId>()
  scene.traverse(object => {
    if (!(object instanceof Mesh) || !object.geometry.hasAttribute('uv')) return
    for (const material of [object.material].flat()) {
      const id = byMaterial.get(material.name.replace(/\.\d{3}$/, ''))
      if (id && material instanceof MeshStandardMaterial) materials.set(material, id)
    }
  })
  await Promise.all([...materials].map(async ([material, id]) => {
    const finish = await loadLumaSurface(id)
    material.map = finish.color
    material.normalMap = finish.normal
    material.normalScale.setScalar(catalog[id].normalStrength)
    material.roughnessMap = finish.roughness
    material.roughness = 1
    material.userData.lumaSurface = id
  }))
}
