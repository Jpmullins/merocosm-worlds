import { isLumaFacade, lumaFacadeIds } from './luma-assets.js'
import { isModularFacade, modularFacadeIds } from './luma-architecture-kit.js'

export const placeAssetIds = [...lumaFacadeIds, 'luma/field-outpost', 'luma/tram-station', ...modularFacadeIds] as const
export type PlaceAssetId = typeof placeAssetIds[number]
type FacadeId = typeof lumaFacadeIds[number]

// The alias IDs remain valid in saved definitions and audit snapshots. Only the
// LUMA catalog resolves to model files.
const commercial = ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'i', 'j', 'k', 'l', 'm', 'n'] as const
const suburban = [...commercial, 'o', 'p', 'q', 'r', 's', 't', 'u'] as const
const towers = ['a', 'b', 'c', 'd', 'e'] as const
export const storedPlaceAssetIds = [
  ...placeAssetIds,
  ...commercial.map(id => `commercial/building-${id}` as const),
  ...towers.map(id => `commercial/building-skyscraper-${id}` as const),
  ...suburban.map(id => `suburban/building-type-${id}` as const),
] as const

export function defaultPlaceAsset(id: string, kind: string, height = 7): FacadeId {
  let hash = 2166136261
  for (const char of id) hash = Math.imul(hash ^ char.charCodeAt(0), 16777619) >>> 0
  const candidates: readonly FacadeId[] = kind === 'council' ? ['luma/commons-hall']
    : kind === 'department' ? ['luma/research-hall', 'luma/observatory']
    : kind === 'office' || kind === 'team' ? ['luma/commons-hall', 'luma/research-hall', 'luma/greenhouse']
    : height >= 28 ? ['luma/observatory', 'luma/supply-depot'] : ['luma/studio-hall', 'luma/research-hall', 'luma/commons-hall']
  return candidates[hash % candidates.length]
}

export function resolvePlaceAsset(asset: string | undefined, id: string, kind: string, height = 7): PlaceAssetId {
  if (isLumaFacade(asset) || isModularFacade(asset) || asset === 'luma/field-outpost' || asset === 'luma/tram-station') return asset
  return defaultPlaceAsset(asset ?? id, asset?.startsWith('suburban/') ? 'team' : kind, asset?.includes('skyscraper') ? 28 : height)
}
