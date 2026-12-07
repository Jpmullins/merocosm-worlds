import type { InstancedMesh } from 'three'
import type { PlaceLibrary } from './organization-place-models.js'
import { bindOutdoorPose } from './luma-outdoor-ambient.js'

export const forumShadeAssets = {
  'luma/forum-louver-canopy': 'Open the shading roof',
  'luma/forum-terrace-screen': 'Turn the terrace screen',
} as const
export type ForumShadeAsset = keyof typeof forumShadeAssets
export const isForumShadeAsset = (asset: string): asset is ForumShadeAsset => Object.hasOwn(forumShadeAssets, asset)
const skyFrameSeconds = 3.5
const daylight = .42
const travel = .54

export function demoForumShade(seconds: number) {
  const cycle = seconds % 13
  return { rain: cycle >= 2.45 && cycle < 6.2, night: cycle >= 6.2 && cycle < 10.8 ? 1 : 0 }
}

/** Apply a shared pose per asset batch. Each canopy keeps its authored hinge pivots. */
export function makeForumShade(library: PlaceLibrary, meshes: readonly InstancedMesh[]) {
  const assemblies = (Object.keys(forumShadeAssets) as ForumShadeAsset[]).flatMap(asset => {
    const rig = library.get(asset)?.[0]?.rig
    if (!rig) return []
    const pose = bindOutdoorPose(rig, meshes.filter(mesh => mesh.userData.assetId === asset))
    return pose ? [{ asset, pose }] : []
  })
  if (!assemblies.length) return

  let aperture = -1, mode: 'shade' | 'rain' | 'open-sky' = 'shade'
  function update(dt: number, night: number, rain: boolean, animate: boolean) {
    mode = rain ? 'rain' : night >= .75 ? 'open-sky' : 'shade'
    const target = rain ? 0 : daylight + (1 - daylight) * Math.max(0, Math.min(1, night))
    const step = Math.max(0, Math.min(.1, dt)) * travel
    const next = !animate || aperture < 0 || Math.abs(target - aperture) <= step ? target : aperture + Math.sign(target - aperture) * step
    if (next === aperture) return false
    aperture = next
    for (const { pose } of assemblies) {
      pose.mixer.setTime(skyFrameSeconds * aperture)
      pose.apply()
    }
    return true
  }
  update(0, 0, false, false)
  const count = (id: ForumShadeAsset) => assemblies.find(({ asset }) => asset === id)?.pose.slots.length ?? 0
  return {
    update,
    get status() { return { aperture, mode, canopies: count('luma/forum-louver-canopy'), screens: count('luma/forum-terrace-screen') } },
    dispose() { for (const { pose } of assemblies) pose.dispose() },
  }
}
