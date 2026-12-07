import type { LumaAssetId } from './luma-assets.js'

import published from './luma-published-assets.json' with { type: 'json' }

type Furnishing = { name: string; category: string; width: number; height: number; depth?: number }

export const roomFurnishingCatalog = {
  'luma/workstation': { name: 'LUMA workstation', category: 'Workstations', width: 3.45, height: 2.30 },
  'luma/instrument-bench': { name: 'Instrument bench', category: 'Workstations', width: 3.45, height: 1.86 },
  'luma/review-table': { name: 'Review table', category: 'Workstations', width: 4.12, height: 1.35 },
  'luma/standing-console': { name: 'Standing console', category: 'Workstations', width: 2.02, height: 1.79 },
  'luma/spectral-console': { name: 'Spectral console', category: 'Workstations', width: 2.02, height: 1.79 },
  'luma/cultivation-station': { name: 'Cultivation station', category: 'Workstations', width: 2.37, height: 1.95 },
  'luma/dispatch-station': { name: 'Parcel dispatch station', category: 'Workstations', width: 2.37, height: 1.96 },
  'luma/optics-station': { name: 'Optics station', category: 'Workstations', width: 2.37, height: 2.06 },
  'luma/drone-inspection-bench': { name: 'Drone inspection bench', category: 'Workstations', width: 2.76, height: 2.67 },
  'luma/task-chair': { name: 'Task chair', category: 'Seating', width: .96, height: 1.52 },
  'luma/waiting-bench': { name: 'Waiting bench', category: 'Seating', width: 2.25, height: 1.10 },
  'luma/service-cart': { name: 'Service cart', category: 'Storage', width: 1.42, height: 1.16 },
  'luma/service-cabinet': { name: 'Service cabinet', category: 'Storage', width: 1.48, height: 1.82 },
  'luma/dispatch-rack': { name: 'Dispatch rack', category: 'Storage', width: 3.06, height: 2.36 },
  'luma/optical-archive': { name: 'Lens archive', category: 'Storage', width: 3.06, height: 2.26 },
  'luma/drone-component-wall': { name: 'Drone component wall', category: 'Storage', width: 2.84, height: 2.52 },
  'luma/drone-service-trolley': { name: 'Drone service trolley', category: 'Storage', width: 1.77, height: 1.33 },
  'luma/planter': { name: 'Habitat planter', category: 'Plants', width: 1.84, height: 1.14 },
  'luma/seedling-rack': { name: 'Seedling rack', category: 'Plants', width: 3.06, height: 2.91 },
  'luma/curved-banquette': { name: 'Curved banquette', category: 'Seating', width: 3.28518, height: .931 },
  'luma/reading-table': { name: 'Limestone reading table', category: 'Tables', width: 2.37666, height: .80403 },
  'luma/tea-bar': { name: 'Tea service bar', category: 'Tables', width: 3.45, height: 1.3775 },
  'luma/reed-screen': { name: 'Ash reed screen', category: 'Fixtures', width: 2.74, height: 2.4385 },
  'luma/canopy-mobile': { name: 'Canopy mobile', category: 'Fixtures', width: 2.418, height: 3.19091 },
  'luma/reading-rug': { name: 'Woven reading rug', category: 'Textiles', width: 4.0876, height: .03912 },
  ...published.furnishings,
} as const satisfies Partial<Record<LumaAssetId, Furnishing>>

export type RoomFurnishingAsset = keyof typeof roomFurnishingCatalog
export const roomFurnishingIds = Object.keys(roomFurnishingCatalog) as RoomFurnishingAsset[]
export const roomFurnishingLimit = 40
