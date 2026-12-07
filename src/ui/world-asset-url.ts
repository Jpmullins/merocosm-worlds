let assetBase: URL | undefined

/** Configure the directory containing the public LUMA and character asset trees. */
export function configureWorldAssetBase(base: URL | string): void {
  const url = new URL(base, document.baseURI)
  if (!url.pathname.endsWith('/')) url.pathname += '/'
  assetBase = url
}

export function worldAssetUrl(path: string): URL {
  return new URL(path, assetBase ?? document.baseURI)
}
