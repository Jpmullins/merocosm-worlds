import { woodlandOverviewFiles } from './luma-woodland.js'
import { greenbeltOverviewFiles } from './luma-greenbelt.js'
import { siteKitFiles } from './luma-site-kit.js'
import { architectureModuleFiles, isModularFacade, modularFacades } from './luma-architecture-kit.js'

import published from './luma-published-assets.json' with { type: 'json' }

type PublishedFurnishingId = keyof typeof published.furnishings
const publishedFurnishingFiles = Object.fromEntries(Object.entries(published.furnishings)
  .map(([id, entry]) => [id, entry.file])) as Record<PublishedFurnishingId, string>
type PublishedWildlifeId = keyof typeof published.wildlife
const publishedWildlifeFiles = Object.fromEntries(Object.entries(published.wildlife)
  .map(([id, entry]) => [id, entry.file])) as Record<PublishedWildlifeId, string>
type PublishedVehicleId = keyof typeof published.vehicles
const publishedVehicleFiles = Object.fromEntries(Object.entries(published.vehicles)
  .map(([id, entry]) => [id, entry.file])) as Record<PublishedVehicleId, string>

type PublishedMotion = { ambientClip?: string; ambientWeather?: string; ambientLighting?: string; clips: readonly { name: string; seconds: number }[] }
const publishedMotion: Partial<Record<string, PublishedMotion>> = {
  ...published.outdoor, ...published.furnishings, ...published.wildlife, ...published.vehicles,
}
export const publishedAssetMotion = (id: string) => publishedMotion[id]

// Original Blender assets. File names are relative to public/luma-assets.
const landscapeFiles = {
  'luma/serviceberry-tree': 'serviceberry-tree.glb',
  'luma/apricot-tree': 'apricot-tree.glb',
  'luma/rain-garden': 'rain-garden.glb',
  'luma/garden-pavilion': 'garden-pavilion.glb',
  'luma/path-light': 'path-light.glb',
  'luma/meadow-strip': 'meadow-strip.glb',
  'luma/flight-apron': 'flight-apron.glb',
  'luma/field-apron': 'field-apron.glb',
  'luma/survey-hub-apron': 'survey-hub-apron.glb',
  'luma/survey-charge-pad': 'survey-charge-pad.glb',
  'luma/flight-controller': 'flight-controller.glb',
  'luma/rover-transfer-bay': 'rover-transfer-bay.glb',
  'luma/campus-crossing': 'campus-crossing.glb',
} as const

export const lumaConservatoryFiles = {
  'luma/curved-banquette': 'curved-banquette.glb',
  'luma/reading-table': 'reading-table.glb',
  'luma/tea-bar': 'tea-bar.glb',
  'luma/reed-screen': 'reed-screen.glb',
  'luma/canopy-mobile': 'canopy-mobile.glb',
  'luma/reading-rug': 'reading-rug.glb',
} as const
export const canopyDriftClip = 'Canopy drift'

export const lumaAssetFiles = {
  ...greenbeltOverviewFiles,
  ...woodlandOverviewFiles,
  'luma/workstation': 'workstation.glb',
  'luma/task-chair': 'task-chair.glb',
  'luma/service-cart': 'service-cart.glb',
  'luma/planter': 'planter.glb',
  'luma/panoramic-wall': 'panoramic-wall.glb',
  'luma/floor-deck': 'floor-deck.glb',
  'luma/research-hall': 'research-hall.glb',
  'luma/studio-hall': 'studio-hall.glb',
  'luma/commons-hall': 'commons-hall.glb',
  'luma/research-hall-overview': 'research-hall-overview.glb',
  'luma/studio-hall-overview': 'studio-hall-overview.glb',
  'luma/commons-hall-overview': 'commons-hall-overview.glb',
  'luma/greenhouse': 'greenhouse.glb',
  'luma/greenhouse-overview': 'greenhouse-overview.glb',
  'luma/supply-depot': 'supply-depot.glb',
  'luma/supply-depot-overview': 'supply-depot-overview.glb',
  'luma/observatory': 'observatory.glb',
  'luma/observatory-overview': 'observatory-overview.glb',
  'luma/flight-hangar': 'flight-hangar.glb',
  'luma/flight-hangar-overview': 'flight-hangar-overview.glb',
  'luma/survey-hub': 'survey-hub.glb',
  'luma/survey-hub-overview': 'survey-hub-overview.glb',
  'luma/field-operations': 'field-operations.glb',
  'luma/field-operations-overview': 'field-operations-overview.glb',
  'luma/field-outpost': 'field-outpost.glb',
  'luma/field-beacon': 'field-beacon.glb',
  'luma/survey-dock-lens': 'survey-dock-lens.glb',
  'luma/meadow-butterfly': 'meadow-butterfly.glb',
  'luma/instrument-bench': 'instrument-bench.glb',
  'luma/review-table': 'review-table.glb',
  'luma/campus-waypoint': 'campus-waypoint.glb',
  'luma/waiting-bench': 'waiting-bench.glb',
  'luma/standing-console': 'standing-console.glb',
  'luma/spectral-console': 'spectral-console.glb',
  'luma/service-cabinet': 'service-cabinet.glb',
  'luma/cultivation-station': 'cultivation-station.glb',
  'luma/seedling-rack': 'seedling-rack.glb',
  'luma/dispatch-station': 'dispatch-station.glb',
  'luma/dispatch-rack': 'dispatch-rack.glb',
  'luma/optics-station': 'optics-station.glb',
  'luma/optical-archive': 'optical-archive.glb',
  'luma/weather-station': 'weather-station.glb',
  'luma/tram-station': 'tram-station.glb',
  'luma/tram-track': 'tram-track.glb',
  'luma/campus-tram': 'campus-tram.glb',
  'luma/freight-lift': 'freight-lift.glb',
  'luma/freight-tote': 'freight-tote.glb',
  'luma/drone-inspection-bench': 'drone-inspection-bench.glb',
  'luma/drone-component-wall': 'drone-component-wall.glb',
  'luma/drone-service-trolley': 'drone-service-trolley.glb',
  ...lumaConservatoryFiles,
  ...architectureModuleFiles,
  ...siteKitFiles,
  ...publishedFurnishingFiles,
  ...publishedWildlifeFiles,
  ...publishedVehicleFiles,
  ...landscapeFiles,
} as const

export type LumaAssetId = keyof typeof lumaAssetFiles
export function isFlightYardAsset(asset: string | undefined) {
  return asset === 'luma/flight-hangar' || asset === 'luma/field-outpost' || asset === 'luma/survey-hub'
}
export type LumaLandscapeAsset = keyof typeof landscapeFiles
export type LumaConsoleAsset = 'luma/standing-console' | 'luma/spectral-console'
  | 'luma/cultivation-station' | 'luma/dispatch-station' | 'luma/optics-station' | 'luma/drone-inspection-bench'
export function isLumaConsole(asset: string): asset is LumaConsoleAsset {
  return asset === 'luma/standing-console' || asset === 'luma/spectral-console'
    || asset === 'luma/cultivation-station' || asset === 'luma/dispatch-station' || asset === 'luma/optics-station'
    || asset === 'luma/drone-inspection-bench'
}

export const lumaFacadeIds = [
  'luma/research-hall', 'luma/studio-hall', 'luma/commons-hall',
  'luma/greenhouse', 'luma/supply-depot', 'luma/observatory', 'luma/flight-hangar', 'luma/field-operations', 'luma/survey-hub',
] as const
export const fieldOperationsSize = { width: 9, depth: 6.5, height: 3.7613 }
export const surveyHubSize = { width: 13.8, depth: 8, height: 4.44 }
type LumaFacadeId = typeof lumaFacadeIds[number]
export function isLumaFacade(asset: string | undefined): asset is LumaFacadeId {
  return lumaFacadeIds.some(id => id === asset)
}

export const lumaRoomStyles = ['habitat', 'habitat-lab', 'habitat-review', 'habitat-grow', 'habitat-logistics', 'habitat-optics', 'habitat-airframe', 'habitat-conservatory', 'habitat-maintenance', 'habitat-coastal-lab', 'habitat-air-lab', 'habitat-seed-lab'] as const
export type LumaRoomStyle = typeof lumaRoomStyles[number]
export const lumaRoomLabels: Record<LumaRoomStyle, string> = {
  habitat: 'LUMA habitat', 'habitat-lab': 'LUMA research lab', 'habitat-review': 'LUMA review room',
  'habitat-grow': 'LUMA propagation lab', 'habitat-logistics': 'LUMA dispatch floor', 'habitat-optics': 'LUMA optics room',
  'habitat-airframe': 'LUMA airframe workshop',
  'habitat-conservatory': 'LUMA conservatory lounge',
  'habitat-maintenance': 'LUMA rotor maintenance bay',
  'habitat-coastal-lab': 'LUMA coastal survey lab',
  'habitat-air-lab': 'LUMA atmospheric field lab',
  'habitat-seed-lab': 'LUMA seedling lab',
}

export function isLumaRoom(style: string | undefined): style is LumaRoomStyle {
  return lumaRoomStyles.some(id => id === style)
}

export function lumaRoomForPlace(appearance?: { roomStyle?: string; asset?: string }): LumaRoomStyle | undefined {
  const style = appearance?.roomStyle
  if (style) {
    if (isLumaRoom(style)) return style
    if (style === 'meeting') return 'habitat-review'
    if (style === 'library') return 'habitat-lab'
    if (style === 'lounge') return 'habitat-conservatory'
    return 'habitat'
  }
  if (isModularFacade(appearance?.asset)) {
    const room = modularFacades[appearance.asset].room
    return isLumaRoom(room) ? room : undefined
  }
  switch (appearance?.asset) {
    case 'luma/studio-hall': return 'habitat'
    case 'luma/research-hall':
    case 'luma/field-operations': return 'habitat-lab'
    case 'luma/commons-hall': return 'habitat-review'
    case 'luma/greenhouse': return 'habitat-grow'
    case 'luma/supply-depot': return 'habitat-logistics'
    case 'luma/observatory': return 'habitat-optics'
    case 'luma/flight-hangar':
    case 'luma/survey-hub':
    case 'luma/field-outpost': return 'habitat-airframe'
  }
}
