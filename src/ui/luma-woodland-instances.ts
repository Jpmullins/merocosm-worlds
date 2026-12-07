import { Color, DynamicDrawUsage, Group, InstancedMesh, Matrix4, Vector3 } from 'three'
import type { Material, PerspectiveCamera } from 'three'
import type { LumaAssetId } from '../shared/luma-assets.js'
import type { WoodlandOverview } from '../shared/luma-woodland.js'
import type { PlaceLibrary } from './organization-place-models.js'

export const woodlandDetailLimit = 28

export type WoodlandInstance = {
  asset: LumaAssetId
  overview: WoodlandOverview
  editableId?: string
  x: number; y: number; z: number
  width: number; depth: number; height: number; rotation: number
}
type Plant = WoodlandInstance & { detailMatrix: Matrix4; overviewMatrix: Matrix4 }
type Batch = { detail: InstancedMesh[]; overview: InstancedMesh[]; plants: Plant[] }

export function makeWoodlandInstances(input: readonly WoodlandInstance[], library: PlaceLibrary, finish: (material: Material | Material[]) => Material | Material[]) {
  const group = new Group()
  const byAsset = new Map<LumaAssetId, WoodlandInstance[]>()
  const highlight = new Color('#ffe4a5'), unselected = new Color('#ffffff')
  const treeAxis = new Matrix4(), sightline = new Vector3(), relative = new Vector3()
  let selected: string | undefined, paintedSelection: string | undefined
  let detailed = new Set<Plant>()

  for (const item of input) {
    const items = byAsset.get(item.asset) ?? []
    items.push(item)
    byAsset.set(item.asset, items)
  }
  function geometry(id: LumaAssetId, count: number, distant: boolean) {
    return library.get(id)!.map(({ geometry, material }) => {
      const mesh = new InstancedMesh(geometry, finish(material), count)
      mesh.userData.assetId = id
      mesh.userData.editableIds = []
      mesh.userData.distanceFoliage = distant
      mesh.instanceMatrix.setUsage(DynamicDrawUsage)
      mesh.count = 0
      group.add(mesh)
      return mesh
    })
  }
  function matrixFor(part: WoodlandInstance, asset: LumaAssetId) {
    const basis = library.get(asset)![0]
    return new Matrix4().makeScale(part.width / basis.width, part.height / basis.height, part.depth / basis.depth)
      .premultiply(treeAxis.makeRotationY(part.rotation)).setPosition(part.x, part.y, part.z)
  }
  const batches: Batch[] = [...byAsset].map(([asset, items]) => {
    const { overview } = items[0]
    return {
      plants: items.map(part => ({ ...part, detailMatrix: matrixFor(part, asset), overviewMatrix: matrixFor(part, overview) })),
      detail: geometry(asset, Math.min(woodlandDetailLimit, items.length), false),
      overview: geometry(overview, items.length, true),
    }
  })
  const objects = batches.flatMap(batch => [...batch.overview, ...batch.detail])

  function finishBatch(meshes: InstancedMesh[], count: number) {
    for (const mesh of meshes) {
      mesh.count = count
      mesh.visible = count > 0
      if (count) {
        mesh.instanceMatrix.needsUpdate = true
        if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true
        if (!mesh.userData.distanceFoliage || !mesh.boundingSphere) mesh.computeBoundingSphere()
      }
    }
  }
  function pack(next: Set<Plant>) {
    for (const batch of batches) {
      let close = 0, distant = 0
      for (const plant of batch.plants) {
        const useDetail = next.has(plant)
        const meshes = useDetail ? batch.detail : batch.overview
        const slot = useDetail ? close++ : distant++
        const matrix = useDetail ? plant.detailMatrix : plant.overviewMatrix
        const lit = selected !== undefined && plant.editableId === selected
        for (const mesh of meshes) {
          mesh.setMatrixAt(slot, matrix)
          mesh.userData.editableIds[slot] = plant.editableId
          if (lit || mesh.instanceColor) mesh.setColorAt(slot, lit ? highlight : unselected)
        }
      }
      finishBatch(batch.detail, close)
      finishBatch(batch.overview, distant)
    }
    detailed = next
    paintedSelection = selected
  }
  pack(detailed)

  return {
    group, objects,
    get detailed() { return detailed.size },
    get overview() { return input.length - detailed.size },
    select(id: string | undefined) { selected = id },
    update(camera: PerspectiveCamera, viewportHeight: number) {
      camera.getWorldDirection(sightline)
      const pixelScale = viewportHeight * .5 / Math.tan(camera.fov * Math.PI / 360)
      const candidates: { plant: Plant; score: number }[] = []
      for (const batch of batches) for (const plant of batch.plants) {
        if (selected !== undefined && plant.editableId === selected) {
          candidates.push({ plant, score: Infinity })
          continue
        }
        relative.set(plant.x, plant.y + plant.height * .53, plant.z).sub(camera.position)
        const distance = relative.length()
        const pixels = plant.height * pixelScale / Math.max(.1, distance)
        if (distance <= 95 && relative.dot(sightline) > distance * .53 && pixels > (detailed.has(plant) ? 29 : 38)) candidates.push({ plant, score: pixels })
      }
      candidates.sort((a, b) => b.score - a.score)
      const next = new Set(candidates.slice(0, woodlandDetailLimit).map(item => item.plant))
      if (selected === paintedSelection && next.size === detailed.size && [...next].every(plant => detailed.has(plant))) return false
      pack(next)
      return true
    },
    dispose() { for (const mesh of objects) mesh.dispose() },
  }
}
