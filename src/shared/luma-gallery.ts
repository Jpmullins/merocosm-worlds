import manifest from './luma-gallery.json' with { type: 'json' }
import published from './luma-published-assets.json' with { type: 'json' }
import { lumaAssetFiles } from './luma-assets.js'
import type { LumaAssetId } from './luma-assets.js'
import { placeAssetIds } from './place-assets.js'
import type { PlaceAssetId } from './place-assets.js'
import { architectureModuleIds, architectureModules, isModularFacade, modularFacades } from './luma-architecture-kit.js'
import type { ModularFacadeId } from './luma-architecture-kit.js'
import { roomFurnishingCatalog, roomFurnishingIds } from './room-furnishing-catalog.js'
import type { RoomFurnishingAsset } from './room-furnishing-catalog.js'
import { siteKit, siteKitIds } from './luma-site-kit.js'
import type { SiteKitAsset } from './luma-site-kit.js'
import { sitePresetIds, sitePresets } from './luma-site-presets.js'
import type { SitePresetId } from './luma-site-presets.js'
import { characterAssetIds } from './character-assets.js'
import type { CharacterAssetId } from './character-assets.js'

export const galleryGroupLabels = {
  all: 'All assets', building: 'Buildings', furnishing: 'Furnishings', prop: 'Outdoor props',
  layout: 'Layouts', equipment: 'Equipment', vehicle: 'Vehicles', crew: 'Crew', wildlife: 'Wildlife',
}
export type GalleryGroup = keyof typeof galleryGroupLabels
type Description = { name: string; category?: string; thumbnail: string }
type Vehicle = keyof typeof manifest.vehicles | keyof typeof published.vehicles
type Wildlife = keyof typeof manifest.wildlife | keyof typeof published.wildlife
export type GalleryEntry = Description & (
  { group: 'building'; id: Exclude<PlaceAssetId, ModularFacadeId>; path: string } |
  { group: 'building'; id: ModularFacadeId } |
  { group: 'furnishing'; id: RoomFurnishingAsset; path: string } |
  { group: 'prop'; id: SiteKitAsset; path: string } |
  { group: 'layout'; id: SitePresetId } |
  { group: 'equipment'; id: LumaAssetId; path: string } |
  { group: 'vehicle'; id: Vehicle; path: string } |
  { group: 'wildlife'; id: Wildlife; path: string } |
  { group: 'crew'; id: CharacterAssetId; path: string }
)
const pathToModel = (file: string) => 'luma-assets/' + file
const thumbnailFor = (file: string) => 'luma-thumbnails/' + file.replace(/\.glb$/, '') + '.webp'
const equipment = (source: Partial<Record<LumaAssetId, string>>, category: string): GalleryEntry[] =>
  (Object.entries(source) as [LumaAssetId, string][]).map(([id, name]) => ({
    group: 'equipment', id, name, category, path: pathToModel(lumaAssetFiles[id]), thumbnail: thumbnailFor(lumaAssetFiles[id]),
  }))

export const galleryEntries: readonly GalleryEntry[] = [
  ...placeAssetIds.map((id): GalleryEntry => isModularFacade(id) ? ({
    group: 'building', id, name: modularFacades[id].name, category: 'Modular architecture', thumbnail: thumbnailFor(id.slice('luma/'.length) + '.glb'),
  }) : ({
    group: 'building', id, name: manifest.buildings[id], path: pathToModel(lumaAssetFiles[id]), thumbnail: thumbnailFor(lumaAssetFiles[id]),
  })),
  ...roomFurnishingIds.map((id): GalleryEntry => ({
    group: 'furnishing', id, name: roomFurnishingCatalog[id].name, category: roomFurnishingCatalog[id].category,
    path: pathToModel(lumaAssetFiles[id]), thumbnail: thumbnailFor(lumaAssetFiles[id]),
  })),
  ...siteKitIds.map((id): GalleryEntry => ({
    group: 'prop', id, name: siteKit[id].name, category: siteKit[id].category,
    path: pathToModel(siteKit[id].file), thumbnail: thumbnailFor(siteKit[id].file),
  })),
  ...sitePresetIds.map((id): GalleryEntry => ({
    group: 'layout', id, name: sitePresets[id].name, thumbnail: thumbnailFor('layout-' + id),
  })),
  ...equipment(manifest.surroundings, 'Landscape and structure'),
  ...equipment(manifest.equipment, 'Campus infrastructure'),
  ...architectureModuleIds.map((id): GalleryEntry => ({ group: 'equipment', id, name: architectureModules[id].name,
    category: 'Building modules', path: pathToModel(lumaAssetFiles[id]), thumbnail: thumbnailFor(lumaAssetFiles[id]) })),
  ...(Object.keys(manifest.vehicles) as (keyof typeof manifest.vehicles)[]).map((id): GalleryEntry => ({
    group: 'vehicle', id, name: manifest.vehicles[id], path: pathToModel(id + '.glb'), thumbnail: thumbnailFor(id),
  })),
  ...(Object.keys(published.vehicles) as (keyof typeof published.vehicles)[]).map((id): GalleryEntry => ({
    group: 'vehicle', id, name: published.vehicles[id].name, category: published.vehicles[id].category,
    path: pathToModel(lumaAssetFiles[id]), thumbnail: thumbnailFor(lumaAssetFiles[id]),
  })),
  ...(Object.keys(manifest.wildlife) as (keyof typeof manifest.wildlife)[]).map((id): GalleryEntry => ({
    group: 'wildlife', id, name: manifest.wildlife[id], path: pathToModel(lumaAssetFiles[id]), thumbnail: thumbnailFor(lumaAssetFiles[id]),
  })),
  ...(Object.keys(published.wildlife) as (keyof typeof published.wildlife)[]).map((id): GalleryEntry => ({
    group: 'wildlife', id, name: published.wildlife[id].name, category: published.wildlife[id].category,
    path: pathToModel(lumaAssetFiles[id]), thumbnail: thumbnailFor(lumaAssetFiles[id]),
  })),
  ...characterAssetIds.map((id): GalleryEntry => ({
    group: 'crew', id, name: manifest.crew[id], path: 'character-assets/' + id + '.glb', thumbnail: thumbnailFor(id),
  })),
]

export function findGalleryAssets(group: GalleryGroup, query: string) {
  const terms = query.toLowerCase().trim().split(/\s+/).filter(Boolean)
  return galleryEntries.filter(entry => {
    if (group !== 'all' && entry.group !== group) return false
    const text = [entry.name, entry.id, galleryGroupLabels[entry.group], entry.category].join(' ').toLowerCase()
    return terms.every(term => text.includes(term))
  })
}
