import catalog from './luma-site-kit.json' with { type: 'json' }

import published from './luma-published-assets.json' with { type: 'json' }

export const siteKit = { ...catalog, ...published.outdoor }
export type SiteKitAsset = keyof typeof siteKit
export const siteKitIds = Object.keys(siteKit) as SiteKitAsset[]
export const sitePropLimit = 10_000
export const siteKitFiles = Object.fromEntries(siteKitIds.map(id => [id, siteKit[id].file])) as Record<SiteKitAsset, string>

export function siteFinishPalette(asset: SiteKitAsset) {
  const entry = siteKit[asset]
  return 'finish' in entry ? entry.finish : undefined
}

export function resolveSiteFinish(asset: SiteKitAsset, id?: string) {
  const palette = siteFinishPalette(asset)
  if (!palette) return
  const option = palette.options.find(finish => finish.id === id) ?? palette.options[0]
  return option && { ...option, material: palette.material }
}
