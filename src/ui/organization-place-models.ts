import { worldAssetUrl } from './world-asset-url.js'
import { makeGeneratedWorldModels } from './generated-world-models.js'
import type { GeneratedPlayback } from './generated-world-models.js'
import type { MotionValues } from '../shared/world-motion.js'
import { vegetationOverview } from '../shared/luma-woodland.js'
import { makeWoodlandInstances } from './luma-woodland-instances.js'
import type { WoodlandInstance } from './luma-woodland-instances.js'
import { nodePosition } from './organization-map-layout.js'
import { Box3, BufferGeometry, Color, Group, InstancedMesh, Matrix3, Matrix4, Mesh, PointLight, Texture, Vector3 } from 'three'
import type { AnimationClip, Material, Object3D } from 'three'
import { bundledModelLoader } from './bundled-model-loader.js'
import { resolvePlaceAsset } from '../shared/place-assets.js'
import { architectureModules, configuredFacade, isArchitectureModuleMesh, isModularFacade, modularFacades } from '../shared/luma-architecture-kit.js'
import type { FacadeModuleReplacement, ModularFacadeId } from '../shared/luma-architecture-kit.js'
import { facadeFinishColor } from '../shared/luma-facade-finishes.js'
import type { FacadeFinish } from '../shared/luma-facade-finishes.js'
import { canopyDriftClip, fieldOperationsSize, isFlightYardAsset, isLumaFacade, lumaAssetFiles, lumaConservatoryFiles, publishedAssetMotion, surveyHubSize } from '../shared/luma-assets.js'
import { resolveSiteFinish, siteKit } from '../shared/luma-site-kit.js'
import { roomFurnishingCatalog } from '../shared/room-furnishing-catalog.js'
import { tramStationSize } from './luma-tram-route.js'
import { fieldOutpostSize } from './luma-flight-yard.js'
import type { LumaAssetId } from '../shared/luma-assets.js'
import type { SiteLayout, SocietyNode } from '../shared/society.js'
import type { GreenbeltPart } from './luma-greenbelt.js'
import type { GardenPart } from './luma-grounds.js'
import { roomLayoutForPlace } from './luma-room-layout.js'
import { isShoalWater, makeEnvironmentFinishes } from './luma-environment-finishes.js'
import { applyLumaSurfaceMaterials, isSharedSurfaceTexture } from './luma-surface-materials.js'
import { samplingAssets, samplingId } from './luma-survey-samples.js'
import type { SurveySample } from './luma-survey-samples.js'
import { makeMeadowButterflies, meadowButterfly, meadowRoutes } from './luma-meadow.js'
import { coastalFlightRoutes, coastalTern, makeCoastalFlock } from './luma-coastal-flock.js'
import { alderHeron, heronClip, heronShelf, makeAlderHerons } from './luma-alder-herons.js'
import { alderMinnow, makeAlderShoals, minnowClip } from './luma-alder-shoal.js'
import { makeMeadowHares, meadowHare } from './luma-meadow-hares.js'
import { gardenFinch, gardenFinchClip, makeGardenFinches } from './luma-garden-finches.js'
import { isTransferFixture, makeHarborMounts, makeHarborTransfers, transferClip, transferGantry } from './luma-harbor-transfer.js'
import { harborSkiff, harborSkiffRoutes, makeHarborSkiffs } from './luma-harbor-skiffs.js'
import { makeSweepers, sweeperAsset, sweeperClip, sweeperCourts, sweeperDock, sweeperSurface } from './luma-sweeper-court.js'
import { harborSeal, makeHarborSeals } from './luma-harbor-seals.js'
import { alderCabin, alderCableway, boardingClip, cablewayOrigin, makeCableways } from './luma-alder-cableway.js'
import { makeNightGardens, moonflowerClip, moonflowerPlanter, mothClip, nightGardenBeds, silkMoth } from './luma-night-garden.js'
import { airfieldWindAssets, isAirfieldWindAsset, makeAirfieldWind } from './luma-airfield-wind.js'
import { makeWindwardChimes, windwardChimeClip, windwardChimes } from './luma-windward-chimes.js'
import { makeSkyGardenLifts, skyLift, skyLiftClip } from './luma-sky-garden-lift.js'
import { makeTideFerries, tideFerryAsset, tideFerryClip } from './luma-tide-ferry.js'
import { makeRenewables } from './luma-renewables.js'
import type { RenewableJoint } from './luma-renewables.js'
import { isMicrogridAsset, makeMicrogrid, microgridClip } from './luma-microgrid.js'
import { makeSurveyUplink, surveyUplinkAsset, surveyUplinkClip } from './luma-survey-uplink.js'
import { rillSluice, rillSluiceClip } from '../shared/luma-nursery-rill.js'
import { isPackingStation, packingStations } from '../shared/luma-orchard-packing.js'
import { makePackingLines } from './luma-orchard-packing.js'
import { forumShadeAssets, isForumShadeAsset, makeForumShade } from './luma-forum-shade.js'
import { makeNurseryRills } from './luma-nursery-rill.js'
import { alderWaterCuts, canalWaterCuts, floatingSamplerBase, onCanalWater, siteMountHeight, sitePropElevation, tideSampler } from './luma-site-layout.js'
import { makeTideSamplers } from './luma-tide-samplers.js'
import { makeOutdoorAmbient } from './luma-outdoor-ambient.js'
import { makeSiteLighting } from './luma-site-lighting.js'
import { makeSiteBeams } from './luma-site-beams.js'
import type { Practical } from './luma-site-lighting.js'
import { makeTurnaroundIndicators, turnaroundChannels, turnaroundLocker } from './luma-turnaround.js'
import type { TurnaroundChannel } from './luma-turnaround.js'
import { dispatchBoard, dispatchDrumCount, dispatchDrumName, makeSurveyDispatch } from './luma-survey-dispatch.js'
import { inspectionClip, makeSurveyReceivingStations, returnScanner } from './luma-survey-receiving.js'
import { atlasCapacity, atlasPointerName, flightAtlasAsset, makeFlightAtlas } from './luma-flight-atlas.js'
import type { AtlasMarkers } from './luma-flight-atlas.js'
import { formationDemoNode, formationMarker, formationTableAsset, makeFormationTable } from './luma-formation-table.js'
import { coverageField, coverageFields, coverageTileCount, coverageTileName } from './luma-coverage-grid.js'
import { makeCoverageDisplay } from './luma-coverage-display.js'

export type PlaceRig = { model: Group; clip: AnimationClip; origin: Vector3; footprint: number }
type Template = {
  geometry: BufferGeometry; material: Material | Material[]; height: number; width: number; depth: number
  markers?: ReadonlyMap<string, Vector3>; rig?: PlaceRig; ambient?: PlaceRig; surveyRotor?: Vector3; surveyLamp?: boolean
  forage?: readonly Vector3[]; wing?: { pivot: Vector3; side: -1 | 1 }
  renewableJoint?: RenewableJoint
  practicals?: Practical[]
  turnaroundSignal?: TurnaroundChannel
  dispatchPivots?: readonly Vector3[]
  flightAtlas?: AtlasMarkers
  formationDisplay?: AtlasMarkers
  coveragePivots?: readonly Vector3[]
}
type PlaceModelId = LumaAssetId
type Part = { owner: string; asset: PlaceModelId; x: number; z: number; y?: number; width: number; depth?: number; height: number; rotation: number;
  editableId?: string; enamel?: { material: string; color: string }; facadeFinish?: FacadeFinish }
export type PlaceLibrary = Map<PlaceModelId, Template[]>
type CachedPlace = { promise: Promise<Template[]>; templates?: Template[] }
const cache = new Map<PlaceModelId, CachedPlace>()
const queue: (() => Promise<void>)[] = []
const readers = new WeakMap<Template[], number>()
let activeDownloads = 0

function pumpDownloads() {
  while (activeDownloads < 6 && queue.length) {
    const download = queue.shift()!
    activeDownloads++
    void download().finally(() => { activeDownloads--; pumpDownloads() })
  }
}

function loadPlace(id: PlaceModelId) {
  const cached = cache.get(id)
  if (cached) {
    cache.delete(id)
    cache.set(id, cached)
    return cached.promise
  }
  const entry: CachedPlace = { promise: new Promise((resolve, reject) => {
    queue.push(async () => {
      try {
        const base = worldAssetUrl('')
        const path = 'luma-assets/' + lumaAssetFiles[id]
        const gltf = await bundledModelLoader().loadAsync(new URL(path, base).href)
        const published = publishedAssetMotion(id)
        if (id === harborSkiff || id === sweeperAsset || id === alderCabin || Object.hasOwn(siteKit, id) || Object.hasOwn(lumaConservatoryFiles, id) ||
            published && Object.hasOwn(roomFurnishingCatalog, id) || isArchitectureModuleMesh(id) && !id.endsWith('-overview')) {
          await applyLumaSurfaceMaterials(gltf.scene)
        }
        const templates = templatesForPlace(gltf.scene, gltf.animations, published && {
          ambientClip: published.ambientClip, preciseBounds: true,
          rigClip: id === alderHeron ? heronClip : id === alderMinnow ? minnowClip : id === transferGantry ? transferClip
            : isForumShadeAsset(id) ? forumShadeAssets[id]
            : isPackingStation(id) ? packingStations[id].clip
            : isAirfieldWindAsset(id) ? airfieldWindAssets[id].clip
            : id === windwardChimes ? windwardChimeClip
            : id === skyLift ? skyLiftClip
            : id === tideFerryAsset ? tideFerryClip
            : id === gardenFinch ? gardenFinchClip
            : isMicrogridAsset(id) ? microgridClip(id)
            : id === surveyUplinkAsset ? surveyUplinkClip
            : id === sweeperAsset ? sweeperClip
            : id === meadowHare || id === harborSeal ? published.clips[0]?.name
            : id === returnScanner ? inspectionClip : id === alderCabin ? boardingClip
              : id === moonflowerPlanter ? moonflowerClip : id === silkMoth ? mothClip : id === rillSluice ? rillSluiceClip : undefined,
        })
        if (!templates.length) throw new Error('Architecture asset has no meshes: ' + id)
        entry.templates = templates
        resolve(templates)
      } catch (cause) {
        cache.delete(id)
        reject(cause)
      }
    })
  }) }
  cache.set(id, entry)
  pumpDownloads()
  return entry.promise
}

function trimIdlePlaces(needed?: PlaceLibrary) {
  const idle = [...cache].filter(([id, { templates }]) => templates && !readers.get(templates) && !needed?.has(id))
  for (const [id] of idle.slice(0, Math.max(0, idle.length - 96))) cache.delete(id)
}

/** Load the requested models, sharing individual downloads and templates across scenes. */
export async function loadPlaceLibrary(ids: Iterable<PlaceModelId>): Promise<PlaceLibrary> {
  const entries = await Promise.all([...new Set(ids)].map(async id => [id, await loadPlace(id)] as const))
  const library = new Map(entries)
  trimIdlePlaces(library)
  return library
}

export function templatesForPlace(scene: Group, animations: readonly AnimationClip[] = [],
  motion: { ambientClip?: string; rigClip?: string; preciseBounds?: boolean } = { ambientClip: canopyDriftClip, rigClip: 'Operate' }) {
  scene.updateMatrixWorld(true)
  const bounds = new Box3().setFromObject(scene, motion.preciseBounds)
  const framing = scene.userData.lumaPlacementSize
  if (Array.isArray(framing) && framing.length === 3 && framing.every(value => Number.isFinite(value) && value > 0)) {
    const [width, height, depth] = framing
    bounds.min.set(-width / 2, 0, -depth / 2)
    bounds.max.set(width / 2, height, depth / 2)
  }
  const size = bounds.getSize(new Vector3()), center = bounds.getCenter(new Vector3())
  const footprint = Math.max(.001, size.x, size.z)
  const origin = new Vector3(center.x, bounds.min.y, center.z)
  const landmark = (object: Object3D) => object.getWorldPosition(new Vector3()).sub(origin).divideScalar(footprint)
  const rotor = scene.getObjectByName('SurveyRotor')
  const lamp = scene.getObjectByName('SurveyLamp')
  const rotorPivot = rotor && landmark(rotor)
  const surveyParts = new Set<Mesh>(), surveyLamps = new Set<Mesh>()
  const turnaroundLenses = new Map<Mesh, TurnaroundChannel>()
  for (const channel of turnaroundChannels) {
    const name = channel[0].toUpperCase() + channel.slice(1)
    scene.getObjectByName(`Turnaround${name}Signal`)?.traverse(object => {
      if (object instanceof Mesh) turnaroundLenses.set(object, channel)
    })
  }
  const dispatchDrums = new Map<Mesh, number>()
  const dispatchPivots: Vector3[] = []
  if (scene.getObjectByName(dispatchDrumName(0))) for (let index = 0; index < dispatchDrumCount; index++) {
    const drum = scene.getObjectByName(dispatchDrumName(index))
    if (!drum) continue
    dispatchPivots.push(landmark(drum))
    drum.traverse(object => { if (object instanceof Mesh) dispatchDrums.set(object, index) })
  }
  const coverageCards = new Map<Mesh, number>()
  const coveragePivots: Vector3[] = []
  if (scene.getObjectByName(coverageTileName(0))) for (let index = 0; index < coverageTileCount; index++) {
    const card = scene.getObjectByName(coverageTileName(index))
    if (!card) continue
    coveragePivots.push(landmark(card))
    card.traverse(object => { if (object instanceof Mesh) coverageCards.set(object, index) })
  }
  const atlasMap = scene.getObjectByName('FlightAtlasMap')
  const atlasCorner = scene.getObjectByName('FlightAtlasCorner')
  const atlasPointer = scene.getObjectByName(atlasPointerName(0))
  const atlasParts = new Map<Mesh, number>()
  let atlasRig: AtlasMarkers | undefined
  if (atlasMap && atlasCorner && atlasPointer) {
    const center = landmark(atlasMap)
    const extent = landmark(atlasCorner).sub(center)
    extent.set(Math.abs(extent.x), 0, Math.abs(extent.z))
    if (extent.x > 0 && extent.z > 0) {
      atlasRig = { center, extent, pivot: landmark(atlasPointer) }
      for (let index = 0; index < atlasCapacity; index++) {
        scene.getObjectByName(atlasPointerName(index))?.traverse(object => {
          if (object instanceof Mesh) atlasParts.set(object, index)
        })
      }
    }
  }
  const tableCenter = scene.getObjectByName('FormationTableCenter')
  const tableCorner = scene.getObjectByName('FormationTableCorner')
  const tableAircraft = scene.getObjectByName(formationMarker)
  const tableDemoParts = new Set<Mesh>(), tableGlyphParts = new Set<Mesh>()
  let displayRig: AtlasMarkers | undefined
  if (tableCenter && tableCorner && tableAircraft) {
    const center = landmark(tableCenter)
    const extent = landmark(tableCorner).sub(center)
    extent.set(Math.abs(extent.x), 0, Math.abs(extent.z))
    if (extent.x > 0 && extent.z > 0) displayRig = { center, extent, pivot: landmark(tableAircraft) }
    scene.traverse(node => {
      if (formationDemoNode.test(node.name)) node.traverse(part => {
        if (part instanceof Mesh) tableDemoParts.add(part)
      })
    })
    tableAircraft.traverse(part => { if (part instanceof Mesh) tableGlyphParts.add(part) })
  }
  const forage: Vector3[] = [], wings = new Map<Mesh, NonNullable<Template['wing']>>()
  const joints = new Map<Mesh, RenewableJoint>()
  for (const [name, axis] of [['WindRotor', 'wind'], ['SolarHinge', 'solar']] as const) {
    const joint = scene.getObjectByName(name)
    if (!joint) continue
    const pivot = landmark(joint)
    joint.traverse(mesh => { if (mesh instanceof Mesh) joints.set(mesh, { axis, pivot }) })
  }
  rotor?.traverse(mesh => { if (mesh instanceof Mesh) surveyParts.add(mesh) })
  lamp?.traverse(mesh => { if (mesh instanceof Mesh) surveyLamps.add(mesh) })
  for (const side of [-1, 1] as const) {
    const root = scene.getObjectByName(side < 0 ? 'ButterflyLeftWing' : 'ButterflyRightWing')
    if (!root) continue
    const pivot = landmark(root)
    root.traverse(mesh => { if (mesh instanceof Mesh) wings.set(mesh, { pivot, side }) })
  }
  scene.traverse(object => { if (object.name.startsWith('MeadowForage')) forage.push(landmark(object)) })
  const windFabric = !!(scene.getObjectByName('WindSockSwivel') || scene.getObjectByName('WindRibbonSwivel'))
  const templates: Template[] = [], markers = new Map<string, Vector3>(), practicals: Practical[] = []
  for (const [name, value] of Object.entries(scene.userData.lumaWork ?? {})) {
    if (!Array.isArray(value) || value.length !== 3 || !value.every(Number.isFinite)) continue
    markers.set(name, new Vector3(value[0] - center.x, value[1] - bounds.min.y, value[2] - center.z)
      .multiplyScalar(1 / footprint))
  }
  const cablewayAnchor = scene.getObjectByName(cablewayOrigin)
  if (cablewayAnchor) markers.set(cablewayOrigin, landmark(cablewayAnchor))
  scene.traverse(object => {
    if (object instanceof PointLight && object.intensity > 0 && object.distance > 0) {
      practicals.push({ position: landmark(object), color: object.color.clone(), intensity: object.intensity, range: object.distance / footprint })
    }
    if (!(object instanceof Mesh)) return
    const drum = dispatchPivots.length === dispatchDrumCount ? dispatchDrums.get(object) : undefined
    if (drum !== undefined && drum !== 0) return
    const card = coveragePivots.length === coverageTileCount ? coverageCards.get(object) : undefined
    if (card !== undefined && card !== 0) return
    const pointer = atlasParts.get(object)
    if (pointer !== undefined && pointer !== 0) return
    if (tableDemoParts.has(object) && !(displayRig && tableGlyphParts.has(object))) return
    const geometry = object.geometry.clone().applyMatrix4(object.matrixWorld)
    geometry.translate(-center.x, -bounds.min.y, -center.z)
    geometry.scale(1 / footprint, 1 / footprint, 1 / footprint)
    if (windFabric && geometry.morphTargetsRelative && geometry.morphAttributes.position?.length) {
      // Three transforms the base geometry but leaves its relative morph deltas in mesh space.
      const displacement = new Matrix3().setFromMatrix4(object.matrixWorld).multiplyScalar(1 / footprint)
      const normal = new Matrix3().getNormalMatrix(object.matrixWorld)
      for (const attribute of geometry.morphAttributes.position ?? []) attribute.applyMatrix3(displacement)
      for (const attribute of geometry.morphAttributes.normal ?? []) attribute.applyMatrix3(normal)
    }
    geometry.userData.sharedPlaceAsset = true
    templates.push({ geometry, material: object.material, height: size.y / footprint, width: size.x / footprint,
      depth: size.z / footprint, markers: markers.size ? markers : undefined,
      surveyRotor: surveyParts.has(object) ? rotorPivot : undefined, surveyLamp: surveyLamps.has(object),
      turnaroundSignal: turnaroundLenses.get(object),
      dispatchPivots: drum === 0 ? dispatchPivots : undefined,
      coveragePivots: card === 0 ? coveragePivots : undefined,
      flightAtlas: pointer === 0 ? atlasRig : undefined,
      formationDisplay: tableGlyphParts.has(object) ? displayRig : undefined,
      forage: forage.length ? forage : undefined, wing: wings.get(object), renewableJoint: joints.get(object) })
  })
  if (templates.length) {
    if (practicals.length) templates[0].practicals = practicals
    for (const [key, name] of [['rig', motion.rigClip], ['ambient', motion.ambientClip]] as const) {
      const clip = animations.find(item => item.name === name && item.duration > 0)
      if (clip) templates[0][key] = { model: scene, clip, origin, footprint }
    }
  }
  return templates
}
/** Release GPU allocations when no rendered scene uses a model. */
export function retainPlaceLibrary(library: PlaceLibrary) {
  const entries = new Set(library.values())
  for (const templates of entries) readers.set(templates, (readers.get(templates) ?? 0) + 1)
  let released = false
  return () => {
    if (released) return
    released = true
    const materials = new Set<Material>(); const textures = new Set<Texture>()
    for (const templates of entries) {
      const count = readers.get(templates)! - 1
      readers.set(templates, count)
      if (count) continue
      for (const template of templates) {
        template.geometry.dispose()
        const animated = template.rig ?? template.ambient
        animated?.model.traverse(object => {
          if (object instanceof Mesh) object.geometry.dispose()
        })
        for (const material of [template.material].flat()) materials.add(material)
      }
    }
    for (const material of materials) {
      for (const value of Object.values(material)) {
        if (value instanceof Texture && !isSharedSurfaceTexture(value)) textures.add(value)
      }
      material.dispose()
    }
    for (const texture of textures) texture.dispose()
    trimIdlePlaces()
  }
}

type FacadeAppearance = { facadeModules?: readonly FacadeModuleReplacement[]; facadeFinish?: FacadeFinish }
function facadeParts(owner: string, id: ModularFacadeId, distant: boolean, x: number, z: number, rotation: number, scale = 1, appearance?: FacadeAppearance): Part[] {
  const c = Math.cos(rotation), s = Math.sin(rotation)
  return configuredFacade(id, appearance?.facadeModules).parts.map(part => {
    const size = architectureModules[part.asset]
    return { owner, asset: distant ? `${part.asset}-overview` : part.asset, x: x + scale * (part.x*c + part.z*s),
      z: z + scale * (part.z*c - part.x*s), y: part.y*scale, rotation: rotation + part.turn*Math.PI/2,
      width: size.width*scale, depth: size.depth*scale, height: size.height*scale, facadeFinish: appearance?.facadeFinish }
  })
}

export async function loadModularFacadePreview(id: ModularFacadeId, appearance?: FacadeAppearance) {
  const parts = facadeParts(id, id, false, 0, 0, 0, 1, appearance)
  const library = await loadPlaceLibrary(parts.map(part => part.asset))
  const release = retainPlaceLibrary(library)
  const models = makeAssetInstances(parts, library)
  models.transform(id, { x: 0, z: 0, floor: 0 })
  models.computeBounds()
  return { group: models.group, dispose() { models.dispose(); release() } }
}

function placeParts(nodes: SocietyNode[], heights: ReadonlyMap<string, number>, contents: ReadonlyMap<string, SocietyNode[]>, distant = false, interior = false, landscape: 'city' | 'garden' | 'bare' = 'city') {
  const parts: Part[] = []
  for (const node of nodes) {
    if (node.kind === 'agent') continue
    const height = heights.get(node.id) ?? 7
    if (interior) {
      const people = (contents.get(node.id) ?? []).filter(child => child.kind === 'agent').length
      for (const { furnishingId, ...part } of roomLayoutForPlace(node, people, distant)) parts.push({ owner: node.id, editableId: furnishingId, ...part })
    } else if (node.appearance?.asset === 'luma/tram-station' || node.appearance?.asset === 'luma/field-outpost') {
      const dimensions = node.appearance.asset === 'luma/tram-station' ? { width: tramStationSize.length, height: tramStationSize.height } : fieldOutpostSize
      parts.push({ owner: node.id, asset: node.appearance.asset, x: 0, z: 0, width: dimensions.width, height: dimensions.height,
        rotation: (node.appearance.rotation ?? 0) * Math.PI / 2 })
    } else if (node.kind === 'community' || node.appearance?.layout === 'district' && !node.appearance.asset) {
      // A community is a district of its actual child places, rather than an invented roster of buildings.
      parts.push({ owner: node.id, asset: 'luma/floor-deck', x: 0, z: 0, width: 17, height: .12, rotation: 0 })
      const places = (contents.get(node.id) ?? []).filter(child => child.kind !== 'agent').slice(0, 16)
      const points = places.map((place, index) => nodePosition(place, index, places.length)); const xs = points.map(point => point.x), zs = points.map(point => point.z)
      const minX = Math.min(0, ...xs), maxX = Math.max(0, ...xs), minZ = Math.min(0, ...zs), maxZ = Math.max(0, ...zs); const scale = 12 / Math.max(12, maxX - minX, maxZ - minZ)
      places.forEach((place, index) => {
        const asset = resolvePlaceAsset(place.appearance?.asset, place.id, place.kind, heights.get(place.id))
        const centerX = (points[index].x - (minX + maxX) / 2) * scale
        const centerZ = (points[index].z - (minZ + maxZ) / 2) * scale
        const rotation = (place.appearance?.rotation ?? 0) * Math.PI / 2
        if (isModularFacade(asset)) {
          const dimensions = modularFacades[asset]
          parts.push(...facadeParts(node.id, asset, true, centerX, centerZ, rotation, 3.4 / Math.max(dimensions.width, dimensions.depth), place.appearance))
          return
        }
        const height = asset === 'luma/tram-station' ? 3.4 * tramStationSize.height / tramStationSize.length
          : asset === 'luma/field-outpost' ? 3.4 * fieldOutpostSize.height / fieldOutpostSize.width
          : asset === 'luma/survey-hub' ? 3.4 * surveyHubSize.height / surveyHubSize.width
          : asset === 'luma/field-operations' ? 3.4 * fieldOperationsSize.height / fieldOperationsSize.width
            : Math.min(9, Math.max(2.5, (heights.get(place.id) ?? 7) * .35))
        parts.push({ owner: node.id, asset: isLumaFacade(asset) ? `${asset}-overview` : asset, x: centerX, z: centerZ, width: 3.4, height, rotation })
      })
    } else {
      const asset = resolvePlaceAsset(node.appearance?.asset, node.id, node.kind, height)
      const angle = (node.appearance?.rotation ?? 0) * Math.PI / 2
      if (isModularFacade(asset)) {
        parts.push(...facadeParts(node.id, asset, distant, 0, 0, angle, 1, node.appearance))
        continue
      }
      const dimensions = asset === 'luma/survey-hub' ? surveyHubSize
        : { width: 9, height: asset === 'luma/field-operations' ? fieldOperationsSize.height : height }
      parts.push({ owner: node.id, asset: distant && isLumaFacade(asset) ? `${asset}-overview` : asset, x: 0, z: 0,
        width: dimensions.width, height: dimensions.height, rotation: angle })
      if (isLumaFacade(asset) && !isFlightYardAsset(asset) && !distant && landscape !== 'bare') {
        const entrance = (model: LumaAssetId, dx: number, dz: number, width: number, height: number) => parts.push({ owner: node.id, asset: model,
          x: dx * Math.cos(angle) + dz * Math.sin(angle), z: dz * Math.cos(angle) - dx * Math.sin(angle), width, height, rotation: angle })
        entrance('luma/campus-waypoint', -2.65, 4.1, .62, 1.62)
        if (asset !== 'luma/supply-depot') entrance('luma/waiting-bench', 2.5, 4.05, 2.28, 1.10)
      }
    }
  }
  const owners = new Map(nodes.map(node => [node.id, node]))
  for (const part of parts) {
    const owner = owners.get(part.owner)!; if (!interior && owner.kind !== 'community' && (owner.appearance?.layout !== 'district' || !!owner.appearance.asset)) continue
    const angle = (owner.appearance?.rotation ?? 0) * Math.PI / 2; const x = part.x, z = part.z
    part.x = x * Math.cos(angle) + z * Math.sin(angle); part.z = -x * Math.sin(angle) + z * Math.cos(angle); part.rotation += angle
  }
  return parts
}

export function requiredPlaceAssets(...args: Parameters<typeof placeParts>): Set<PlaceModelId> {
  return new Set(placeParts(...args).map(part => part.asset))
}

export function makePlaceInstances(nodes: SocietyNode[], heights: ReadonlyMap<string, number>, contents: ReadonlyMap<string, SocietyNode[]>, library: PlaceLibrary, distant = false, interior = false, landscape: 'city' | 'garden' | 'bare' = 'city', riggedAssets?: ReadonlySet<LumaAssetId>) {
  const parts = placeParts(nodes, heights, contents, distant, interior, landscape)
  return makeAssetInstances(riggedAssets ? parts.filter(part => !riggedAssets.has(part.asset as LumaAssetId)) : parts, library)
}

export function makeSiteInstances(layouts: readonly SiteLayout[], library: PlaceLibrary, editableFloor?: number, motion = { value: 0 },
  wetness?: { value: number }, linkedMotion?:ReadonlyMap<string,MotionValues>,generatedOptions?:{playback?:GeneratedPlayback;mountHeight?:number}) {
  const owner = 'site'
  const water = canalWaterCuts(layouts)
  const alderWater = alderWaterCuts(layouts)
  const harborMount = makeHarborMounts(layouts)
  const sweeperRoutes = sweeperCourts(layouts)
  const dockMounts = new Set(sweeperRoutes.map(({ floor, dock }) => floor + ':' + dock.id))
  const floating: number[] = []
  const scenery: WoodlandInstance[] = []
  let samplerIndex = 0
  const parts = layouts.flatMap(({ floor, items }) => items.flatMap(({ asset, id, x, z, rotation, finish }) => {
    const { width, depth, height } = siteKit[asset]
    const wet = asset === tideSampler && onCanalWater(water, floor, x, z)
    if (asset === tideSampler) {
      if (wet) floating.push(samplerIndex)
      samplerIndex++
    }
    const fixtureMount = isTransferFixture(asset) ? harborMount({ x, z }, floor)
      : asset === sweeperDock && dockMounts.has(floor + ':' + id) ? siteMountHeight + sweeperSurface : undefined
    const dryShelf = asset === heronShelf && !onCanalWater(alderWater, floor, x, z)
    const base = fixtureMount ?? (wet ? floatingSamplerBase : dryShelf ? siteMountHeight : sitePropElevation(asset))
    const turn = rotation * Math.PI / 2
    const editableId = floor === editableFloor ? id : undefined
    const overview = vegetationOverview(asset)
    if (overview && library.has(overview) && library.has(asset)) {
      scenery.push({ asset, overview, x, z, y: floor * 7 + base, width, depth, height, rotation: turn, editableId })
      return []
    }
    return [{ owner, asset, x, z, y: floor * 7 + base - siteMountHeight, width: Math.max(width, depth), height,
      rotation: turn, editableId, enamel: resolveSiteFinish(asset, finish) }]
  }))
  const finishes = makeEnvironmentFinishes(motion, wetness)
  const instances = makeAssetInstances(parts, library, finishes.map)
  const generated = makeGeneratedWorldModels(layouts,editableFloor,linkedMotion,generatedOptions?.playback,generatedOptions?.mountHeight)
  if (generated) instances.group.add(generated.group)
  const woodland = scenery.length ? makeWoodlandInstances(scenery, library, finishes.map) : undefined
  if (woodland) instances.group.add(woodland.group)
  instances.transform(owner, { floor: 0, x: 0, z: 0 })
  instances.computeBounds()
  for (const mesh of instances.objects) {
    mesh.frustumCulled = !mesh.userData.surveyRotor && !mesh.userData.renewableJoint
    if ([mesh.material].flat().some(material => isShoalWater(material.name))) mesh.renderOrder = 1
  }
  const nurseryRills = makeNurseryRills(layouts, instances.objects, library.get(rillSluice)?.[0]?.rig)
  const packingLines = makePackingLines(layouts, library, instances.objects)
  if (packingLines) instances.group.add(packingLines.group)
  const forumShade = makeForumShade(library, instances.objects)
  const airfieldWind = makeAirfieldWind(library, instances.objects)
  const chimes = makeWindwardChimes(library, instances.objects)
  const skyLifts = makeSkyGardenLifts(layouts, library, instances.objects)
  const tideFerries = makeTideFerries(layouts, library, instances.objects)
  const ambient = makeOutdoorAmbient(library, instances.objects)
  const beams = ambient && makeSiteBeams(ambient.emitters)
  if (beams) instances.group.add(beams.group)
  const turnaround = makeTurnaroundIndicators(layouts.flatMap(({ floor, items }) => items.filter(item => item.asset === turnaroundLocker)
    .map(({ x, z }) => ({ x, z, floor }))), instances.objects.filter(mesh => mesh.userData.turnaroundSignal))
  const receivingRig = library.get(returnScanner)?.[0]?.rig
  const receiving = receivingRig && makeSurveyReceivingStations(receivingRig,
    layouts.flatMap(({ floor, items }) => items.filter(item => item.asset === returnScanner).map(({ x, z }) => ({ x, z, floor }))),
    instances.objects.filter(mesh => mesh.userData.assetId === returnScanner))
  const dispatchParts = library.get(dispatchBoard)?.filter(part => part.dispatchPivots) ?? []
  const dispatchTemplate = dispatchParts[0]
  const dispatch = dispatchTemplate && makeSurveyDispatch(parts.filter(part => part.asset === dispatchBoard)
    .map(({ x, z, y, width, height, rotation }) => ({
      x, z, floor: Math.round((y ?? 0) / 7),
      placement: new Matrix4().makeRotationY(rotation).scale(new Vector3(width, height / dispatchTemplate.height, width))
        .setPosition(x, (y ?? 0) + siteMountHeight, z),
    })), dispatchTemplate.dispatchPivots!, dispatchParts)
  if (dispatch) instances.group.add(dispatch.group)
  const coverageParts = library.get(coverageField)?.filter(part => part.coveragePivots) ?? []
  const coverageTemplate = coverageParts[0]
  const coverage = coverageTemplate?.coveragePivots && makeCoverageDisplay(coverageFields(layouts).map(field => {
    const { width, height } = siteKit[coverageField]
    return { id: field.id, editableId: field.floor === editableFloor ? field.propId : undefined,
      placement: new Matrix4().makeRotationY(field.rotation * Math.PI / 2)
        .scale(new Vector3(width, height / coverageTemplate.height, width))
        .setPosition(field.x, field.floor * 7 + siteMountHeight, field.z) }
  }), coverageTemplate.coveragePivots, coverageParts)
  if (coverage) instances.group.add(coverage.group)
  const atlasParts = library.get(flightAtlasAsset)?.filter(part => part.flightAtlas) ?? []
  const atlasTemplate = atlasParts[0]
  const atlas = atlasTemplate?.flightAtlas && makeFlightAtlas(parts.filter(part => part.asset === flightAtlasAsset)
    .map(({ x, z, y, width, height, rotation }) => new Matrix4().makeRotationY(rotation)
      .scale(new Vector3(width, height / atlasTemplate.height, width))
      .setPosition(x, (y ?? 0) + siteMountHeight, z)), atlasTemplate.flightAtlas, atlasParts,
  layouts.flatMap(({ items }) => items.filter(item => samplingAssets.some(asset => asset === item.asset))))
  if (atlas) instances.group.add(atlas.group)
  const formationParts = library.get(formationTableAsset)?.filter(part => part.formationDisplay) ?? []
  const formationTemplate = formationParts[0]
  const formationTable = formationTemplate?.formationDisplay && makeFormationTable(parts.filter(part => part.asset === formationTableAsset)
    .map(({ x, z, y = 0, width, height, rotation }) => ({
      floor: Math.round(y / 7),
      placement: new Matrix4().makeRotationY(rotation).scale(new Vector3(width, height / formationTemplate.height, width))
        .setPosition(x, y + siteMountHeight, z),
    })), formationTemplate.formationDisplay, formationParts, layouts.flatMap(({ floor, items }) =>
      items.filter(item => samplingAssets.some(asset => asset === item.asset)).map(({ x, z }) => ({ x, z, floor }))))
  if (formationTable) instances.group.add(formationTable.group)
  const yAxis = new Vector3(0, 1, 0)
  const cabinRig = library.get(alderCabin)?.[0]?.rig
  const cableTemplate = library.get(alderCableway)?.[0]
  const cableAnchor = cableTemplate?.markers?.get(cablewayOrigin)
  const cableways = cabinRig && cableTemplate && cableAnchor && makeCableways(cabinRig, parts.filter(part => part.asset === alderCableway)
    .map(({ x, y, z, width, height, rotation }) => ({
      rotation, position: cableAnchor.clone().multiply(new Vector3(width, height / cableTemplate.height, width))
        .applyAxisAngle(yAxis, rotation).add(new Vector3(x, (y ?? 0) + siteMountHeight, z)),
    })))
  if (cableways) instances.group.add(cableways.group)
  const installedLights = parts.flatMap(part => {
    const template = library.get(part.asset)?.[0]
    return template?.practicals?.map(source => ({ ...source, range: source.range * part.width,
      position: source.position.clone().multiply(new Vector3(part.width, part.height / Math.max(.001, template.height), part.width))
        .applyAxisAngle(yAxis, part.rotation).add(new Vector3(part.x, (part.y ?? 0) + siteMountHeight, part.z)),
    })) ?? []
  })
  const lighting = makeSiteLighting([...installedLights,...generated?.practicals??[]])
  if (lighting) instances.group.add(lighting.group)
  const sampling = samplingAssets.flatMap(asset => {
    const ids = layouts.flatMap(({ floor, items }) => items.filter(item => item.asset === asset).map(item => samplingId(floor, item.id)))
    return ids.length ? [makeSamplingActivity(ids, instances.objects.filter(mesh => mesh.userData.assetId === asset))] : []
  })
  const renewables = makeRenewables(instances.objects, parts)
  const microgrid = makeMicrogrid(layouts, library, instances.objects)
  const surveyUplink = makeSurveyUplink(layouts, library, instances.objects)
  const tideSamplers = makeTideSamplers(instances.objects, floating)
  tideSamplers?.update(motion.value)
  const butterfly = library.get(meadowButterfly)
  const routes = butterfly ? meadowRoutes(layouts, asset => library.get(asset)?.[0]) : []
  const pollinators = butterfly && routes.length ? makeMeadowButterflies(butterfly, routes) : undefined
  pollinators?.tick(motion.value)
  const tern = library.get(coastalTern)
  const ternRig = tern?.[0]?.ambient
  const seabirds = tern && ternRig && makeCoastalFlock(tern, ternRig, coastalFlightRoutes(layouts))
  seabirds?.tick(motion.value)
  const hareRig = library.get(meadowHare)?.[0]?.rig
  const hares = hareRig && makeMeadowHares(hareRig, layouts)
  if (hares) instances.group.add(hares.group)
  const finchRig = library.get(gardenFinch)?.[0]?.rig
  const finches = finchRig && makeGardenFinches(finchRig, layouts)
  if (finches) instances.group.add(finches.group)
  const heronRig = library.get(alderHeron)?.[0]?.rig
  const herons = heronRig && makeAlderHerons(heronRig, layouts)
  if (herons) instances.group.add(herons.group)
  const minnowRig = library.get(alderMinnow)?.[0]?.rig
  const shoals = minnowRig && makeAlderShoals(minnowRig, layouts)
  if (shoals) instances.group.add(shoals.group)
  const sealRig = library.get(harborSeal)?.[0]?.rig
  const seals = sealRig && makeHarborSeals(sealRig, layouts)
  if (seals) instances.group.add(seals.group)
  const moonflowers = library.get(moonflowerPlanter)?.[0]?.rig
  const mothRig = library.get(silkMoth)?.[0]?.rig
  const nightGardens = moonflowers && makeNightGardens(moonflowers, mothRig, nightGardenBeds(layouts),
    instances.objects.filter(mesh => mesh.userData.assetId === moonflowerPlanter))
  if (nightGardens) instances.group.add(nightGardens.group)
  const sweeperRig = library.get(sweeperAsset)?.[0]?.rig
  const sweepers = sweeperRig && makeSweepers(sweeperRig, sweeperRoutes, siteMountHeight)
  if (sweepers) instances.group.add(sweepers.group)
  const skiffRig = library.get(harborSkiff)?.[0]?.ambient
  const skiffs = skiffRig && makeHarborSkiffs(skiffRig, harborSkiffRoutes(layouts))
  skiffs?.update(motion.value)
  const harborTransfers = skiffs && makeHarborTransfers(layouts, skiffs.frames, instances.objects, library)
  if (harborTransfers) instances.group.add(harborTransfers.group)
  const objects = [...instances.objects, ...woodland?.objects ?? [], ...generated?.objects ?? [], ...dispatch?.objects ?? [], ...coverage?.objects ?? []]
  const surfaces = new Set(objects.flatMap(mesh => [mesh.material].flat().flatMap(material =>
    typeof material.userData.lumaSurface === 'string' ? [material.userData.lumaSurface] : [])))
  return { ...instances, objects, instances: parts.length + scenery.length + (generated?.status.count ?? 0), woodland, generated, ambient, lighting, turnaround, receiving, dispatch, atlas, formationTable, coverage, beams,
    highlightPart(id: string | undefined) { instances.highlightPart(id); woodland?.select(id); generated?.select(id) },
    stationIds: sampling.flatMap(activity => activity.stationIds),
    showSamples(samples: readonly SurveySample[], animate: boolean) {
      let changed = false
      for (const activity of sampling) if (activity.showSamples(samples, animate)) changed = true
      return changed
    },
    get samplingStats() {
      return sampling.reduce((stats, activity) => {
        const { active, recorded } = activity.samplingStats
        return { active: stats.active + active, recorded: stats.recorded + recorded }
      }, { active: 0, recorded: 0 })
    }, pollinators, seabirds, hares, finches, herons, shoals, seals, skiffs, sweepers, cableways, nightGardens, renewables, microgrid, surveyUplink, tideSamplers, nurseryRills, airfieldWind, chimes, skyLifts, tideFerries, packingLines, forumShade, harborTransfers,
    windFinishes: finishes.windFinishes, waterFinishes: finishes.waterFinishes, basinFinishes: finishes.basinFinishes,
    wetFinishes: finishes.wetFinishes, surfaces: [...surfaces].sort(),
    dispose() { ambient?.dispose(); beams?.dispose(); turnaround?.dispose(); receiving?.dispose(); dispatch?.dispose(); atlas?.dispose(); formationTable?.dispose(); coverage?.dispose(); microgrid?.dispose(); surveyUplink?.dispose(); instances.dispose(); woodland?.dispose(); generated?.dispose(); finishes.dispose(); pollinators?.dispose(); seabirds?.dispose(); hares?.dispose(); finches?.dispose(); herons?.dispose(); shoals?.dispose(); seals?.dispose(); skiffs?.dispose(); sweepers?.dispose(); cableways?.dispose(); nightGardens?.dispose(); nurseryRills?.dispose(); airfieldWind?.dispose(); chimes?.dispose(); skyLifts?.dispose(); tideFerries?.dispose(); packingLines?.dispose(); forumShade?.dispose(); harborTransfers?.dispose() } }
}

function makeSamplingActivity(stationIds: string[], meshes: InstancedMesh[]) {
  const slots = new Map(stationIds.map((id, slot) => [id, slot]))
  const rotors = meshes.filter(mesh => mesh.userData.surveyRotor)
  const lamps = meshes.filter(mesh => mesh.userData.surveyLamp)
  const pivot = rotors[0]?.userData.surveyRotor as Vector3 | undefined
  const state = new Map<string, { progress: number; animate: boolean; base: Matrix4 }>()
  const offset = new Matrix4(), inverse = new Matrix4(), turn = new Matrix4(), instance = new Matrix4()
  if (pivot) { offset.makeTranslation(pivot.x, pivot.y, pivot.z); inverse.makeTranslation(-pivot.x, -pivot.y, -pivot.z) }
  const idle = new Color('#ffffff'), activeLamp = new Color('#ffc475'), recorded = new Color('#70efbe')
  function apply(slot: number, base: Matrix4, progress: number, animate: boolean) {
    const smooth = progress * progress * (3 - 2 * progress)
    const angle = progress > 0 && progress < 1 && animate ? -smooth * Math.PI * 2 : 0
    if (rotors.length) {
      turn.makeRotationY(angle).premultiply(offset).multiply(inverse)
      instance.multiplyMatrices(base, turn)
      for (const mesh of rotors) { mesh.setMatrixAt(slot, instance); mesh.instanceMatrix.needsUpdate = true }
    }
    const color = progress === 1 ? recorded : progress >= 0 ? activeLamp : idle
    for (const mesh of lamps) { mesh.setColorAt(slot, color); mesh.instanceColor!.needsUpdate = true }
  }
  return {
    stationIds,
    get samplingStats() {
      return { active: [...state.values()].filter(sample => sample.progress < 1).length,
        recorded: [...state.values()].filter(sample => sample.progress === 1).length }
    },
    showSamples(samples: readonly SurveySample[], animate: boolean) {
      if (!slots.size || !samples.length && !state.size) return false
      const activeIds = new Set(samples.map(sample => sample.id))
      let changed = false
      for (const [id, previous] of state) {
        if (activeIds.has(id)) continue
        apply(slots.get(id)!, previous.base, -1, false)
        state.delete(id)
        changed = true
      }
      for (const { id, progress } of samples) {
        const slot = slots.get(id), previous = state.get(id)
        if (slot === undefined || previous?.progress === progress && previous.animate === animate) continue
        const base = previous?.base ?? new Matrix4()
        if (!previous) rotors[0]?.getMatrixAt(slot, base)
        apply(slot, base, progress, animate)
        state.set(id, { progress, animate, base })
        changed = true
      }
      return changed
    },
  }
}

export function makeGardenInstances(garden: readonly (GardenPart | GreenbeltPart)[], library: PlaceLibrary) {
  const wind = { value: 0 }
  const finishes = makeEnvironmentFinishes(wind)
  const parts = garden.map(({ asset, owner, position, elevation = 0, ...size }) => ({
    ...size, asset, owner, x: position.x, z: position.z, y: position.floor * 7 + elevation,
  }))
  const instances = makeAssetInstances(parts, library, finishes.map)
  for (const owner of new Set(parts.map(part => part.owner))) instances.transform(owner, { x: 0, z: 0, floor: 0 })
  for (const mesh of instances.objects) mesh.frustumCulled = true
  instances.computeBounds()
  return {
    group: instances.group,
    instances: instances.instances,
    windFinishes: finishes.windFinishes,
    tick(seconds: number) { wind.value += seconds },
    dispose() { instances.dispose(); finishes.dispose() },
  }
}

function makeAssetInstances(parts: Part[], library: PlaceLibrary, finish = (material: Template['material']) => material) {
  type Slot = { mesh: InstancedMesh; slot: number; baseColor?: Color }
  const group = new Group(); const objects: InstancedMesh[] = []; const bindings = new Map<string, (Slot & { part: Part; template: Template })[]>()
  const editableSlots = new Map<string, Slot[]>()
  const batches = new Map<PlaceModelId, Part[]>()
  const color = new Color(), white = new Color('#ffffff'), selection = new Color('#ffe4a5')
  for (const part of parts) { const batch = batches.get(part.asset) ?? []; batch.push(part); batches.set(part.asset, batch) }
  for (const [asset, batch] of batches) for (const template of library.get(asset) ?? []) {
    if (template.dispatchPivots || template.flightAtlas || template.formationDisplay || template.coveragePivots) continue
    const mesh = new InstancedMesh(template.geometry, finish(template.material), batch.length); mesh.userData.assetId = asset; mesh.userData.placeOwners = batch.map(part => part.owner); group.add(mesh); objects.push(mesh); mesh.frustumCulled = false
    mesh.userData.surveyRotor = template.surveyRotor
    mesh.userData.surveyLamp = template.surveyLamp
    mesh.userData.turnaroundSignal = template.turnaroundSignal
    mesh.userData.renewableJoint = template.renewableJoint
    mesh.userData.editableIds = batch.map(part => part.editableId)
    const material = Array.isArray(template.material) ? undefined : template.material
    const materialName = material?.name.replace(/\.\d{3}$/, '')
    const sourceColor = material && 'color' in material && material.color instanceof Color ? material.color : undefined
    const paintColors = new Map<FacadeFinish, Color | undefined>()
    batch.forEach((part, slot) => {
      if (sourceColor && materialName && part.facadeFinish) {
        if (!paintColors.has(part.facadeFinish)) {
          const coat = facadeFinishColor(part.facadeFinish, materialName)
          const paint = coat ? new Color(coat) : undefined
          if (paint) {
            // The instance colour multiplies the material's linear base colour.
            paint.r /= sourceColor.r || 1
            paint.g /= sourceColor.g || 1
            paint.b /= sourceColor.b || 1
          }
          paintColors.set(part.facadeFinish, paint)
        }
      }
      const enamel = part.enamel?.material === materialName ? part.enamel?.color : undefined
      const baseColor = enamel ? new Color(enamel) : part.facadeFinish && paintColors.get(part.facadeFinish)
      if (baseColor) mesh.setColorAt(slot, baseColor)
      const list = bindings.get(part.owner) ?? []
      list.push({ mesh, slot, part, template, baseColor })
      bindings.set(part.owner, list)
      if (part.editableId) {
        const slots = editableSlots.get(part.editableId) ?? []
        slots.push({ mesh, slot, baseColor })
        editableSlots.set(part.editableId, slots)
      }
    })
  }
  const positions = new Map<string, { x: number; z: number; floor: number }>(); const hidden = new Set<string>()
  const matrix = new Matrix4(); const rotation = new Matrix4()
  let highlighted: string | undefined
  function tintSlot({ mesh, slot, baseColor }: Slot, tint: Color) {
    mesh.setColorAt(slot, baseColor ? color.copy(baseColor).multiply(tint) : tint)
    mesh.instanceColor!.needsUpdate = true
  }
  function colorEditable(id: string | undefined, tint: Color) {
    for (const slot of editableSlots.get(id ?? '') ?? []) {
      if (slot.mesh.userData.surveyLamp || slot.mesh.userData.turnaroundSignal) continue
      tintSlot(slot, tint)
    }
  }
  return { group, objects, instances: parts.length,
    highlightPart(id: string | undefined) {
      if (id === highlighted) return
      colorEditable(highlighted, white)
      colorEditable(id, selection)
      highlighted = id
    },
    transform(id: string, position: { x: number; z: number; floor: number }) {
      positions.set(id, position)
      for (const { mesh, slot, part, template } of bindings.get(id) ?? []) {
        const width = part.depth === undefined ? part.width : part.width / template.width
        const depth = part.depth === undefined ? part.width : part.depth / template.depth
        matrix.makeScale(width, part.height / Math.max(.001, template.height), depth); rotation.makeRotationY(part.rotation); matrix.premultiply(rotation); matrix.setPosition(position.x + part.x, position.floor * 7 + (part.y ?? 0) + siteMountHeight, position.z + part.z); if (hidden.has(id)) matrix.makeScale(0, 0, 0); mesh.setMatrixAt(slot, matrix); mesh.instanceMatrix.needsUpdate = true
      }
    },
    visible(id: string, value: boolean) { if (value) hidden.delete(id); else hidden.add(id); const position = positions.get(id); if (position) this.transform(id, position) },
    tint(id: string, color: Color) { for (const slot of bindings.get(id) ?? []) tintSlot(slot, color) },
    computeBounds() { for (const mesh of objects) mesh.computeBoundingSphere() },
    dispose() { for (const mesh of objects) mesh.dispose() },
  }
}
