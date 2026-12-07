const siteOverviews = {
  'luma/wind-pine-copse': 'luma/wind-pine-copse-overview',
  'luma/copperleaf-grove': 'luma/copperleaf-grove-overview',
  'luma/stratified-limestone': 'luma/stratified-limestone-overview',
  'luma/woodland-juniper': 'luma/woodland-juniper-overview',
  'luma/woodland-fallen-log': 'luma/woodland-fallen-log-overview',
  'luma/woodland-lupine': 'luma/woodland-lupine-overview',
} as const

type WoodlandAsset = keyof typeof siteOverviews
type PublishedOverview = keyof typeof published.overviews
export type WoodlandOverview = typeof siteOverviews[WoodlandAsset] | PublishedOverview
const publishedOverviews = Object.fromEntries(Object.entries(published.overviews).map(([id, record]) => [id, record.file])) as Record<PublishedOverview, string>
const overviewLinks: Readonly<Record<string, { file: string; overview?: string }>> = published.outdoor
export const woodlandOverviewFiles = {
  'luma/woodland-juniper-overview': 'woodland-juniper-overview.glb',
  'luma/woodland-fallen-log-overview': 'woodland-fallen-log-overview.glb',
  'luma/woodland-lupine-overview': 'woodland-lupine-overview.glb',
  ...publishedOverviews,
} as const

export function vegetationOverview(asset: string): WoodlandOverview | undefined {
  if (Object.hasOwn(siteOverviews, asset)) return siteOverviews[asset as WoodlandAsset]
  const linked = overviewLinks[asset]?.overview
  if (linked && Object.hasOwn(publishedOverviews, linked)) return linked as PublishedOverview
}
import published from './luma-published-assets.json' with { type: 'json' }
