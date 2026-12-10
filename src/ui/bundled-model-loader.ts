import { TextureLoader } from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'

export function bundledModelLoader() {
  const loader = new GLTFLoader()
  // Packaged GLBs embed image bytes as blob URLs. Image elements use the app's
  // existing img-src policy, while ImageBitmapLoader fetches through connect-src.
  if (document.location.protocol === 'file:') {
    loader.register(parser => {
      parser.textureLoader = new TextureLoader(loader.manager)
      return { name: 'MerocosmBundledImages' }
    })
  }
  return loader
}
