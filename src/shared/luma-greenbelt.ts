export const greenbeltOverviewFiles = {
  'luma/wind-pine-copse-overview': 'wind-pine-copse-overview.glb',
  'luma/copperleaf-grove-overview': 'copperleaf-grove-overview.glb',
  'luma/stratified-limestone-overview': 'stratified-limestone-overview.glb',
} as const

export type GreenbeltOverviewAsset = keyof typeof greenbeltOverviewFiles
