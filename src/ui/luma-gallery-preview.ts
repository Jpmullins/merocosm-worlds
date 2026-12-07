import { worldAssetUrl } from './world-asset-url.js'
import { AnimationMixer, Box3, Group, Mesh, SkinnedMesh, Texture, Vector3 } from 'three'
import type { AnimationClip, Material, Skeleton } from 'three'
import type { GalleryEntry } from '../shared/luma-gallery.js'
import { stampSitePreset } from '../shared/luma-site-presets.js'
import type { SiteProp } from '../shared/society.js'
import { bundledModelLoader } from './bundled-model-loader.js'
import { packingInlet, packingTray } from '../shared/luma-orchard-packing.js'
import { demoForumShade, isForumShadeAsset } from './luma-forum-shade.js'
import { demoAirfieldWind, isAirfieldWindAsset } from './luma-airfield-wind.js'
import { isNurseryRill } from '../shared/luma-nursery-rill.js'
import { loadModularFacadePreview, loadPlaceLibrary, makeSiteInstances, retainPlaceLibrary } from './organization-place-models.js'
import { loadSurveyFleet } from './luma-survey-fleet.js'
import { canopySweepAngle, surveyAirframes } from './luma-airframes.js'
import type { SurveyAirframe } from './luma-airframes.js'
import { assembleLumaRover } from './luma-rover.js'
import { makeCampusTrams } from './luma-tram.js'
import type { TramLine } from './luma-tram-route.js'
import { isMeadowBed, meadowButterfly } from './luma-meadow.js'
import { coastalTern, usesCoastalFlock } from './luma-coastal-flock.js'
import { alderHeron, heronPreview, heronShelf } from './luma-alder-herons.js'
import { alderMinnow, alderShoalPool, alderShoalPreview } from './luma-alder-shoal.js'
import { hareRefuge, meadowHare } from './luma-meadow-hares.js'
import { finchBirdbath, gardenFinch, gardenFinchClip } from './luma-garden-finches.js'
import { transferCassette, transferGantry, transferPreset } from './luma-harbor-transfer.js'
import { harborDock, harborSkiff, skiffLapSeconds } from './luma-harbor-skiffs.js'
import { sweeperAsset, sweeperDock } from './luma-sweeper-court.js'
import { harborSeal, sealLedge } from './luma-harbor-seals.js'
import { alderCabin, alderCableway } from './luma-alder-cableway.js'
import { moonflowerPlanter, silkMoth } from './luma-night-garden.js'
import { lumaConservatoryFiles, publishedAssetMotion } from '../shared/luma-assets.js'
import type { LumaAssetId } from '../shared/luma-assets.js'
import { isArchitectureModuleMesh } from '../shared/luma-architecture-kit.js'
import { siteWaterCuts, siteLayoutBounds, tideSampler } from './luma-site-layout.js'
import { applyLumaSurfaceMaterials, isSharedSurfaceTexture } from './luma-surface-materials.js'
import { campusLayout, makeLandscape } from './organization-landscape.js'

type Figure = {
  group: Group
  bounds?: Box3
  motions?: string[]
  tick?: (seconds: number, motion: string) => void
  dispose: () => void
}
const airframes: Partial<Record<string, SurveyAirframe>> = Object.fromEntries(Object.entries(surveyAirframes).map(([id, { model }]) => [model, id as SurveyAirframe]))
export const galleryAssetUrl = (path: string) => worldAssetUrl(path).href

function disposeModels(...groups: Group[]) {
  const geometries = new Set<Mesh['geometry']>(), materials = new Set<Material>(), textures = new Set<Texture>()
  const skeletons = new Set<Skeleton>()
  for (const group of groups) group.traverse(object => {
    if (!(object instanceof Mesh)) return
    if (object instanceof SkinnedMesh) skeletons.add(object.skeleton)
    geometries.add(object.geometry)
    for (const material of [object.material].flat()) materials.add(material)
  })
  for (const geometry of geometries) geometry.dispose()
  for (const material of materials) {
    for (const value of Object.values(material)) if (value instanceof Texture && !isSharedSurfaceTexture(value)) textures.add(value)
    material.dispose()
  }
  for (const texture of textures) texture.dispose()
  for (const skeleton of skeletons) skeleton.dispose()
}

function outdoorMotionBounds(group: Group, mixer: AnimationMixer, clip: AnimationClip, precise = false) {
  if (precise) group.updateMatrixWorld(true)
  const bounds = new Box3().setFromObject(group, precise)
  const sample = new Box3()
  const steps = Math.min(60, Math.ceil(clip.duration * 8))
  const action = mixer.clipAction(clip).play()
  for (let frame = 1; frame < steps; frame++) {
    mixer.setTime(clip.duration * frame / steps)
    if (precise) group.updateMatrixWorld(true)
    bounds.union(sample.setFromObject(group, precise))
  }
  action.stop()
  mixer.setTime(0)
  group.updateMatrixWorld(true)
  return bounds
}

export async function loadGalleryFigure(entry: GalleryEntry): Promise<Figure> {
  if (entry.group === 'building' && !('path' in entry)) return loadModularFacadePreview(entry.id)
  const published = publishedAssetMotion(entry.id)
  if (entry.group === 'prop' && entry.id !== tideSampler && (!published?.clips.length || entry.id === moonflowerPlanter || isAirfieldWindAsset(entry.id) || isForumShadeAsset(entry.id))
      || entry.group === 'layout') {
    const items: SiteProp[] = entry.group === 'layout'
      ? stampSitePreset(entry.id, 0, 0, 0, 'gallery', 50) ?? []
      : [{ id: 'gallery', asset: entry.id, x: 0, z: 0, rotation: 0 }]
    const assets: LumaAssetId[] = items.map(item => item.asset)
    if (assets.some(isMeadowBed)) assets.push(meadowButterfly)
    if (assets.some(usesCoastalFlock)) assets.push(coastalTern)
    if (assets.includes(hareRefuge)) assets.push(meadowHare)
    if (assets.includes(finchBirdbath)) assets.push(gardenFinch)
    if (assets.includes(heronShelf)) assets.push(alderHeron)
    if (assets.includes(alderShoalPool)) assets.push(alderMinnow)
    if (assets.includes(harborDock)) assets.push(harborSkiff)
    if (assets.includes(sweeperDock)) assets.push(sweeperAsset)
    if (assets.includes(transferGantry)) assets.push(transferCassette)
    if (assets.includes(sealLedge)) assets.push(harborSeal)
    if (assets.includes(alderCableway)) assets.push(alderCabin)
    if (assets.includes(moonflowerPlanter)) assets.push(silkMoth)
    if (assets.includes(packingInlet)) assets.push(packingTray)
    const library = await loadPlaceLibrary(assets)
    const release = retainPlaceLibrary(library)
    const transferPreview = entry.group === 'layout' && entry.id === transferPreset
    const heronCloseup = entry.group === 'layout' && entry.id === heronPreview
    const shoalCloseup = entry.group === 'layout' && entry.id === alderShoalPreview
    const clock = { value: transferPreview ? skiffLapSeconds : shoalCloseup ? 2.6 : heronCloseup ? 1.2 : 0 }
    const wetness = { value: 0 }
    const layouts = [{ floor: 0, items }]
    const site = makeSiteInstances(layouts, library, undefined, clock, wetness)
    if (site.pollinators) site.group.add(site.pollinators.group)
    if (site.seabirds) site.group.add(site.seabirds.group)
    if (site.skiffs) site.group.add(site.skiffs.group)
    site.hares?.tick(0)
    site.finches?.tick(0)
    site.herons?.tick(clock.value)
    site.shoals?.tick(clock.value, undefined, site.herons?.activeStrikes)
    site.seals?.tick(0)
    site.cableways?.tick(0)
    const water = siteWaterCuts(layouts)
    site.nightGardens?.update(0, true, true, false)
    const bounds = shoalCloseup && site.shoals ? site.shoals.previewBounds
      : heronCloseup && site.herons ? site.herons.previewBounds
      : transferPreview && site.harborTransfers ? site.harborTransfers.previewBounds
      : entry.id === finchBirdbath && site.finches ? new Box3().setFromObject(site.group)
      : water.length || site.nightGardens ? new Box3().setFromObject(site.group) : undefined
    if (entry.id === finchBirdbath && bounds) {
      bounds.max.y += .75
      bounds.min.z -= .26
    }
    site.nightGardens?.update(0, false, true, false)
    const land = water.length ? makeLandscape([], 'garden', campusLayout([], 'garden', water), siteLayoutBounds(layouts), water) : undefined
    if (land) site.group.add(land.group)
    const hasStations = site.stationIds.length > 0
    const renewable = site.renewables?.status
    const rain = site.basinFinishes > 0 || !!site.ambient?.status.weatherCount
    const sceneryWater = site.waterFinishes && !items.every(item => isNurseryRill(item.asset))
    site.airfieldWind?.update(0, demoAirfieldWind(0), false)
    const motions = site.sweepers ? ['Sweep the crossing court'] : site.shoals ? ['Minnows in the current'] : site.herons ? ['Heron wades and fishes'] : site.finches ? [gardenFinchClip] : site.harborTransfers ? ['Skiff cassette transfer'] : site.forumShade ? ['Sun, rain and open sky'] : site.packingLines ? ['Pack an apricot tray'] : site.airfieldWind || site.chimes ? ['Shifting wind'] : site.cableways ? ['Cableway circuit'] : site.nightGardens ? ['Night garden'] : site.nurseryRills?.status.connected ? ['Irrigation flow'] : site.microgrid ? ['Store and supply power'] : rain ? ['Rainwater runoff'] : hasStations ? ['Optical sweep'] : site.tideSamplers ? ['Harbor drift'] : renewable ? [renewable.windCount && renewable.solarCount ? 'Wind and solar'
      : renewable.windCount ? 'Wind rotation' : 'Solar tracking'] : site.pollinators ? ['Meadow flight']
      : sceneryWater || site.windFinishes || site.ambient || site.hares || site.seals ? ['Ambient motion'] : undefined
    return { group: site.group, bounds, motions, tick(seconds) {
      clock.value += seconds
      wetness.value = rain ? Math.min(1, clock.value * 2) : 0
      site.ambient?.update(seconds, true, rain, true)
      site.tideSamplers?.update(clock.value)
      site.pollinators?.tick(clock.value)
      site.seabirds?.tick(clock.value)
      site.hares?.tick(clock.value)
      site.finches?.tick(clock.value)
      site.herons?.tick(clock.value)
      site.shoals?.tick(clock.value, undefined, site.herons?.activeStrikes)
      site.seals?.tick(clock.value)
      site.cableways?.tick(clock.value)
      site.nightGardens?.update(seconds, true, true, true)
      site.nurseryRills?.update(seconds)
      site.airfieldWind?.update(seconds, demoAirfieldWind(clock.value), true)
      site.chimes?.update(seconds, demoAirfieldWind(clock.value).speed, true)
      site.packingLines?.update(seconds)
      if (site.forumShade) {
        const shade = demoForumShade(clock.value)
        site.forumShade.update(seconds, shade.night, shade.rain, true)
      }
      site.skiffs?.update(clock.value)
      site.sweepers?.update(seconds, true)
      site.harborTransfers?.update()
      const sunlight = { x: .42, y: .73, z: Math.sin(clock.value * .85) * .58 }
      site.renewables?.update(seconds, 3.2, sunlight, true)
      site.microgrid?.update(seconds, { sun: sunlight, wind: 3.2, daylight: (1 + Math.cos(clock.value * .57)) / 2 }, true)
      if (hasStations) {
        const cycle = clock.value % 5
        const progress = Math.min(1, Math.max(0, (cycle - .4) / 3.2))
        site.showSamples(cycle < .4 || cycle > 4.6 ? [] : site.stationIds.map(id => ({ id, progress })), true)
      }
    }, dispose() { land?.dispose(); site.dispose(); release() } }
  }
  const airframe = entry.group === 'vehicle' ? airframes[entry.id] : undefined
  if (airframe) {
    const flight = await loadSurveyFleet({ [airframe]: 1 })
    const close = new Vector3()
    let time = 0
    const poses = [{ airframe, x: 0, y: .34, z: 0, yaw: 0, bank: 0, rotorAngle: 0, sensorAngle: 0 }]
    flight.update(poses, close, 0)
    const bounds = new Box3().setFromObject(flight.group)
    bounds.min.y = Math.min(bounds.min.y, 0)
    return { group: flight.group, bounds,
      motions: airframe === 'skylark' ? ['Hover', 'Canopy sweep'] : ['Hover'], tick(seconds, motion) {
        time += seconds
        poses[0].y = .34 + Math.sin(time * 3.1) * .075
        poses[0].bank = Math.sin(time * 1.8) * .055
        poses[0].rotorAngle = time * 21
        poses[0].sensorAngle = motion === 'Canopy sweep' ? canopySweepAngle(time / 4) : 0
        flight.update(poses, close, time)
      }, dispose: flight.dispose }
  }
  const loader = bundledModelLoader()
  const model = await loader.loadAsync(galleryAssetUrl(entry.path))
  if (Object.hasOwn(lumaConservatoryFiles, entry.id) || isArchitectureModuleMesh(entry.id) || entry.id === tideSampler ||
      published && (entry.group === 'prop' || entry.group === 'vehicle' || entry.group === 'furnishing')) {
    await applyLumaSurfaceMaterials(model.scene)
  }
  if (entry.id === 'service-rover' || entry.id === 'freight-rover') {
    let wheel: Group | undefined
    try {
      wheel = (await loader.loadAsync(galleryAssetUrl('luma-assets/service-rover-wheel.glb'))).scene
      const rover = assembleLumaRover(model.scene, wheel)
      let time = 0
      return { group: rover.group, motions: ['Wheel and steering check'], tick(seconds) {
        time += seconds
        rover.update(time * 2, Math.sin(time * 1.3) * .28)
      }, dispose: rover.dispose }
    } catch (cause) { disposeModels(model.scene, ...(wheel ? [wheel] : [])); throw cause }
  }
  if (entry.id === 'luma/campus-tram') {
    const line: TramLine = { id: 'gallery', length: 12, yaw: 0, track: { x: 0, z: 0, floor: 0, width: 2.16, depth: 12 },
      ends: [{ id: 'a', name: 'First platform', x: 0, z: 0, floor: 0, doors: 'Right' },
        { id: 'b', name: 'Second platform', x: 0, z: 12, floor: 0, doors: 'Left' }] }
    try {
      const tram = makeCampusTrams(model.scene, new Group(), [line])
      let time = 0
      return { group: tram.group, motions: ['Door cycle'], tick(seconds) {
        time += seconds
        tram.update(line.id, { x: 0, z: 0, floor: 0, yaw: 0, wheelDistance: 0, doorSide: 'Right',
          doorOpening: (1 - Math.cos(time * 1.7)) / 2 })
      }, dispose: tram.dispose }
    } catch (cause) { disposeModels(model.scene); throw cause }
  }
  const clips = model.animations.filter(clip => clip.duration > 0)
  const mixer = clips.length ? new AnimationMixer(model.scene) : undefined
  const skinnedWildlife = entry.id === meadowHare || entry.id === harborSeal
  const animated = skinnedWildlife || entry.id === gardenFinch ? clips[0] : entry.group === 'prop' && clips.find(clip => clip.name === published?.ambientClip)
  const bounds = mixer && animated ? outdoorMotionBounds(model.scene, mixer, animated, skinnedWildlife) : undefined
  let selected: string | undefined
  return { group: model.scene, bounds, motions: clips.map(clip => clip.name), tick(seconds, motion) {
    if (!mixer) return
    if (selected !== motion) {
      mixer.stopAllAction()
      const clip = clips.find(clip => clip.name === motion)
      if (clip) mixer.clipAction(clip).reset().play()
      selected = motion
    }
    mixer.update(seconds)
  }, dispose() { mixer?.stopAllAction(); mixer?.uncacheRoot(model.scene); disposeModels(model.scene) } }
}
