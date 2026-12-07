import { vegetationOverview } from '../shared/luma-woodland.js'
import { generatedSiteGeometryKey } from './generated-world-models.js'
import { generatedPlacementHeight } from './generated-terrain-layout.js'
import { roomFloorSurface,roomObjectHalfWidth } from '../shared/generated-room.js'
import { quarterTurnAxes } from '../shared/generated-route.js'
import { emptyWorldReadings } from '../shared/world-readings.js'
import type { WorldReadingsStore } from './world-readings-store.js'
import { greenbeltOverviewFiles } from '../shared/luma-greenbelt.js'
import type { GreenbeltOverviewAsset } from '../shared/luma-greenbelt.js'
import { campusLayout, landscapeLayout, makeLandscape } from './organization-landscape.js'
import type { Landscape } from './organization-landscape.js'
import { loadPlaceLibrary, makeGardenInstances, makePlaceInstances, makeSiteInstances, requiredPlaceAssets, retainPlaceLibrary } from './organization-place-models.js'
import { isMeadowBed, meadowButterfly } from './luma-meadow.js'
import { coastalTern, usesCoastalFlock } from './luma-coastal-flock.js'
import { alderHeron, heronShelf } from './luma-alder-herons.js'
import { alderMinnow, alderShoalPool } from './luma-alder-shoal.js'
import { hareRefuge, meadowHare } from './luma-meadow-hares.js'
import { transferCassette, transferGantry } from './luma-harbor-transfer.js'
import { harborDock, harborSkiff } from './luma-harbor-skiffs.js'
import { sweeperAsset, sweeperCourt, sweeperDock } from './luma-sweeper-court.js'
import { harborSeal, sealLedge } from './luma-harbor-seals.js'
import { alderCabin, alderCableway } from './luma-alder-cableway.js'
import { packingInlet, packingTray } from '../shared/luma-orchard-packing.js'
import { moonflowerPlanter, silkMoth } from './luma-night-garden.js'
import type { PlaceLibrary } from './organization-place-models.js'
import { fitOrganizationCamera, nodePosition, organizationBounds, organizationDetailSelection, placeOrganizationLabel } from './organization-map-layout.js'
export { nodePosition } from './organization-map-layout.js'
import { makeStationModels, stationFurniture } from './agent-station-models.js'
import { organizationSceneKey } from './organization-scene-key.js'
import { useEffect, useMemo, useRef, useState } from 'react'
import { Box3, BoxGeometry, BufferGeometry, Float32BufferAttribute, LineBasicMaterial, LineLoop, LineSegments, Mesh, Object3D, CanvasTexture, Color, CylinderGeometry, DirectionalLight, GridHelper, HemisphereLight, InstancedMesh, Matrix4, MeshBasicMaterial, MeshStandardMaterial, PerspectiveCamera, Plane, Raycaster, RingGeometry, Scene, Sprite, SpriteMaterial, Vector2, Vector3, WebGLRenderer, ACESFilmicToneMapping, SRGBColorSpace } from 'three'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'
import type { SiteLayout, SocietyNode } from '../shared/society.js'
import type { SiteKitAsset } from '../shared/luma-site-kit.js'
import { siteWaterCuts, siteLayoutBounds, siteWalkwayBounds } from './luma-site-layout.js'
import { keepWalkwaysClear } from './luma-grounds.js'
import { isChannelWater } from './luma-environment-finishes.js'
import { practicalLightStrength } from './luma-site-lighting.js'
import type { WorldHandoff } from '../shared/world-work.js'
import { fieldOperationsSize, isLumaFacade, lumaRoomForPlace, surveyHubSize } from '../shared/luma-assets.js'
import { configuredFacade, isArchitectureModuleMesh, isModularFacade } from '../shared/luma-architecture-kit.js'
import { isLumaCharacter } from '../shared/character-assets.js'
import type { CharacterAppearance } from '../shared/character-assets.js'
import { makeLumaCourier } from './luma-courier.js'
import { makeLumaRover } from './luma-rover.js'
import { loadFreightModels } from './luma-freight-models.js'
import type { CampusFreightView, FreightFrame } from './luma-campus-freight.js'
import { makeLumaRoomWork } from './luma-room-work.js'
import { loadSurveyFleet, makeSurveySignals, surveyFleetCapacities } from './luma-survey-fleet.js'
import type { SurveyFlight } from './luma-survey-fleet.js'
import { furnishingsOnFloor } from '../shared/society.js'
import { loadWeatherStations } from './luma-weather-station.js'
import { defaultFlightConditions, flightConditions } from './luma-flight-weather.js'
import type { FlightWind } from './luma-flight-weather.js'
import { loadCampusTrams } from './luma-tram.js'
import { tramStationSize } from './luma-tram-route.js'
import { fieldOutpostSize } from './luma-flight-yard.js'
import { loadFieldBeacons } from './luma-field-beacon.js'
import { loadSurveyDockLights } from './luma-survey-docks.js'
import { advanceCampusLighting, campusShadowFrame, makeCampusLighting } from './luma-campus-lighting.js'
import { campusLightingLabels } from '../shared/luma-lighting.js'
import type { CampusLighting } from '../shared/luma-lighting.js'
import { campusWeatherLabels } from '../shared/luma-weather.js'
import type { CampusWeather } from '../shared/luma-weather.js'
import { makeCampusRain } from './luma-campus-rain.js'
import type { CampusTramController } from './CampusTram.js'
import { rillLiftSeconds } from '../shared/luma-nursery-rill.js'
import type { OutdoorPlacement } from '../shared/luma-site-presets.js'
import type { PedestrianRoute } from '../shared/luma-pedestrian-route.js'
import { pedestrianFerryAt, pedestrianLiftAt, samplePedestrianRoute } from '../shared/luma-pedestrian-route.js'
import { makeWalkwayPreview } from './luma-walkway-preview.js'
import type { WalkwayPreview } from './luma-walkway-preview.js'
import { walkCameraFrame, walkEyeHeight } from './luma-walk-camera.js'
import { makeWorldWalkSpace, moveWorldWalk, sameWalkDisplayAction, turnWorldWalk, walkSpawn, worldWalkFov, worldWalkGroundHeight, worldWalkLook } from './world-walk.js'
import type { WalkSpace, WalkTarget, WorldWalk } from './world-walk.js'
import type { MotionValues } from '../shared/world-motion.js'
import { readoutControlAt } from '../shared/artifact-readout.js'
import type { ArtifactReadout } from '../shared/artifact-readout.js'
import type { ArtifactDisplayAction } from '../shared/world-artifact.js'
import { formationCameraFrame } from './luma-formation-camera.js'
import type { FormationView } from './luma-formation-camera.js'
import { formationTableAsset } from './luma-formation-table.js'
import { coverageFields } from './luma-coverage-grid.js'
import { isMicrogridAsset, microgridConsole, microgridFlywheel } from './luma-microgrid.js'
import { surveyUplinkAsset } from './luma-survey-uplink.js'
import { makeWindwardChimeAudio, windwardChimes } from './luma-windward-chimes.js'
import { finchBirdbath, gardenFinch } from './luma-garden-finches.js'

const noContents: ReadonlyMap<string, SocietyNode[]> = new Map()
const noSites: readonly SiteLayout[] = []
const maxDetailedHabitats = 12
type RoomEditor = { selection?: string; placing: boolean; select: (id: string) => void; place: (x: number, z: number) => void }
type SiteEditor = RoomEditor & { floor: number; footprint?: { x: number; z: number; width: number; depth: number };
  placementGuide?: (x: number, z: number) => OutdoorPlacement; followTerrain?:boolean }
const colors: Record<SocietyNode['kind'], string> = { community: '#6fc7be', company: '#7fa6ed', department: '#a49ae5', council: '#e3bd71', team: '#79cfa1', office: '#9bb8c8', agent: '#b8dcd2' }
export function OrganizationMap({ nodes, scopeId, scopeRoom, selected, editing, statuses, heights, links, interior = false, landscape = 'city', contents = noContents, onSelect, onEnter, onMove, onExplore, onInspectArtifact, onActivateDisplay, constructionFrame, handoffs, surveyFlight, tram, freight, roomEditor, siteEditor, siteLayouts = noSites, linkedMotion, readings, grounds, previewObscuresMap = false, sceneTools = true, pedestrian, formationView, worldWalk, focusRequest, coverageFocus, startingWeather = 'clear', startingLighting = 'daylight', wind = flightConditions[defaultFlightConditions].wind }: {
  scopeRoom?: SocietyNode
  handoffs?: readonly WorldHandoff[]
  surveyFlight?: SurveyFlight
  tram?: CampusTramController
  freight?: CampusFreightView
  grounds?: ReturnType<typeof campusLayout>
  wind?: FlightWind
  previewObscuresMap?: boolean
  sceneTools?: boolean
  pedestrian?: WalkwayPreview
  formationView?: FormationView
  worldWalk?: WorldWalk
  focusRequest?: { id: string }
  coverageFocus?: { id: string }
  onInspectArtifact?: (location:{floor:number;id:string})=>void
  onActivateDisplay?: (location:{floor:number;id:string},action:ArtifactDisplayAction)=>void
  startingWeather?: CampusWeather
  startingLighting?: CampusLighting
  roomEditor?: RoomEditor
  siteEditor?: SiteEditor
  siteLayouts?: readonly SiteLayout[]
  linkedMotion?:ReadonlyMap<string,MotionValues>
  readings?:WorldReadingsStore
  constructionFrame?: string; onExplore?: () => void; interior?: boolean; landscape?: Landscape; contents?: ReadonlyMap<string, SocietyNode[]>; scopeId?: string; heights: Map<string, number>; links: { from: string; to: string; kind: string }[]; nodes: SocietyNode[]; selected?: string; editing: boolean; statuses: Map<string, string>; onSelect: (id: string) => void; onEnter: (id: string) => void;
  onMove: (id: string, position: NonNullable<SocietyNode['position']>) => void
}) {
  const host = useRef<HTMLDivElement>(null)
  const runtime = useRef<{ renderer: WebGLRenderer; camera: PerspectiveCamera; controls: OrbitControls; generation: string } | undefined>(undefined)
  const navigation = useRef<{ fit: () => void; focus: () => void; focusTable: () => void;
    focusCoverage: (id: string) => void; focusMicrogrid: () => void; focusUplink: () => void; focusSweepCourt: () => void; focusChimes: () => void; focusBirdbath: () => void } | undefined>(undefined)
  const visuals = useRef<(() => void) | undefined>(undefined)
  const refreshSite = useRef<(() => void) | undefined>(undefined)
  const dispatchHandoffs = useRef<((routes: readonly WorldHandoff[]) => void) | undefined>(undefined)
  const observedHandoffs = useRef(handoffs)
  const framedConstruction = useRef<string | undefined>(undefined)
  const constructionFrames = useRef(0)
  const lastSelection = useRef<string | undefined>(undefined)
  const views = useRef(new Map<string, { position: Vector3; target: Vector3 }>())
  const sceneBuilds = useRef(0)
  const [problem, setProblem] = useState('')
  const [loadedPlaces, setLoadedPlaces] = useState<{ key: string; library: PlaceLibrary }>()
  const [assetError, setAssetError] = useState('')
  const [lightingChoice, setLightingChoice] = useState<{ scope?: string; mode: CampusLighting }>()
  const lightMode = lightingChoice && lightingChoice.scope === scopeId ? lightingChoice.mode : startingLighting
  const [weatherChoice, setWeatherChoice] = useState<{ scope?: string; mode: CampusWeather }>()
  const [chimeSound, setChimeSound] = useState<'off' | 'loading' | 'on' | 'error'>('off')
  const chimeAudio = useRef<ReturnType<typeof makeWindwardChimeAudio> | undefined>(undefined)
  useEffect(() => {
    const visibility = () => { if (document.hidden) chimeAudio.current?.listen(false) }
    document.addEventListener('visibilitychange', visibility)
    return () => {
      document.removeEventListener('visibilitychange', visibility)
      chimeAudio.current?.dispose()
      chimeAudio.current = undefined
    }
  }, [])
  async function toggleChimeSound() {
    if (chimeAudio.current) {
      chimeAudio.current.dispose()
      chimeAudio.current = undefined
      setChimeSound('off')
      return
    }
    let audio: ReturnType<typeof makeWindwardChimeAudio>
    try { audio = makeWindwardChimeAudio() }
    catch { setChimeSound('error'); return }
    chimeAudio.current = audio
    setChimeSound('loading')
    try {
      await audio.ready
      if (chimeAudio.current === audio) setChimeSound('on')
    } catch {
      if (chimeAudio.current === audio) {
        audio.dispose()
        chimeAudio.current = undefined
        setChimeSound('error')
      }
    }
  }
  const weatherMode = weatherChoice && weatherChoice.scope === scopeId ? weatherChoice.mode : startingWeather
  const liveWeatherMode = useRef(weatherMode)
  liveWeatherMode.current = weatherMode
  const lightingTime = useRef({ phase: advanceCampusLighting(0, lightMode, 0, true), mode: lightMode })
  lightingTime.current.mode = lightMode
  const outdoorLighting = !interior && landscape !== 'bare'
  const siteAssets = useMemo(() => [...new Set(siteLayouts.flatMap(layout => layout.items.map(item => item.asset)))].sort().join('|'), [siteLayouts])
  const siteKey = useMemo(()=>generatedSiteGeometryKey(siteLayouts,siteEditor?.floor),[siteEditor?.floor,siteLayouts])
  const waterCuts = useMemo(() => siteWaterCuts(siteLayouts), [siteLayouts])
  const waterKey = JSON.stringify(waterCuts)
  const walkPreview = useRef(pedestrian); walkPreview.current = pedestrian
  const formationPreview = useRef(formationView); formationPreview.current = formationView
  const freeWalk = useRef(worldWalk); freeWalk.current = worldWalk
  useEffect(() => { if (problem) worldWalk?.unavailable() }, [problem,worldWalk])
  const liveSite = useRef({ key:siteKey,layouts:siteLayouts,linkedMotion })
  liveSite.current = { key:siteKey,layouts:siteLayouts,linkedMotion }
  const plantedGreenbelt = nodes.some(node => !node.position?.floor) || siteLayouts.some(layout => layout.floor === 0 && layout.items.length)
  const greenbelt = !interior && landscape === 'garden' && nodes.length <= 256 &&
    (plantedGreenbelt || siteLayouts.some(layout => layout.floor === 0 && layout.generated?.length))
  const hasPlaces = nodes.length > 0 || !!scopeRoom || !!siteAssets || siteLayouts.some(layout=>layout.generated?.length)
  const sceneKey = useMemo(() => organizationSceneKey(nodes, heights, contents, links, { scopeId, interior, landscape }) +
    (scopeRoom ? organizationSceneKey([scopeRoom], heights, contents, [], { scopeId, interior, landscape }) : ''),
  [nodes, heights, contents, links, scopeId, scopeRoom, interior, landscape])
  const architecture = useMemo(() => {
    const habitatIds = new Set(interior ? nodes.filter(node => node.kind !== 'agent' && (lumaRoomForPlace(node.appearance) || furnishingsOnFloor(node))).map(node => node.id) : [])
    const distant = nodes.length > 256 || habitatIds.size > maxDetailedHabitats
    const campus = interior ? undefined : siteEditor ? campusLayout(nodes, landscape, waterCuts) : grounds ?? campusLayout(nodes, landscape, waterCuts)
    const ids = requiredPlaceAssets(nodes, heights, contents, distant, interior, landscape)
    if (scopeRoom) for (const id of requiredPlaceAssets([scopeRoom], heights, contents, false, true)) ids.add(id)
    for (const part of campus?.garden ?? []) ids.add(part.asset)
    if (!interior && siteAssets) for (const asset of siteAssets.split('|')) {
      ids.add(asset as SiteKitAsset)
      const overview = vegetationOverview(asset)
      if (overview) ids.add(overview)
      if (isMeadowBed(asset)) ids.add(meadowButterfly)
      if (usesCoastalFlock(asset)) ids.add(coastalTern)
      if (asset === hareRefuge) ids.add(meadowHare)
      if (asset === finchBirdbath) ids.add(gardenFinch)
      if (asset === heronShelf) ids.add(alderHeron)
      if (asset === alderShoalPool) ids.add(alderMinnow)
      if (asset === harborDock) ids.add(harborSkiff)
      if (asset === sweeperDock) ids.add(sweeperAsset)
      if (asset === transferGantry) ids.add(transferCassette)
      if (asset === sealLedge) ids.add(harborSeal)
      if (asset === alderCableway) ids.add(alderCabin)
      if (asset === moonflowerPlanter) ids.add(silkMoth)
      if (asset === packingInlet) ids.add(packingTray)
    }
    if (greenbelt && plantedGreenbelt) for (const id of Object.keys(greenbeltOverviewFiles) as GreenbeltOverviewAsset[]) ids.add(id)
    const roomFloor = scopeRoom?.position?.floor ?? 0
    if (nodes.some(node => node.kind === 'agent' && (!scopeRoom || (node.position?.floor ?? 0) !== roomFloor))) {
      for (const [id] of stationFurniture) ids.add(id)
    }
    return { distant, habitatIds, campus, ids, key: [...ids].sort().join('|') }
  }, [sceneKey, siteAssets, waterKey, !!siteEditor, greenbelt, plantedGreenbelt])
  const placeLibrary = loadedPlaces?.key === architecture.key ? loadedPlaces.library : undefined
  useEffect(() => {
    if (!hasPlaces) return
    const { key, ids } = architecture
    let active = true
    setAssetError('')
    void loadPlaceLibrary(ids).then(library => {
      if (active) setLoadedPlaces({ key, library })
    }, cause => {
      if (active) setAssetError('Architecture assets could not load: ' + (cause as Error).message)
    })
    return () => { active = false }
  }, [hasPlaces, architecture.key])
  useEffect(() => placeLibrary ? retainPlaceLibrary(placeLibrary) : undefined, [placeLibrary])
  const editingFurnishings = !!roomEditor
  const fleetCapacity = surveyFlight?.poses.length ?? 0
  const fleetLayout = surveyFleetCapacities(surveyFlight?.poses)
  const fleetKey = JSON.stringify(fleetLayout)
  const liveFlight = useRef(surveyFlight); liveFlight.current = surveyFlight
  const liveTram = useRef(tram); liveTram.current = tram
  const liveFreight = useRef(freight); liveFreight.current = freight
  const freightKey = freight?.key
  const tramKey = tram?.services.map(service => service.line.id).join('|')
  const liveWind = useRef(wind); liveWind.current = wind
  const obscured = useRef(previewObscuresMap); obscured.current = previewObscuresMap
  const state = useRef({ selected, editing, statuses, roomEditor, siteEditor }); state.current = { selected, editing, statuses, roomEditor, siteEditor }
  const callbacks = useRef({ onSelect, onEnter, onMove, onExplore, onInspectArtifact,onActivateDisplay })
  callbacks.current = { onSelect, onEnter, onMove, onExplore, onInspectArtifact,onActivateDisplay }
  // A single graphics context, camera and controller survive data, selection and status updates.
  useEffect(() => {
    const element = host.current; if (!element) return
    let renderer: WebGLRenderer
    try { renderer = new WebGLRenderer({ antialias: true, logarithmicDepthBuffer: true }) } catch { setProblem('3D is unavailable. Use the organization tree and inspector below.'); return }
    renderer.setPixelRatio(Math.min(devicePixelRatio, 2)); renderer.setClearColor('#b8cfd1'); renderer.toneMapping = ACESFilmicToneMapping; renderer.toneMappingExposure = 1; element.appendChild(renderer.domElement)
    renderer.shadowMap.enabled = true
    const camera = new PerspectiveCamera(45, 1, .1, 2000000)
    const controls = new OrbitControls(camera, renderer.domElement); controls.addEventListener('start', () => callbacks.current.onExplore?.()); controls.enableDamping = true; controls.maxPolarAngle = Math.PI * .47; controls.minDistance = 3; controls.maxDistance = 1000000
    runtime.current = { renderer, camera, controls, generation: crypto.randomUUID() }; setProblem('')
    const resize = () => { const w = element.clientWidth || 800; const h = element.clientHeight || 480; renderer.setSize(w, h); camera.aspect = w / h; camera.updateProjectionMatrix(); visuals.current?.() }
    const observer = new ResizeObserver(resize); observer.observe(element); resize()
    return () => { observer.disconnect(); controls.dispose(); renderer.dispose(); renderer.domElement.remove(); runtime.current = undefined }
  }, [])
  useEffect(() => {
    const element = host.current; const engine = runtime.current; if (!element || !engine) return
    const mapData = element.dataset
    const sceneStarted = performance.now(); const { renderer, camera, controls } = engine; sceneBuilds.current++
    const scene = new Scene()
    const lighting = outdoorLighting ? makeCampusLighting(scene, Math.min(2048, renderer.capabilities.maxTextureSize)) : undefined
    const rain = lighting ? makeCampusRain(scene, liveWeatherMode.current) : undefined
    if (!lighting) {
      scene.add(new HemisphereLight('#e7fcff', '#566345', 1.8))
      const sun = new DirectionalLight('#fff2db', 2.3)
      sun.position.set(25, 60, 35)
      scene.add(sun)
    }
    function addScenery(group: Object3D, casts: boolean) {
      if (lighting) group.traverse(object => {
        if (!(object instanceof Mesh)) return
        const materials = [object.material].flat()
        const water = materials.some(material=>material.userData.generatedWater)
        if (!water && materials.some(material=>material.transparent)) return
        object.receiveShadow = true
        object.castShadow = casts && !water && !object.userData.distanceFoliage && !materials.some(material=>isChannelWater(material.name))
      })
      scene.add(group)
    }
    const scopeKey = scopeId ?? nodes[0]?.parentId ?? 'empty'
    const [roomCos,roomSin] = quarterTurnAxes[scopeRoom?.appearance?.rotation??0]
    const { distant: farPlaces, habitatIds, campus } = architecture
    function currentSiteBounds() {
      if (interior) return []
      const bounds = siteLayoutBounds(liveSite.current.layouts)
      if (state.current.siteEditor && !nodes.length && !bounds.length) {
        return [{ floor: state.current.siteEditor.floor, x: 0, z: 0, width: 26, depth: 26 }]
      }
      return bounds
    }
    let siteBounds = currentSiteBounds()
    const outdoorBounds = () => [...siteBounds, ...(campus ? [...campus.aprons, ...campus.weatherStations, ...campus.tramLines.map(line => line.track)] : [])]
    let cameraBookmark: { position: Vector3; target: Vector3; fov: number } | undefined
    let pendingFocus: (() => void) | undefined
    const fit = () => {
      if (cameraBookmark) return
      const view = fitOrganizationCamera(nodes, heights, camera.aspect, scopeRoom, outdoorBounds())
      controls.target.fromArray(view.target); camera.position.fromArray(view.position); controls.update()
    }
    function frameWalk(route: PedestrianRoute) {
      let minX = Infinity, maxX = -Infinity, minZ = Infinity, maxZ = -Infinity, minY = Infinity, maxY = -Infinity
      for (const point of route.points) {
        minX = Math.min(minX,point.x); maxX = Math.max(maxX,point.x)
        minZ = Math.min(minZ,point.z); maxZ = Math.max(maxZ,point.z)
        minY = Math.min(minY,point.y); maxY = Math.max(maxY,point.y)
      }
      const frame = fitOrganizationCamera([],heights,camera.aspect,undefined,[...new Set([Math.floor(minY / 7), Math.floor(maxY / 7)])].map(floor => ({ floor,
        x: (minX + maxX) / 2, z: (minZ + maxZ) / 2, width: maxX - minX + 4.5, depth: maxZ - minZ + 4.5 })))
      controls.target.fromArray(frame.target)
      camera.position.fromArray(frame.position)
      controls.update()
    }
    const pedestrianModels = interior ? undefined : makeWalkwayPreview(scene,frameWalk)
    const walkTarget = new Vector3(), walkShift = new Vector3()
    let followingWalk: WalkwayPreview | undefined
    let eyeMetres = -1
    let eyeRequest: WalkwayPreview | undefined
    let flightRequest: FormationView | undefined
    let formationHeading = 0
    const previewLook = new Vector3(), desiredPosition = new Vector3(), desiredLook = new Vector3()
    function restoreMapView() {
      if (!cameraBookmark) return
      camera.position.copy(cameraBookmark.position)
      controls.target.copy(cameraBookmark.target)
      camera.fov = cameraBookmark.fov
      camera.updateProjectionMatrix()
      cameraBookmark = undefined
      eyeRequest = undefined
      flightRequest = undefined
      controls.enabled = true
      controls.update()
      const focusAfterPreview = pendingFocus
      pendingFocus = undefined
      focusAfterPreview?.()
    }
    function followWalk(seconds: number, reduced: boolean) {
      const request = walkPreview.current, pose = pedestrianModels?.pose
      if (!pose || !request?.follow) { followingWalk = undefined; return }
      if (reduced) return
      walkTarget.set(pose.x,pose.y+1.04,pose.z)
      if (followingWalk !== request) {
        followingWalk = request
        controls.target.copy(walkTarget)
        camera.position.copy(walkTarget).add(walkShift.set(5.4,4.6,7.3))
      } else {
        walkShift.copy(walkTarget).sub(controls.target).multiplyScalar(1-Math.exp(-6*seconds))
        controls.target.add(walkShift)
        camera.position.add(walkShift)
      }
      controls.update()
    }
    fit(); const saved = views.current.get(scopeKey); if (saved) { camera.position.copy(saved.position); controls.target.copy(saved.target); controls.update() }
    const extent = Math.max(45, ...nodes.map((node, index) => { const p = nodePosition(node, index, nodes.length); return Math.max(Math.abs(p.x), Math.abs(p.z)) + 25 }))
    const grid = new GridHelper(Math.max(100, extent * 2.5), Math.min(100, Math.ceil(extent / 5)), '#294e56', '#1b343d'); grid.visible = !interior && landscape === 'bare'; scene.add(grid)
    const boxGeometry = new BoxGeometry(1, 1, 1); const agentGeometry = new CylinderGeometry(.8, 1.1, 1, 10)
    const material = new MeshStandardMaterial({ roughness: .55, metalness: .15 })
    const buildings = nodes.filter(node => node.kind !== 'agent'); const agents = nodes.filter(node => node.kind === 'agent'); const byId = new Map(nodes.map(node => [node.id, node]))
    const buildingMesh = new InstancedMesh(boxGeometry, material, Math.max(1, buildings.length)); buildingMesh.count = buildings.length
    const agentMesh = new InstancedMesh(agentGeometry, material, Math.max(1, agents.length)); agentMesh.count = agents.length
    scene.add(buildingMesh, agentMesh)
    buildingMesh.visible = false
    const places = placeLibrary ? makePlaceInstances(nodes, heights, contents, placeLibrary, farPlaces, interior, landscape) : undefined
    const modularBatches = places?.objects.filter(mesh => isArchitectureModuleMesh(mesh.userData.assetId)).length ?? 0
    const texturedFacades = placeLibrary ? [...placeLibrary].filter(([id, templates]) => (isLumaFacade(id) || isArchitectureModuleMesh(id)) &&
      templates.some(({ material }) => [material].flat().some(item => item instanceof MeshStandardMaterial && item.map))).length : 0
    if (places) addScenery(places.group, true)
    const roomStyle = lumaRoomForPlace(scopeRoom?.appearance)
    const roomWork = !editingFurnishings && placeLibrary && scopeRoom
      ? makeLumaRoomWork(scopeRoom, nodes.filter(node => node.kind === 'agent').length, placeLibrary) : undefined
    const furnishedRoom = placeLibrary && scopeRoom
      ? makePlaceInstances([scopeRoom], heights, contents, placeLibrary, false, true, landscape, roomWork?.riggedAssets) : undefined
    if (furnishedRoom && scopeRoom) {
      furnishedRoom.transform(scopeRoom.id, scopeRoom.position ?? { x: 0, z: 0, floor: 0 })
      furnishedRoom.computeBounds()
      scene.add(furnishedRoom.group)
    }
    if (roomWork) scene.add(roomWork.group)
    let visibleCampus = keepWalkwaysClear(campus, siteWalkwayBounds(liveSite.current.layouts))
    let surroundings = !interior ? makeLandscape(nodes, landscape, visibleCampus, siteBounds, waterCuts, { greenbelt, library: placeLibrary }) : undefined
    if (surroundings) addScenery(surroundings.group, false)
    lighting?.setHorizon(surroundings?.horizon)
    const makePlanting = () => placeLibrary && visibleCampus?.garden.length ? makeGardenInstances(visibleCampus.garden, placeLibrary) : undefined
    let planting = makePlanting()
    if (planting) addScenery(planting.group, true)
    let siteModels: ReturnType<typeof makeSiteInstances> | undefined
    const siteMotion = { value: 0 }
    let drawnSiteKey: string | undefined
    let nextReadingsFrame = 0
    function drawSite() {
      const { key,layouts,linkedMotion } = liveSite.current
      if (interior && !scopeRoom) return
      if (drawnSiteKey === key) {
        siteModels?.generated?.updateArtifacts(layouts,linkedMotion)
        return
      }
      drawnSiteKey = key
      nextReadingsFrame=0
      readings?.publish(emptyWorldReadings)
      const generatedPlayback = siteModels?.generated?.playback
      if (siteModels) {
        scene.remove(siteModels.group)
        if (siteModels.pollinators) scene.remove(siteModels.pollinators.group)
        if (siteModels.seabirds) scene.remove(siteModels.seabirds.group)
        if (siteModels.skiffs) scene.remove(siteModels.skiffs.group)
        siteModels.dispose()
      }
      siteModels = layouts.some(layout => layout.items.length || layout.generated?.length)
        ? makeSiteInstances(layouts,placeLibrary??new Map(),state.current.siteEditor?.floor,siteMotion,rain?.wetness,linkedMotion,
          {playback:generatedPlayback,mountHeight:interior ? roomFloorSurface : undefined}) : undefined
      if (siteModels) {
        siteModels.highlightPart(state.current.siteEditor?.selection)
        siteModels.woodland?.update(camera, renderer.domElement.clientHeight)
        siteModels.hares?.tick(siteMotion.value, camera.position)
        siteModels.finches?.tick(siteMotion.value, camera.position)
        siteModels.herons?.tick(siteMotion.value, camera.position)
        siteModels.shoals?.tick(siteMotion.value, camera.position, siteModels.herons?.activeStrikes)
        siteModels.seals?.tick(siteMotion.value, camera.position)
        siteModels.cableways?.tick(siteMotion.value, camera.position)
        const surveyYards = [...campus?.flightYards.values() ?? []].map(yard => yard.pads)
        siteModels.turnaround?.connect(surveyYards)
        siteModels.receiving?.connect(surveyYards)
        siteModels.dispatch?.connect(surveyYards)
        addScenery(siteModels.group, true)
        for (const marker of siteModels.atlas?.objects ?? []) marker.castShadow = false
        for (const glyph of siteModels.formationTable?.objects ?? []) glyph.castShadow = glyph.receiveShadow = false
        siteModels.shoals?.group.traverse(fish => { if (fish instanceof Mesh) fish.castShadow = false })
        if (siteModels.pollinators) scene.add(siteModels.pollinators.group)
        if (siteModels.seabirds) scene.add(siteModels.seabirds.group)
        if (siteModels.skiffs) scene.add(siteModels.skiffs.group)
      }
      if (interior) return
      const bounds = currentSiteBounds()
      const cleared = keepWalkwaysClear(campus, siteWalkwayBounds(layouts))
      const gardenChanged = visibleCampus?.garden.length !== cleared?.garden.length ||
        visibleCampus?.garden.some((part, index) => part !== cleared?.garden[index])
      if (gardenChanged) {
        visibleCampus = cleared
        if (planting) { scene.remove(planting.group); planting.dispose() }
        planting = makePlanting()
        if (planting) addScenery(planting.group, true)
      }
      if (gardenChanged || JSON.stringify(bounds) !== JSON.stringify(siteBounds)) {
        siteBounds = bounds
        if (surroundings) { scene.remove(surroundings.group); surroundings.dispose() }
        surroundings = makeLandscape(nodes, landscape, visibleCampus, siteBounds, waterCuts, { greenbelt, library: placeLibrary })
        addScenery(surroundings.group, false)
        lighting?.setHorizon(surroundings.horizon)
      }
      if (lighting) lighting.frame(campusShadowFrame(organizationBounds(nodes, heights, undefined, outdoorBounds()), nodes.length, siteModels?.instances ?? 0))
    }
    refreshSite.current = drawSite
    drawSite()
    let nearPlaces: ReturnType<typeof makePlaceInstances> | undefined
    let releaseNear: (() => void) | undefined
    let nearIds = new Set<string>()
    let nearSignature = ''
    let detailRequest = 0

    const buildingSlots = new Map(buildings.map((node, index) => [node.id, index])); const agentSlots = new Map(agents.map((node, index) => [node.id, index]))
    const stationFactory = makeStationModels(placeLibrary); let sceneClosed = false; void stationFactory.ready.catch(cause => { if (!sceneClosed) setAssetError('Character assets could not load: ' + (cause as Error).message) }); const stations = new Map<string, ReturnType<typeof stationFactory.create>>()
    const upperGrids: GridHelper[] = []
    for (const floor of new Set(nodes.map(node => node.position?.floor ?? 0))) if (floor > 0 && !interior) { const upper = new GridHelper(Math.max(70, extent * 2), 20, '#40636a', '#203c48'); upper.position.y = floor * 7 - .2; scene.add(upper); upperGrids.push(upper) }
    const deckGeometry = new BoxGeometry(1, 1, 1); const deckMaterial = new MeshStandardMaterial({ color: '#344c4c', roughness: .9 })
    if (interior) for (const floor of new Set(nodes.map(node => node.position?.floor ?? 0))) {
      const points = nodes.map((node, index) => ({ node, p: nodePosition(node, index, nodes.length) })).filter(item => item.p.floor === floor)
      if (furnishedRoom && scopeRoom?.position?.floor === floor && points.every(({ p }) => Math.max(Math.abs(p.x), Math.abs(p.z)) < 4.65)) continue
      const minX = Math.min(...points.map(item => item.p.x)) - 6, maxX = Math.max(...points.map(item => item.p.x)) + 6
      const minZ = Math.min(...points.map(item => item.p.z)) - 6, maxZ = Math.max(...points.map(item => item.p.z)) + 6
      const deck = new Mesh(deckGeometry, deckMaterial); deck.scale.set(maxX - minX, .25, maxZ - minZ); deck.position.set((minX + maxX) / 2, floor * 7 - .16, (minZ + maxZ) / 2); scene.add(deck)
    }
    const positions = new Map(nodes.map((node, index) => [node.id, nodePosition(node, index, nodes.length)]))
    const matrix = new Matrix4(); const color = new Color()
    function nodeHeight(node: SocietyNode) {
      if (node.kind === 'agent') return 3
      if (interior) return 3.2
      if (isModularFacade(node.appearance?.asset)) return configuredFacade(node.appearance.asset, node.appearance.facadeModules).height
      if (node.appearance?.asset === 'luma/tram-station') return tramStationSize.height
      if (node.appearance?.asset === 'luma/field-outpost') return fieldOutpostSize.height
      if (node.appearance?.asset === 'luma/field-operations') return fieldOperationsSize.height
      if (node.appearance?.asset === 'luma/survey-hub') return surveyHubSize.height
      return heights.get(node.id) ?? 7
    }
    function transform(node: SocietyNode) {
      places?.transform(node.id, positions.get(node.id)!); nearPlaces?.transform(node.id, positions.get(node.id)!)
      const p = positions.get(node.id)!; const agent = node.kind === 'agent'; const height = nodeHeight(node)
      matrix.makeScale(agent && stations.has(node.id) ? 0 : agent ? 1 : node.kind === 'community' ? 14 : 9, agent && stations.has(node.id) ? 0 : height, agent ? 1 : 8)
      matrix.setPosition(p.x, p.floor * 7 + height / 2, p.z)
      const mesh = agent ? agentMesh : buildingMesh; mesh.setMatrixAt((agent ? agentSlots : buildingSlots).get(node.id)!, matrix); mesh.instanceMatrix.needsUpdate = true
      if (!agent) lighting?.invalidate()
    }
    for (const node of nodes) transform(node)
    buildingMesh.computeBoundingSphere(); agentMesh.computeBoundingSphere(); places?.computeBounds()
    function disposeStation(id: string) { const station = stations.get(id)!; roomWork?.release(id); scene.remove(station.station); station.station.traverse(object => { if (object instanceof Mesh && !object.geometry.userData.sharedCharacterAsset && !object.geometry.userData.sharedPlaceAsset) object.geometry.dispose() }); station.lamp.material.dispose(); station.character.dispose(); stations.delete(id) }
    const floorFor = (p: NonNullable<SocietyNode['position']>) =>
      p.floor * 7 + ((furnishedRoom && p.floor === (scopeRoom?.position?.floor ?? 0) && Math.max(Math.abs(p.x), Math.abs(p.z)) < 4.65) ? roomFloorSurface : 0)
    const visualPosition = (id: string) => {
      const saved = positions.get(id)!
      const moving = roomWork?.has(id) && stations.get(id)?.station.position
      return moving ? { ...saved, x: moving.x, z: moving.z } : saved
    }
    const labels: { sprite: Sprite; canvas: HTMLCanvasElement; signature: string }[] = []
    function labelAt(index: number) {
      if (labels[index]) return labels[index]
      const canvas = document.createElement('canvas'); canvas.width = 512; canvas.height = 128
      const texture = new CanvasTexture(canvas); texture.colorSpace = SRGBColorSpace
      const sprite = new Sprite(new SpriteMaterial({ map: texture, depthTest: false, transparent: true, toneMapped: false })); sprite.visible = false; scene.add(sprite)
      const label = { sprite, canvas, signature: '' }; labels.push(label); return label
    }
    const linePositions: number[] = []; const lineColors: number[] = []
    const visibleLinks = links.filter(link => positions.has(link.from) && positions.has(link.to))
    for (const link of visibleLinks) {
      const from = positions.get(link.from)!, to = positions.get(link.to)!
      const shade = new Color(link.kind === 'governs' ? '#e3bd71' : link.kind === 'communicates' ? '#7ebdf0' : '#79cfa1')
      const sy = from.floor * 7 + nodeHeight(byId.get(link.from)!) + 2; const ty = to.floor * 7 + nodeHeight(byId.get(link.to)!) + 2
      for (let step = 0; step < 12; step++) for (const t of [step / 12, (step + 1) / 12]) { linePositions.push(from.x + (to.x - from.x) * t, sy + (ty - sy) * t + Math.sin(t * Math.PI) * 6, from.z + (to.z - from.z) * t); lineColors.push(shade.r, shade.g, shade.b) }
    }
    const edgeGeometry = new BufferGeometry(); edgeGeometry.setAttribute('position', new Float32BufferAttribute(linePositions, 3)); edgeGeometry.setAttribute('color', new Float32BufferAttribute(lineColors, 3))
    const edgeMaterial = new LineBasicMaterial({ vertexColors: true, transparent: true, opacity: .75 }); const edges = new LineSegments(edgeGeometry, edgeMaterial); edges.frustumCulled = false; scene.add(edges)
    function moveEdges(id: string) {
      const attribute = edgeGeometry.getAttribute('position') as Float32BufferAttribute
      for (const [index, link] of visibleLinks.entries()) if (link.from === id || link.to === id) {
        const from = visualPosition(link.from), to = visualPosition(link.to)
        const sy = from.floor * 7 + nodeHeight(byId.get(link.from)!) + 2, ty = to.floor * 7 + nodeHeight(byId.get(link.to)!) + 2
        let vertex = index * 24
        for (let step = 0; step < 12; step++) for (const t of [step / 12, (step + 1) / 12]) attribute.setXYZ(vertex++, from.x + (to.x - from.x) * t, sy + (ty - sy) * t + Math.sin(t * Math.PI) * 6, from.z + (to.z - from.z) * t)
        attribute.addUpdateRange(index * 72, 72); attribute.needsUpdate = true
      }
    }
    const focus = () => {
      if (cameraBookmark) { pendingFocus = focus; return }
      const node = byId.get(state.current.selected ?? '')
      if (!node) return
      const p = visualPosition(node.id), height = nodeHeight(node), floorY = p.floor * 7
      const apron = surroundings?.campus?.flightYards.get(node.id)?.apron
      const depot = surroundings?.campus?.roverStops.get(node.id)
      if (apron) {
        const x = (p.x + apron.x) / 2, z = (p.z + apron.z) / 2
        const distance = 26 * Math.max(1, .95 / camera.aspect)
        controls.target.set(x, floorY + 1.3, z)
        camera.position.set(x + distance * .46, floorY + distance * .65, z + distance * .74)
      } else if (depot) {
        const { x, z } = depot.position, c = Math.cos(depot.rotation), s = Math.sin(depot.rotation)
        const zoom = Math.max(1, .85 / camera.aspect)
        controls.target.set(x, floorY + .8, z)
        camera.position.set(x + (c * 3.25 + s * 4.9) * zoom, floorY + 3.4 * zoom, z + (-s * 3.25 + c * 4.9) * zoom)
      } else if (node.appearance?.asset === 'luma/tram-station') {
        const angle = (node.appearance.rotation ?? 0) * Math.PI / 2, c = Math.cos(angle), s = Math.sin(angle)
        const zoom = Math.max(1, 1.1 / camera.aspect)
        controls.target.set(p.x + .59 * c + .91 * s, floorY + 1.13, p.z - .59 * s + .91 * c)
        camera.position.set(p.x + (-4.92 * c + 5.6 * s) * zoom, floorY + 3.81 * zoom, p.z + (4.92 * s + 5.6 * c) * zoom)
      } else {
        controls.target.set(p.x, floorY + height / 2, p.z)
        if (node.kind === 'agent') camera.position.set(p.x + 4.5, floorY + 3.6, p.z + 7)
        else camera.position.set(p.x + height * 1.8 + 3, floorY + height * 1.8 + 4, p.z + height * 2.2 + 4)
      }
      controls.update()
    }
    const focusTable = () => {
      if (cameraBookmark) return
      const flightFloor = liveFlight.current?.docks?.[0]?.pad.floor
      for (const { floor, items } of liveSite.current.layouts) {
        if (flightFloor !== undefined && floor !== flightFloor) continue
        const table = items.find(item => item.asset === formationTableAsset)
        if (!table) continue
        const { x, z, rotation } = table
        const angle = rotation * Math.PI / 2, cos = Math.cos(angle), sin = Math.sin(angle)
        const zoom = Math.max(1, 1.38 / camera.aspect)
        controls.target.set(x, floor * 7 + .95, z)
        camera.position.set(x + (2.15 * cos + 4.5 * sin) * zoom, floor * 7 + .95 + 3.03 * zoom,
          z + (4.5 * cos - 2.15 * sin) * zoom)
        controls.update()
        return
      }
    }
    const focusCoverage = (id: string) => {
      if (cameraBookmark) { pendingFocus = () => focusCoverage(id); return }
      const field = coverageFields(liveSite.current.layouts).find(field => field.id === id)
      if (!field) return
      const { x, z, floor, rotation } = field
      const angle = rotation * Math.PI / 2, c = Math.cos(angle), s = Math.sin(angle)
      const zoom = Math.max(1, 1.15 / camera.aspect)
      controls.target.set(x, floor * 7 + 2.2, z)
      camera.position.set(x + (7.7 * c + 14.5 * s) * zoom, floor * 7 + 20 * zoom,
        z + (14.5 * c - 7.7 * s) * zoom)
      controls.update()
    }
    const focusMicrogrid = () => {
      if (cameraBookmark) return
      for (const { floor, items } of liveSite.current.layouts) {
        const console = items.find(item => item.asset === microgridConsole)
        const store = items.find(item => item.asset === microgridFlywheel && (!console ||
          Math.hypot(item.x - console.x, item.z - console.z) < 4))
        const fixture = console ?? store
        if (!fixture) continue
        const x = (fixture.x + (store?.x ?? fixture.x)) / 2
        const z = (fixture.z + (store?.z ?? fixture.z)) / 2
        const angle = fixture.rotation * Math.PI / 2, cos = Math.cos(angle), sin = Math.sin(angle)
        const zoom = Math.max(1, 1.25 / camera.aspect)
        controls.target.set(x, floor * 7 + .93, z)
        camera.position.set(x + (1.45 * cos + 4.7 * sin) * zoom, floor * 7 + .93 + 1.95 * zoom,
          z + (4.7 * cos - 1.45 * sin) * zoom)
        controls.update()
        return
      }
    }
    const focusUplink = () => {
      if (cameraBookmark) return
      const station = liveFlight.current?.uplink?.()?.station
      for (const { floor, items } of liveSite.current.layouts) {
        if (station && floor !== station.floor) continue
        const fixture = items.find(item => item.asset === surveyUplinkAsset && (!station || item.id === station.id))
        if (!fixture) continue
        const angle = fixture.rotation * Math.PI / 2, cos = Math.cos(angle), sin = Math.sin(angle)
        const zoom = Math.max(1, 1.24 / camera.aspect)
        controls.target.set(fixture.x, floor * 7 + 2.05, fixture.z)
        camera.position.set(fixture.x + (-4.7 * cos + 6.8 * sin) * zoom, floor * 7 + 2.05 + 3.15 * zoom,
          fixture.z + (6.8 * cos + 4.7 * sin) * zoom)
        controls.update()
        return
      }
    }
    const focusSweepCourt = () => {
      if (cameraBookmark) return
      for (const { floor, items } of liveSite.current.layouts) {
        const court = items.find(item => item.asset === sweeperCourt)
        if (!court) continue
        const angle = court.rotation * Math.PI / 2, cos = Math.cos(angle), sin = Math.sin(angle)
        const zoom = Math.max(1, 1.45 / camera.aspect)
        controls.target.set(court.x, floor * 7 + .42, court.z)
        camera.position.set(court.x + (6.1 * cos + 9.8 * sin) * zoom, floor * 7 + 8.8 * zoom,
          court.z + (9.8 * cos - 6.1 * sin) * zoom)
        controls.update()
        return
      }
    }
    const focusChimes = () => {
      if (cameraBookmark) return
      for (const { floor, items } of liveSite.current.layouts) {
        const harp = items.find(item => item.asset === windwardChimes)
        if (!harp) continue
        const angle = harp.rotation * Math.PI / 2, cos = Math.cos(angle), sin = Math.sin(angle)
        const zoom = Math.max(1, 1.25 / camera.aspect)
        controls.target.set(harp.x, floor * 7 + 1.4, harp.z)
        camera.position.set(harp.x + (.95 * cos + 5.9 * sin) * zoom, floor * 7 + 2.42 * zoom,
          harp.z + (5.9 * cos - .95 * sin) * zoom)
        controls.update()
        return
      }
    }
    const focusBirdbath = () => {
      if (cameraBookmark) return
      for (const { floor, items } of liveSite.current.layouts) {
        const bath = items.find(item => item.asset === finchBirdbath)
        if (!bath) continue
        const angle = bath.rotation * Math.PI / 2, cos = Math.cos(angle), sin = Math.sin(angle)
        const zoom = Math.max(1, 1.25 / camera.aspect)
        controls.target.set(bath.x, floor * 7 + .92, bath.z)
        camera.position.set(bath.x + (1.45 * cos + 3.64 * sin) * zoom, floor * 7 + 2.32 * zoom,
          bath.z + (3.64 * cos - 1.45 * sin) * zoom)
        controls.update()
        return
      }
    }
    navigation.current = { fit, focus, focusTable, focusCoverage, focusMicrogrid, focusUplink, focusSweepCourt, focusChimes, focusBirdbath }
    let detailDirty = true
    let walkRequest:WorldWalk|undefined, walkSpace:WalkSpace|undefined, walkSpaceKey = ''
    let aimedArtifact:WalkTarget|undefined, nextAim = 0
    let lookPointer:{id:number;x:number;y:number;moved:boolean;pressed?:WalkTarget}|undefined
    const walkRay = new Raycaster(undefined,undefined,.05,4.4), viewCenter = new Vector2(), walkPointer = new Vector2()
    function releaseLook() {
      const id = lookPointer?.id
      lookPointer = undefined
      if (id!==undefined && renderer.domElement.hasPointerCapture(id)) renderer.domElement.releasePointerCapture(id)
    }
    function clearWalk() {
      if (!walkRequest) return
      releaseLook()
      walkRequest.inspect = undefined
      walkRequest.activate = undefined
      walkRequest.nudge = undefined
      walkRequest = walkSpace = aimedArtifact = undefined
      nextAim = 0
      delete mapData.walkPose
      grid.position.y = 0
      if (cameraBookmark) { camera.fov = cameraBookmark.fov;camera.updateProjectionMatrix() }
    }
    function findWalkArtifact(walk:WorldWalk,point=viewCenter):WalkTarget|undefined {
      if (!siteModels) return
      const generated = siteModels.generated
      if (!generated?.artifactTargets.length) return
      camera.updateMatrixWorld()
      walkRay.setFromCamera(point,camera)
      const hit = walkRay.intersectObjects([...generated.artifactTargets,...siteModels.objects,
        ...(furnishedRoom?.objects??[]),...(places?.objects??[]),...(nearPlaces?.objects??[])],false)[0]
      const location = hit?.instanceId===undefined ? hit?.object.userData.generatedArtifact :
        hit.object.userData.generatedObjects?.[hit.instanceId]
      if (location?.floor!==walk.floor) return
      const artifact = liveSite.current.layouts.find(site=>site.floor===walk.floor)
        ?.generated?.find(item=>item.id===location.id)?.artifact
      if (!artifact) return
      const frame:ArtifactReadout|undefined = hit?.object.userData.artifactReadout
      const control = frame && hit?.uv && readoutControlAt(frame,hit.uv.x,hit.uv.y)
      return { floor:walk.floor,id:location.id,title:artifact.title,
        ...(control && { control:{ label:control.label,action:control.action } }),
      }
    }
    function walkPointerTarget(walk:WorldWalk,event:PointerEvent) {
      const rect = renderer.domElement.getBoundingClientRect()
      const x = (event.clientX-rect.left)/rect.width, y = (event.clientY-rect.top)/rect.height
      if (x<0 || x>1 || y<0 || y>1 || !rect.width || !rect.height) return
      return findWalkArtifact(walk,walkPointer.set(2*x-1,1-2*y))
    }
    function roomWalkFixtures() {
      const local = new Matrix4(), bounds = new Box3()
      return (furnishedRoom?.objects??[]).flatMap(mesh=>{
        if (mesh.userData.assetId==='luma/floor-deck') return []
        mesh.geometry.computeBoundingBox()
        return Array.from({length:mesh.count},(_,index)=>{
          mesh.getMatrixAt(index,local)
          bounds.copy(mesh.geometry.boundingBox!).applyMatrix4(local)
          return { minX:bounds.min.x,maxX:bounds.max.x,minZ:bounds.min.z,maxZ:bounds.max.z,bottom:bounds.min.y,top:bounds.max.y }
        })
      })
    }
    function drawFreeWalk(walk:WorldWalk,seconds:number) {
      if (walkRequest!==walk) {
        clearWalk()
        walkRequest = walk
        walk.report(undefined)
        camera.fov = worldWalkFov
        camera.updateProjectionMatrix()
        if (landscape==='bare') grid.position.y = walk.floor*7
        walk.inspect = () => {
          if (!walk.suspended) {
            const target = findWalkArtifact(walk)
            if (target) callbacks.current.onInspectArtifact?.(target)
          }
        }
        walk.activate = () => {
          if (walk.suspended) return
          const target = findWalkArtifact(walk)
          if (target?.control && sameWalkDisplayAction(target,aimedArtifact)) callbacks.current.onActivateDisplay?.(target,target.control.action)
        }
        walk.nudge = control => {
          if (!walk.suspended && walk.pose && walkSpace && moveWorldWalk(walk.pose,walkSpace,.05,key=>key===control)) detailDirty = true
        }
      }
      if (!walkSpace || walkSpaceKey!==liveSite.current.key) {
        walkSpaceKey = liveSite.current.key
        const site = liveSite.current.layouts.find(layout=>layout.floor===walk.floor)
        const ground = interior ? walk.floor*7+roomFloorSurface : worldWalkGroundHeight(walk.floor,landscape==='bare')
        const { grounds,pads } = interior ? { grounds:[],pads:[] } :
          landscapeLayout(nodes,landscape==='bare' ? 'garden' : landscape,currentSiteBounds())
        const terrain = interior && scopeRoom?.position?.floor===walk.floor ? {
          floor:walk.floor,x:0,z:0,width:2*roomObjectHalfWidth,depth:2*roomObjectHalfWidth,
        } : grounds.find(rect=>rect.floor===walk.floor)
        if (!terrain) { walk.unavailable();return }
        walkSpace = makeWorldWalkSpace(terrain,ground,site, pads.map(pad=>({
          ...pad,width:pad.width-2,depth:pad.depth-2,
        })),waterCuts,(id,joint)=>siteModels?.generated?.slidePosition(walk.floor,id,joint)??0,
        id=>siteModels?.generated?.routePose(walk.floor,id),interior ? {mountHeight:roomFloorSurface,furnishings:roomWalkFixtures()} : undefined)
        const focus = site?.generated?.find(item=>item.artifact) ?? site?.generated?.[0]
        const route = focus && siteModels?.generated?.routePose(walk.floor,focus.id)
        const preferred = focus ? { x:route?.x??focus.x,z:route?.z??focus.z,
          height:(route?.y??generatedPlacementHeight(walk.floor,focus,siteModels?.generated?.terrain))+Math.min(1.55,focus.design.size[1]/2) } :
          { x:terrain.x,z:terrain.z,height:ground+walkEyeHeight }
        walk.pose ??= walkSpawn(walkSpace,preferred,(focus?.rotation??0)*Math.PI/2)
        if (!walk.pose) { walk.unavailable();return }
      }
      const pose = walk.pose
      if (!pose) return
      if (!walk.suspended && moveWorldWalk(pose,walkSpace,seconds,control=>walk.keys.has(control)||walk.buttons.has(control))) detailDirty = true
      camera.position.set(pose.x,pose.y+walkEyeHeight,pose.z)
      const horizontal = Math.cos(pose.pitch)
      previewLook.set(Math.sin(pose.yaw)*horizontal,Math.sin(pose.pitch),Math.cos(pose.yaw)*horizontal).add(camera.position)
      camera.lookAt(previewLook)
      const now = performance.now()
      if (walk.suspended || now<nextAim) return
      nextAim = now+90
      mapData.walkPose = JSON.stringify({ floor:walk.floor,...pose })
      const target = findWalkArtifact(walk)
      const controlChanged = (!!target?.control || !!aimedArtifact?.control) && !sameWalkDisplayAction(target,aimedArtifact)
      if (target?.id!==aimedArtifact?.id || target?.title!==aimedArtifact?.title || controlChanged) walk.report(target)
      aimedArtifact = target
    }
    function drawPreviewCamera(seconds: number, reduced: boolean) {
      const walk = walkPreview.current
      const flightView = formationPreview.current
      const walking = freeWalk.current
      if (!walking) clearWalk()
      if (!walking && !walk?.eyeLevel && !flightView) {
        if (cameraBookmark) { restoreMapView(); edges.visible = true; detailDirty = true }
        return false
      }
      if (!cameraBookmark) {
        cameraBookmark = { position: camera.position.clone(), target: controls.target.clone(), fov: camera.fov }
        controls.enabled = false
        followingWalk = undefined
        edges.visible = false
        detailDirty = true
        callouts.visible = false
        for (const label of labels) label.sprite.visible = false
      }
      if (walking) {
        drawFreeWalk(walking,seconds)
        return true
      }
      if (walk?.eyeLevel) {
        if (eyeRequest !== walk || eyeMetres !== walk.metres) {
          const frame = walkCameraFrame(walk.route, walk.metres)
          camera.position.set(...frame.position)
          camera.lookAt(...frame.target)
          eyeMetres = walk.metres
          eyeRequest = walk
          flightRequest = undefined
          detailDirty = true
        }
        return true
      }
      const change = flightRequest !== flightView
      if (flightView && (change || !reduced)) {
        const { formation, perspective } = flightView
        if (flightRequest?.formation !== formation) formationHeading = formation.poses[0]?.yaw ?? 0
        const frame = formationCameraFrame(formation.poses, perspective, formationHeading, camera.aspect, camera.fov)
        if (frame) {
          const weight = change ? 1 : 1 - Math.exp(-8 * Math.min(.1, seconds))
          camera.position.lerp(desiredPosition.set(...frame.position), weight)
          previewLook.lerp(desiredLook.set(...frame.target), weight)
          camera.lookAt(previewLook)
          eyeRequest = undefined
          flightRequest = flightView
          detailDirty = true
        }
      }
      return true
    }
    const updateVisuals = () => {
      furnishedRoom?.highlightPart(state.current.roomEditor?.selection)
      siteModels?.highlightPart(state.current.siteEditor?.selection)
      for (const node of nodes) { const mesh = node.kind === 'agent' ? agentMesh : buildingMesh; const status = state.current.statuses.get(node.id); color.set(node.id === state.current.selected ? '#fff0b0' : status === 'running' ? '#39e3b1' : status === 'failure' ? '#eb8b7b' : colors[node.kind]); mesh.setColorAt((node.kind === 'agent' ? agentSlots : buildingSlots).get(node.id)!, color) }
      for (const node of buildings) { const status = state.current.statuses.get(node.id); color.set(node.id === state.current.selected ? '#ffe6a0' : status === 'running' ? '#9fffd9' : status === 'failure' ? '#ffaaaa' : '#ffffff'); places?.tint(node.id, color); nearPlaces?.tint(node.id, color) }
      if (buildingMesh.instanceColor) buildingMesh.instanceColor.needsUpdate = true; if (agentMesh.instanceColor) agentMesh.instanceColor.needsUpdate = true
      if (state.current.selected !== lastSelection.current) { if (state.current.selected) focus(); lastSelection.current = state.current.selected }
      detailDirty = true
    }
    visuals.current = updateVisuals; updateVisuals()
    const calloutGeometry = new BufferGeometry(); const calloutPositions = new Float32BufferAttribute(new Float32Array(64 * 6), 3); calloutGeometry.setAttribute('position', calloutPositions); calloutGeometry.setDrawRange(0, 0)
    const calloutMaterial = new LineBasicMaterial({ color: '#a6d4d0', transparent: true, opacity: .65, depthTest: false }); const callouts = new LineSegments(calloutGeometry, calloutMaterial); callouts.frustumCulled = false; scene.add(callouts)
    const refreshDetails = () => {
      camera.updateMatrixWorld()
      if (siteModels?.woodland?.update(camera, element.clientHeight)) lighting?.invalidate()
      const point = new Vector3(); const pixels = element.clientHeight / (2 * Math.tan(camera.fov * Math.PI / 360))
      const projections = nodes.map(node => { const p = visualPosition(node.id); point.set(p.x, p.floor * 7 + nodeHeight(node) / 2, p.z); const distance = Math.max(.1, camera.position.distanceTo(point)); point.project(camera); return { id: node.id, agent: node.kind === 'agent', visible: point.z >= -1 && point.z <= 1 && Math.abs(point.x) < 1.05 && Math.abs(point.y) < 1.05, heightPixels: nodeHeight(node) * pixels / distance, centerDistance: point.x * point.x + point.y * point.y } })
      if (farPlaces && placeLibrary && places) {
        const candidates = projections.filter(point => !point.agent && (point.id === state.current.selected || point.visible && point.heightPixels >= 28))
          .sort((a, b) => Number(b.id === state.current.selected) - Number(a.id === state.current.selected) || a.centerDistance - b.centerDistance)
        let habitats = 0
        const detailed = candidates.filter(point => !habitatIds.has(point.id) || ++habitats <= maxDetailedHabitats)
          .slice(0, 48).map(point => point.id).sort()
        const signature = detailed.join('|')
        if (signature !== nearSignature) {
          nearSignature = signature
          const request = ++detailRequest
          const requestedIds = new Set(detailed)
          const visible = nodes.filter(node => requestedIds.has(node.id))
          const assets = requiredPlaceAssets(visible, heights, contents, false, interior, landscape)
          void loadPlaceLibrary(assets).then(library => {
            if (sceneClosed || request !== detailRequest) return
            const hold = retainPlaceLibrary(library)
            if (nearPlaces) { scene.remove(nearPlaces.group); nearPlaces.dispose() }
            releaseNear?.()
            releaseNear = hold
            for (const id of nearIds) places.visible(id, true)
            nearIds = requestedIds
            nearPlaces = makePlaceInstances(visible, heights, contents, library, false, interior, landscape)
            for (const id of nearIds) { places.visible(id, false); nearPlaces.transform(id, positions.get(id)!); const status = state.current.statuses.get(id); color.set(id === state.current.selected ? '#ffe6a0' : status === 'running' ? '#9fffd9' : status === 'failure' ? '#ffaaaa' : '#ffffff'); nearPlaces.tint(id, color) }
            nearPlaces.computeBounds(); scene.add(nearPlaces.group)
          }, cause => {
            if (!sceneClosed && request === detailRequest) setAssetError('Architecture detail could not load: ' + (cause as Error).message)
          })
        }
      }
      const detail = organizationDetailSelection(projections, state.current.selected, new Set(stations.keys())); const desired = new Set(detail.agents)
      for (const id of [...stations.keys()]) if (!desired.has(id)) { disposeStation(id); transform(byId.get(id)!) }
      for (const id of detail.agents) {
        const node = byId.get(id)!; const p = positions.get(id)!
        const insideRoom = !!furnishedRoom && p.floor === (scopeRoom?.position?.floor ?? 0)
        if (!stations.has(id)) {
          const author = node.agent?.role === 'author'
          const autoCrew = roomStyle === 'habitat-lab' || roomStyle === 'habitat-grow' || roomStyle === 'habitat-seed-lab' || roomStyle === 'habitat-optics' ||
            roomStyle === 'habitat-airframe' || roomStyle === 'habitat-maintenance' ? 'luma-field' : 'luma-studio'
          const appearance: CharacterAppearance | undefined = insideRoom && !node.appearance?.character && !node.appearance?.skinTone
            ? { ...node.appearance, character: author ? autoCrew : 'luma-review' } : node.appearance
          const station = stationFactory.create({ id, name: node.name, group: author ? 'Workers' : 'Verification',
            kind: author ? 'worker' : 'verifier', state: 'queued' }, appearance, insideRoom)
          station.station.position.set(p.x, floorFor(p), p.z)
          stations.set(id, station); scene.add(station.station); transform(node)
        }
        const station = stations.get(id)!
        station.lamp.material.color.set(id === state.current.selected ? '#fff0b0' : state.current.statuses.get(id) === 'running' ? '#39e3b1' : state.current.statuses.get(id) === 'failure' ? '#eb8b7b' : '#4c727b')
      }
      let calloutCount = 0; const cameraUp = new Vector3().setFromMatrixColumn(camera.matrixWorld, 1); const cameraRight = new Vector3().setFromMatrixColumn(camera.matrixWorld, 0)
      const occupied: { x: number; y: number; w: number; h: number }[] = []
      for (const label of labels) { label.sprite.visible = false; label.sprite.userData.node = undefined }
      const labelLimit = cameraBookmark ? 0 : Math.max(1, Math.min(16, Math.floor(element.clientWidth * element.clientHeight / 35000)))
      callouts.visible = !cameraBookmark
      for (const [index, id] of detail.labels.entries()) {
        if (calloutCount >= labelLimit) break
        const node = byId.get(id)!; const p = visualPosition(id); const label = labelAt(index); const sprite = label.sprite
        sprite.position.set(p.x, p.floor * 7 + nodeHeight(node) + (node.kind === 'agent' ? .7 : 3), p.z); const distance = Math.max(.1, camera.position.distanceTo(sprite.position)); point.copy(sprite.position).project(camera)
        const emphasized = id === state.current.selected; const width = emphasized ? 192 : Math.min(144, Math.max(104, node.name.length * 6.5 + 22)); const anchorY = (1 - point.y) / 2 * element.clientHeight; const rect = { x: (point.x + 1) / 2 * element.clientWidth, y: anchorY - width / 8 - 5, w: width, h: width / 4 }
        if (point.z < -1 || point.z > 1 || Math.abs(point.x) > 1.1 || Math.abs(point.y) > 1.1) continue
        const placed = placeOrganizationLabel(rect, occupied, element.clientWidth, element.clientHeight, emphasized ? 3 : 1); if (!placed) continue
        occupied.push(placed); sprite.position.addScaledVector(cameraUp, (anchorY - placed.y) * distance / pixels).addScaledVector(cameraRight, (placed.x - rect.x) * distance / pixels); sprite.visible = true; sprite.userData.node = id; const scale = width * distance / pixels; sprite.scale.set(scale, scale / 4, 1)
        calloutPositions.setXYZ(calloutCount * 2, p.x, p.floor * 7 + nodeHeight(node) + .3, p.z); const end = sprite.position.clone().addScaledVector(cameraUp, -scale / 8); calloutPositions.setXYZ(calloutCount * 2 + 1, end.x, end.y, end.z); calloutCount++
        const status = state.current.statuses.get(id) ?? ''; const signature = id + '\n' + node.name + '\n' + status + '\n' + emphasized
        if (label.signature !== signature) { const ctx = label.canvas.getContext('2d')!; ctx.clearRect(0, 0, 512, 128); ctx.fillStyle = emphasized ? '#16363af2' : '#183b40df'; ctx.beginPath(); ctx.roundRect(0, 0, 512, 128, 24); ctx.fill(); ctx.textAlign = 'center'; ctx.fillStyle = '#f0f7f2'; ctx.font = emphasized ? '600 40px system-ui' : '600 52px system-ui'; ctx.fillText(node.name.slice(0, 35), 256, emphasized ? 51 : 82, 480); ctx.fillStyle = '#c3dcce'; ctx.font = '29px system-ui'; if (emphasized) ctx.fillText((node.agent?.role ?? node.kind) + (!interior && (node.kind === 'community' || node.appearance?.layout === 'district' && !node.appearance.asset) ? ' · ' + (contents.get(node.id) ?? []).filter(child => child.kind !== 'agent').length + ' places' + ((contents.get(node.id) ?? []).filter(child => child.kind !== 'agent').length > 16 ? ' (16 shown)' : '') : interior ? ' · floor ' + (p.floor + 1) : '') + (status ? ' · ' + status : ''), 256, 96, 490); sprite.material.map!.needsUpdate = true; label.signature = signature }
      }
      calloutPositions.needsUpdate = true; calloutGeometry.setDrawRange(0, calloutCount * 2)
    }
    const ray = new Raycaster(); const pointer = new Vector2(); const ground = new Plane(new Vector3(0, 1, 0), 0)
    const outline = new LineLoop(new BufferGeometry().setAttribute('position', new Float32BufferAttribute(
      [-.5, 0, -.5, .5, 0, -.5, .5, 0, .5, -.5, 0, .5], 3)),
    new LineBasicMaterial({ color: '#26745d', toneMapped: false, depthWrite: false }))
    outline.visible = false
    const joint = new Mesh(new RingGeometry(.16, .28, 32), new MeshBasicMaterial({ color: '#62e1aa', depthTest: false, depthWrite: false, toneMapped: false }))
    joint.rotation.x = -Math.PI / 2
    joint.renderOrder = 2
    joint.visible = false
    scene.add(outline, joint)
    const sitePointer = new Vector2()
    const siteHit = new Vector3()
    let overSiteMap = false
    let drag: { node: SocietyNode; pointerId: number; x: number; y: number; moved: boolean; original: NonNullable<SocietyNode['position']> } | undefined
    const aim = (event: PointerEvent | MouseEvent) => { const rect = renderer.domElement.getBoundingClientRect(); pointer.set((event.clientX - rect.left) / rect.width * 2 - 1, -(event.clientY - rect.top) / rect.height * 2 + 1); camera.updateMatrixWorld(); ray.setFromCamera(pointer, camera) }
    const hit = () => {
      const item = ray.intersectObjects([...(places?.objects ?? []), ...(nearPlaces?.objects ?? []), agentMesh, ...[...stations.values()].map(model => model.station), ...labels.filter(label => label.sprite.visible).map(label => label.sprite)], true)[0]
      if (item?.instanceId !== undefined) return item.object === agentMesh ? agents[item.instanceId] : byId.get(item.object.userData.placeOwners?.[item.instanceId])
      let object: Object3D | null = item?.object ?? null; while (object && !object.userData.agent && !object.userData.node) object = object.parent
      return byId.get(object?.userData.agent ?? object?.userData.node)
    }
    let furnishingPointer: { id: number; x: number; y: number } | undefined
    const down = (event: PointerEvent) => {
      if (freeWalk.current) {
        if (!freeWalk.current.suspended && !lookPointer && event.button===0) {
          event.preventDefault()
          lookPointer = { id:event.pointerId,x:event.clientX,y:event.clientY,moved:false,pressed:walkPointerTarget(freeWalk.current,event) }
          renderer.domElement.setPointerCapture(event.pointerId)
        }
        return
      }
      if (walkPreview.current?.eyeLevel || formationPreview.current) return
      if (event.button !== 0) return
      if (state.current.roomEditor || state.current.siteEditor) {
        furnishingPointer = { id: event.pointerId, x: event.clientX, y: event.clientY }
        return
      }
      aim(event); const node = hit(); if (!node) return; drag = { node, pointerId: event.pointerId, x: event.clientX, y: event.clientY, moved: false, original: { ...positions.get(node.id)! } }; if (state.current.editing) { controls.enabled = false; renderer.domElement.setPointerCapture(event.pointerId) }
    }
    const move = (event: PointerEvent) => {
      if (freeWalk.current) {
        const pose = freeWalk.current.pose
        if (pose && !freeWalk.current.suspended && lookPointer?.id===event.pointerId) {
          const dx = event.clientX-lookPointer.x, dy = event.clientY-lookPointer.y
          if (!lookPointer.moved && Math.hypot(dx,dy)<4) return
          lookPointer.moved = true
          turnWorldWalk(pose,dx*worldWalkLook.yaw,-dy*worldWalkLook.pitch)
          lookPointer.x = event.clientX
          lookPointer.y = event.clientY
          detailDirty = true
          nextAim = 0
        }
        return
      }
      const editor = state.current.siteEditor
      if ((editor?.footprint || editor?.placementGuide) && event.pointerType !== 'touch') {
        aim(event)
        sitePointer.copy(pointer)
        overSiteMap = Math.abs(pointer.x) <= 1 && Math.abs(pointer.y) <= 1
      }
      if (!drag) return
      if (Math.hypot(event.clientX - drag.x, event.clientY - drag.y) < 5 && !drag.moved) return
      drag.moved = true
      if (!state.current.editing) return
      aim(event)
      const p = positions.get(drag.node.id)!
      ground.constant = -p.floor * 7
      const point = new Vector3()
      if (ray.ray.intersectPlane(ground, point)) {
        p.x = Math.round(Math.max(-10000, Math.min(10000, point.x))); p.z = Math.round(Math.max(-10000, Math.min(10000, point.z)))
        transform(drag.node); moveEdges(drag.node.id); detailDirty = true
      }
    }
    function markJoin(join: OutdoorPlacement | undefined, y: number) {
      const point = join?.join
      joint.visible = !!point
      const label = point && `${join.x},${join.z},${join.rotation}`
      if (point) joint.position.set(point.x, y + .282, point.z)
      if (label === mapData.walkwaySnap) return
      if (label) mapData.walkwaySnap = label
      else delete mapData.walkwaySnap
    }
    function sitePlacementPoint(editor:SiteEditor) {
      const meshes = siteModels?.generated?.terrainMeshes
      if (editor.followTerrain && meshes?.length) {
        const hit = ray.intersectObjects(meshes,false).find(hit=>hit.instanceId!==undefined && (hit.face?.normal.y??0)>.1 &&
          hit.object.userData.generatedObjects[hit.instanceId]?.floor===editor.floor)
        if (hit) return siteHit.copy(hit.point)
      }
      ground.constant = -(editor.floor * 7 + (interior ? roomFloorSurface : 0))
      return ray.ray.intersectPlane(ground,siteHit)
    }
    function updateSiteOutline() {
      const editor = state.current.siteEditor
      outline.visible = false
      if ((!editor?.footprint && !editor?.placementGuide) || !overSiteMap) { markJoin(undefined, 0); return }
      camera.updateMatrixWorld()
      ray.setFromCamera(sitePointer, camera)
      if (!sitePlacementPoint(editor)) { markJoin(undefined, 0); return }
      const x = Math.round(siteHit.x * 10) / 10, z = Math.round(siteHit.z * 10) / 10
      const placement = editor.placementGuide?.(x, z)
      const shape = placement ?? editor.footprint!
      const centerX = placement ? placement.x : x + shape.x, centerZ = placement ? placement.z : z + shape.z
      const [width,depth] = interior && roomSin ? [shape.depth,shape.width] : [shape.width,shape.depth]
      const limit = interior ? roomObjectHalfWidth : 10000
      const fits = placement?.fits ?? (Math.abs(centerX) + width / 2 <= limit && Math.abs(centerZ) + depth / 2 <= limit)
      outline.position.set(centerX, siteHit.y + (placement ? .28 : .12), centerZ)
      outline.scale.set(width, 1, depth)
      outline.material.color.set(fits ? (placement?.join ? '#48bd93' : '#26745d') : '#ce523c')
      outline.visible = true
      markJoin(placement, siteHit.y)
    }
    const leave = () => { overSiteMap = false }
    function furnishAtPointer(event: PointerEvent, editor: RoomEditor | SiteEditor) {
      const start = furnishingPointer
      if (!start || start.id !== event.pointerId) return
      furnishingPointer = undefined
      if (Math.hypot(event.clientX - start.x, event.clientY - start.y) >= 5) return
      aim(event)
      if ('floor' in editor) {
        if (editor.placing) {
          const point = sitePlacementPoint(editor)
          if (point && Math.abs(point.x) <= 10000 && Math.abs(point.z) <= 10000) {
            const x = interior ? point.x*roomCos-point.z*roomSin : point.x
            const z = interior ? point.x*roomSin+point.z*roomCos : point.z
            editor.place(Math.round(x*10)/10,Math.round(z*10)/10)
          }
        } else {
          for (const hit of ray.intersectObjects(siteModels?.objects ?? [], false)) {
            const id = hit.instanceId === undefined ? undefined : hit.object.userData.editableIds?.[hit.instanceId]
            if (id) { editor.select(id); return }
          }
        }
        return
      }
      if (!furnishedRoom || !scopeRoom) return
      if (!editor.placing) {
        for (const hit of ray.intersectObjects(furnishedRoom.objects, false)) {
          const id = hit.instanceId === undefined ? undefined : hit.object.userData.editableIds?.[hit.instanceId]
          if (id) { editor.select(id); return }
        }
        return
      }
      const origin = scopeRoom.position ?? { x: 0, z: 0, floor: 0 }
      ground.constant = -(origin.floor * 7 + roomFloorSurface)
      const point = ray.ray.intersectPlane(ground, new Vector3())
      if (!point) return
      const radians = (scopeRoom.appearance?.rotation ?? 0) * Math.PI / 2
      const dx = point.x - origin.x, dz = point.z - origin.z
      const x = dx * Math.cos(radians) - dz * Math.sin(radians)
      const z = dx * Math.sin(radians) + dz * Math.cos(radians)
      if (Math.abs(x) <= 4.5 && Math.abs(z) <= 4.5) editor.place(Math.round(x * 10) / 10, Math.round(z * 10) / 10)
    }
    const up = (event: PointerEvent) => {
      if (lookPointer?.id===event.pointerId) {
        const { pressed,moved,x,y } = lookPointer
        releaseLook()
        const walk = freeWalk.current
        if (walk && !walk.suspended && !moved && pressed?.control && Math.hypot(event.clientX-x,event.clientY-y)<4) {
          const target = walkPointerTarget(walk,event)
          if (target?.control && sameWalkDisplayAction(target,pressed)) callbacks.current.onActivateDisplay?.(target,target.control.action)
        }
      }
      if (freeWalk.current || cameraBookmark) return
      const editor = state.current.roomEditor ?? state.current.siteEditor; if (editor) { furnishAtPointer(event, editor); return }; const pointerId = drag?.pointerId; if (drag) { if (state.current.editing && drag.moved) callbacks.current.onMove(drag.node.id, { ...positions.get(drag.node.id)! }); else if (!drag.moved) callbacks.current.onSelect(drag.node.id) }; drag = undefined; controls.enabled = true; if (pointerId !== undefined && renderer.domElement.hasPointerCapture(pointerId)) renderer.domElement.releasePointerCapture(pointerId); buildingMesh.computeBoundingSphere(); agentMesh.computeBoundingSphere(); places?.computeBounds(); nearPlaces?.computeBounds()
    }
    const cancel = () => { releaseLook(); furnishingPointer = undefined; const pointerId = drag?.pointerId; if (drag) { positions.set(drag.node.id, drag.original); transform(drag.node); moveEdges(drag.node.id); detailDirty = true }; drag = undefined; controls.enabled = !cameraBookmark&&!freeWalk.current; if (pointerId !== undefined && renderer.domElement.hasPointerCapture(pointerId)) renderer.domElement.releasePointerCapture(pointerId); buildingMesh.computeBoundingSphere(); agentMesh.computeBoundingSphere(); places?.computeBounds(); nearPlaces?.computeBounds() }
    const enter = (event: MouseEvent) => {
      if (freeWalk.current || walkPreview.current?.eyeLevel || formationPreview.current || state.current.roomEditor || state.current.siteEditor) return
      aim(event)
      const generated = siteModels?.generated
      if (generated) {
        const target = ray.intersectObjects([...generated.artifactTargets,...generated.objects],false)[0]
        const location = target?.instanceId === undefined ? target?.object.userData.generatedArtifact
          : target.object.userData.generatedObjects?.[target.instanceId]
        if (location && (target?.instanceId === undefined || location.artifact)) {
          callbacks.current.onInspectArtifact?.(location)
          return
        }
      }
      const node = hit()
      if (node) callbacks.current.onEnter(node.id)
    }
    const changed = () => { detailDirty = true }; controls.addEventListener('change', changed)
    renderer.domElement.addEventListener('pointerdown', down); renderer.domElement.addEventListener('pointermove', move); renderer.domElement.addEventListener('pointerup', up); renderer.domElement.addEventListener('pointercancel', cancel); renderer.domElement.addEventListener('dblclick', enter); renderer.domElement.addEventListener('lostpointercapture', cancel); window.addEventListener('blur', cancel)
    renderer.domElement.addEventListener('pointerleave', leave)
    const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)'); let inViewport = true; const visibility = new IntersectionObserver(entries => { inViewport = entries[0]?.isIntersecting ?? true }); visibility.observe(element)
    const courier = makeLumaCourier(scene, id => {
      const place = byId.get(id), position = positions.get(id)
      if (interior || !place || place.kind === 'agent' || !position) return undefined
      return new Vector3(position.x, position.floor * 7 + nodeHeight(place) + 1, position.z)
    })
    const canAnimateCourier = () => inViewport && !document.hidden && !reducedMotion.matches
    const rover = campus?.roverStops.size && makeLumaRover(scene, campus, routes => {
      if (canAnimateCourier()) courier.enqueue(routes)
    })
    dispatchHandoffs.current = routes => {
      if (canAnimateCourier()) courier.enqueue(routes.filter(route => !rover || !rover.enqueue(route)))
    }
    let fleet: Awaited<ReturnType<typeof loadSurveyFleet>> | undefined
    let weather: Awaited<ReturnType<typeof loadWeatherStations>> | undefined
    let fieldBeacons: Awaited<ReturnType<typeof loadFieldBeacons>> | undefined
    let dockLights: Awaited<ReturnType<typeof loadSurveyDockLights>> | undefined
    let tramModels: Awaited<ReturnType<typeof loadCampusTrams>> | undefined
    let freightModels: Awaited<ReturnType<typeof loadFreightModels>> | undefined
    let freightFrame: FreightFrame | undefined
    let previousFreightView: CampusFreightView | undefined
    let freightReduced = false
    let tramReportSeconds = 0
    if (freight && !interior) void loadFreightModels(freight.docks).then(models => {
      if (sceneClosed) { models.dispose(); return }
      freightModels = models
      addScenery(models.group, true)
      lighting?.invalidate()
    }, cause => {
      if (!sceneClosed) setAssetError('Campus freight could not load: ' + (cause as Error).message)
    })
    if (tram && !interior) void loadCampusTrams(tram.services.map(service => service.line)).then(models => {
      if (sceneClosed) { models.dispose(); return }
      tramModels = models
      scene.add(models.group)
    }, cause => {
      if (!sceneClosed) setAssetError('Campus tram could not load: ' + (cause as Error).message)
    })
    if (campus?.weatherStations.length) void loadWeatherStations(campus.weatherStations).then(models => {
      if (sceneClosed) { models.dispose(); return }
      weather = models
      scene.add(weather.group)
    }, cause => {
      if (!sceneClosed) setAssetError('Weather station could not load: ' + (cause as Error).message)
    })
    if (campus?.fieldBeacons.length) void loadFieldBeacons(campus.fieldBeacons).then(models => {
      if (sceneClosed) { models.dispose(); return }
      fieldBeacons = models
      scene.add(models.group)
    }, cause => {
      if (!sceneClosed) setAssetError('Field beacons could not load: ' + (cause as Error).message)
    })
    if (campus?.flightYards.size) {
      const pads = [...campus.flightYards.values()].flatMap(({ pads, rotation }) => pads.map(pad => ({ ...pad, rotation })))
      void loadSurveyDockLights(pads).then(models => {
        if (sceneClosed) { models.dispose(); return }
        dockLights = models
        scene.add(models.mesh)
      }, cause => {
        if (!sceneClosed) setAssetError('Survey dock lights could not load: ' + (cause as Error).message)
      })
    }
    let surveySeconds = 0, lastSurveyReport = 0
    const surveySignals = fleetLayout.relay && !interior ? makeSurveySignals(fleetCapacity) : undefined
    if (surveySignals) scene.add(surveySignals.mesh)
    if (fleetCapacity && !interior) void loadSurveyFleet(fleetLayout).then(models => {
      if (sceneClosed) { models.dispose(); return }
      fleet = models
      scene.add(fleet.group)
    }, cause => {
      if (!sceneClosed) setAssetError('Survey fleet could not load: ' + (cause as Error).message)
    })
    const samples: number[] = []; let sceneBuildMs = performance.now() - sceneStarted; let measuredFrames = 0; let last = performance.now(); let frame = 0
    const home = new Vector3()
    function updateGenerated(seconds:number,frameStarted:number) {
      const generated = siteModels?.generated
      const walking = freeWalk.current
      const animate = !reducedMotion.matches
      if (generated?.update(seconds,animate,(floor,id,joint,from,to)=>
        walking?.floor===floor && !!walking.pose && !!walkSpace?.blocksSlide(id,joint,from,to,walking.pose),
      (floor,id,from,to)=>walking?.floor===floor && !!walking.pose && !!walkSpace?.blocksRoute(id,from,to,walking.pose))) lighting?.invalidate()
      const phase = lighting ? lightingTime.current.phase : 0
      generated?.updateWater(seconds,liveWind.current.speed,rain?.wetness.value??0,phase,animate)
      const lightsMoved = generated?.updateLights(seconds,phase,animate)
      siteModels?.lighting?.update(camera.position,phase,lightsMoved)
      if ((generated?.hasLiveDisplays || readings?.observed) && frameStarted>=nextReadingsFrame) {
        nextReadingsFrame=frameStarted+200
        const snapshot = generated?.sampleReadings()??emptyWorldReadings
        generated?.updateLiveDisplays(snapshot)
        readings?.publish(snapshot)
      }
    }
    const render = () => {
      const frameStarted = performance.now(); frame = requestAnimationFrame(render)
      const seconds = Math.max(0, (frameStarted - last) / 1000)
      const flight = liveFlight.current
      const activeTram = liveTram.current
      if (tramModels && activeTram && !document.hidden) {
        const step = Math.min(.1, seconds)
        for (const service of activeTram.services) service.advance(step)
        tramReportSeconds += step
        if (tramReportSeconds >= .2) { tramReportSeconds = 0; activeTram.report() }
      }
      if (fleet && flight && !document.hidden) {
        const step = Math.min(.1, seconds)
        surveySeconds += step
        flight.advance(step)
        if (surveySeconds - lastSurveyReport >= .25) {
          lastSurveyReport = surveySeconds
          flight.report()
        }
      }
      if (!canAnimateCourier()) {
        courier.clear()
        if (rover) rover.clear()
      }
      if (!inViewport || document.hidden || obscured.current) {
        if (readings?.observed && !document.hidden) {
          const clock = lightingTime.current
          clock.phase=advanceCampusLighting(clock.phase,clock.mode,seconds,reducedMotion.matches)
          updateGenerated(seconds,frameStarted)
        }
        chimeAudio.current?.listen(false)
        last = frameStarted
        return
      }
      if (!cameraBookmark && !freeWalk.current && !walkPreview.current?.eyeLevel && !formationPreview.current) controls.update()
      if (pedestrianModels?.update(walkPreview.current,seconds,reducedMotion.matches,siteModels?.tideFerries?.ready ?? (() => false))) lighting?.invalidate()
      if (siteModels?.tideFerries?.update(seconds,walkPreview.current,!reducedMotion.matches)) lighting?.invalidate()
      if (siteModels?.skyLifts?.update(seconds, walkPreview.current, !reducedMotion.matches)) lighting?.invalidate()
      if (!drawPreviewCamera(seconds,reducedMotion.matches)) followWalk(Math.min(.05,seconds),reducedMotion.matches)
      if (lighting) {
        const clock = lightingTime.current
        clock.phase = advanceCampusLighting(clock.phase, clock.mode, seconds, reducedMotion.matches)
        rain?.update(liveWeatherMode.current, seconds, reducedMotion.matches)
        lighting.update(clock.phase, Math.min(.1, seconds), reducedMotion.matches, rain?.wetness.value)
      }
      if (measuredFrames === 0 || detailDirty && measuredFrames % 4 === 0) { refreshDetails(); detailDirty = false }
      const animateCrew = !reducedMotion.matches && !state.current.editing
      for (const [id, station] of stations) {
        const p = positions.get(id)!
        home.set(p.x, floorFor(p), p.z)
        const status = state.current.statuses.get(id)
        const { x, z } = station.station.position
        const activity = roomWork?.update(id, station, home, status, animateCrew, Math.min(.05, seconds))
        if (!activity) station.station.position.copy(home)
        if (station.station.position.x !== x || station.station.position.z !== z) { detailDirty = true; moveEdges(id) }
        station.character.setWorkStatus(status, byId.get(id)?.agent?.role !== 'author', activity)
        if (!reducedMotion.matches) station.character.tick(seconds)
      }
      roomWork?.tickEquipment(Math.min(.05, seconds), animateCrew)
      if (!reducedMotion.matches) {
        planting?.tick(Math.min(.1, seconds))
        surroundings?.tick(Math.min(.1, seconds))
      }
      if (!reducedMotion.matches && (siteModels?.waterFinishes || siteModels?.windFinishes || siteModels?.pollinators || siteModels?.seabirds || siteModels?.hares || siteModels?.finches || siteModels?.herons || siteModels?.seals || siteModels?.skiffs || siteModels?.cableways || siteModels?.basinFinishes)) siteMotion.value += Math.min(.1, seconds)
      updateGenerated(seconds,frameStarted)
      siteModels?.pollinators?.tick(siteMotion.value)
      siteModels?.seabirds?.tick(siteMotion.value)
      siteModels?.hares?.tick(siteMotion.value, camera.position)
      siteModels?.finches?.tick(siteMotion.value, camera.position)
      siteModels?.herons?.tick(siteMotion.value, camera.position)
      siteModels?.shoals?.tick(siteMotion.value, camera.position, siteModels.herons?.activeStrikes)
      siteModels?.seals?.tick(siteMotion.value, camera.position)
      siteModels?.cableways?.tick(siteMotion.value, camera.position)
      siteModels?.skiffs?.update(siteMotion.value)
      if (siteModels?.sweepers) {
        const walk = walkPreview.current
        const point = walk && (walk.eyeLevel || pedestrianModels?.pose) && !pedestrianLiftAt(walk.route, walk.metres) && !pedestrianFerryAt(walk.route,walk.metres)
          ? samplePedestrianRoute(walk.route, walk.metres) : undefined
        const walker = point && walk && { ...point, floor: walk.route.lifts ? Math.floor(point.y / 7) : walk.route.from.floor }
        if (siteModels.sweepers.update(seconds, !reducedMotion.matches, walker)) lighting?.invalidate()
      }
      if (siteModels?.harborTransfers?.update()) lighting?.invalidate()
      if (siteModels?.nurseryRills?.update(reducedMotion.matches ? rillLiftSeconds : Math.min(.1, seconds))) lighting?.invalidate()
      if (siteModels?.nightGardens?.update(Math.min(.1, seconds), practicalLightStrength(lightingTime.current.phase) > .63,
        liveWeatherMode.current !== 'rain', !reducedMotion.matches, camera.position)) lighting?.invalidate()
      if (siteModels?.ambient?.update(Math.min(.1, seconds), !reducedMotion.matches,
        liveWeatherMode.current === 'rain' && (rain?.wetness.value ?? 0) > .06, (lighting?.starVisibility ?? 0) > .50)) lighting?.invalidate()
      if (lighting) siteModels?.beams?.update(camera.position, practicalLightStrength(lightingTime.current.phase), rain?.wetness.value)
      if (siteModels?.tideSamplers?.update(siteMotion.value)) lighting?.invalidate()
      const surveySamples = siteModels && flight?.samples?.()
      if (siteModels?.showSamples(surveySamples ?? [], !reducedMotion.matches)) lighting?.invalidate()
      if (lighting && siteModels?.renewables?.update(seconds, liveWind.current.speed, lighting.direction, !reducedMotion.matches)) lighting.invalidate()
      if (lighting) siteModels?.microgrid?.update(seconds, { sun: lighting.direction, wind: liveWind.current.speed,
        daylight: 1 - practicalLightStrength(lightingTime.current.phase), wetness: rain?.wetness.value,
        docks: flight?.docks }, !reducedMotion.matches)
      if (siteModels?.surveyUplink?.update(seconds, flight?.uplink?.(), !reducedMotion.matches)) lighting?.invalidate()
      if (siteModels?.packingLines?.update(seconds, !reducedMotion.matches)) lighting?.invalidate()
      if (siteModels?.forumShade?.update(seconds, practicalLightStrength(lightingTime.current.phase),
        liveWeatherMode.current === 'rain', !reducedMotion.matches)) lighting?.invalidate()
      if (siteModels?.airfieldWind?.update(seconds, liveWind.current, !reducedMotion.matches)) lighting?.invalidate()
      const audio = chimeAudio.current
      audio?.listen(!!siteModels?.chimes && !reducedMotion.matches)
      if (siteModels?.chimes?.update(seconds, liveWind.current.speed, !reducedMotion.matches,
        audio && ((note, point) => audio.play(note, point, camera)))) lighting?.invalidate()
      weather?.update(Math.min(.1, seconds), liveWind.current, !reducedMotion.matches)
      fieldBeacons?.update(Math.min(.1, seconds), flight?.activeYards?.() ?? [], !reducedMotion.matches)
      dockLights?.update(flight?.docks, surveySeconds, !reducedMotion.matches)
      siteModels?.turnaround?.update(flight?.docks)
      if (siteModels?.receiving?.update(Math.min(.1, seconds), !reducedMotion.matches, flight?.docks, surveySamples)) lighting?.invalidate()
      siteModels?.dispatch?.update(flight?.docks, seconds, !reducedMotion.matches)
      siteModels?.atlas?.update(flight, !reducedMotion.matches)
      siteModels?.formationTable?.update(flight, camera.position, !reducedMotion.matches)
      if (siteModels?.coverage?.update(flight?.coverage?.() ?? [], seconds, !reducedMotion.matches)) lighting?.invalidate()
      if (tramModels && activeTram) for (const service of activeTram.services) {
        const pose = service.pose
        tramModels.update(service.line.id, pose)
        tramModels.updatePlatforms(service.line.id, { pose, phase: service.status.phase, stopId: service.stopId },
          Math.min(.1, seconds), !reducedMotion.matches)
      }
      const delivery = liveFreight.current
      if (freightModels && delivery) {
        const reduced = reducedMotion.matches
        const dt = reduced ? 0 : Math.min(.1, seconds)
        const previousStage = freightFrame?.stage
        freightFrame = delivery.advance(dt)
        const changed = previousFreightView !== delivery || freightFrame.stage !== previousStage || freightReduced !== reduced
        if (changed || dt > 0 && freightFrame.stage !== 'ready' && freightFrame.stage !== 'complete') {
          freightModels.update(freightFrame, dt)
          lighting?.invalidate()
        }
        if (changed) delivery.report(freightFrame, reduced)
        previousFreightView = delivery
        freightReduced = reduced
      }
      if (canAnimateCourier()) courier.tick(frameStarted / 1000, seconds)
      if (rover && canAnimateCourier()) rover.tick(frameStarted / 1000, seconds)
      if (fleet && flight) {
        const poses = flight.poses
        fleet.update(reducedMotion.matches ? poses.map(pose => ({ ...pose, rotorAngle: 0, bank: 0, sensorAngle: 0 })) : poses, camera.position, surveySeconds)
        surveySignals?.update(flight.signals?.() ?? [])
      }
      if (courier.inFlight) element.dataset.courier = courier.inFlight
      else if (element.dataset.courier) delete element.dataset.courier
      if (rover && rover.phase) {
        if (element.dataset.rover !== rover.phase) element.dataset.rover = rover.phase
      } else if (element.dataset.rover) delete element.dataset.rover
      updateSiteOutline()
      renderer.render(scene, camera)
      const now = performance.now(); if (!measuredFrames) sceneBuildMs = Math.round(sceneBuildMs + now - frameStarted); samples.push(now - last); last = now; if (samples.length > 120) samples.shift()
      if (++measuredFrames % 30 === 0) {
        const crew = [...stations.values()].map(station => station.character).filter(character => isLumaCharacter(character.assetId))
        const crewMotion = crew.map(character => character.motion)
        const sorted = [...samples].sort((a, b) => a - b); element.dataset.renderStats = JSON.stringify({ nodes: nodes.length, architectureAssets: placeLibrary?.size ?? 0, texturedFacades, modularBatches, landscape, landscapePlots: surroundings?.plots ?? 0, streetCorridors: surroundings?.corridors ?? 0, greenbeltInstances: surroundings?.greenbeltInstances ?? 0, greenbeltTriangles: surroundings?.greenbeltTriangles ?? 0, cloudSeconds: lighting?.cloudSeconds, campusWeather: rain && { mode: liveWeatherMode.current, ...rain.status }, campusConnections: surroundings?.campus?.routes.length ?? 0, campusDecorations: surroundings?.campus?.garden.length ?? 0, siteProps: siteModels?.instances ?? 0, generatedWorld: siteModels?.generated?.status, outdoorAmbient: siteModels?.ambient?.status, siteLighting: siteModels?.lighting?.status, siteBeams: siteModels?.beams?.status, walkCamera: eyeRequest && { metres: eyeMetres, eyeHeight: walkEyeHeight, position: camera.position.toArray() }, flightCamera: flightRequest && { formation: flightRequest.formation.id, perspective: flightRequest.perspective, aircraft: flightRequest.formation.poses.length, position: camera.position.toArray(), target: previewLook.toArray() }, orbitCamera: !cameraBookmark ? { position: camera.position.toArray(), target: controls.target.toArray() } : undefined, pedestrian: pedestrianModels?.pose, walkBeltSpeed: pedestrianModels?.beltSpeed, pollinators: siteModels?.pollinators?.count ?? 0, seabirds: siteModels?.seabirds?.status, meadowHares: siteModels?.hares?.status, gardenFinches: siteModels?.finches?.status, herons: siteModels?.herons?.status, shoals: siteModels?.shoals?.status, harborSeals: siteModels?.seals?.status, skiffs: siteModels?.skiffs?.status, sweepers: siteModels?.sweepers?.status, harborTransfers: siteModels?.harborTransfers?.status, alderCableways: siteModels?.cableways?.status, nightGarden: siteModels?.nightGardens?.status, nurseryRills: siteModels?.nurseryRills?.status, airfieldWind: siteModels?.airfieldWind?.status, chimes: siteModels?.chimes?.status, skyLift: siteModels?.skyLifts?.status, tideFerry: siteModels?.tideFerries?.status, packingLines: siteModels?.packingLines?.status, forumShade: siteModels?.forumShade?.status, samplingStations: siteModels?.stationIds.length ?? 0, sampling: siteModels?.samplingStats, sitePropDraws: siteModels?.objects.filter(mesh => mesh.count > 0).length ?? 0, woodlandOverview: siteModels?.woodland?.overview ?? 0, woodlandDetailed: siteModels?.woodland?.detailed ?? 0, siteSurfaces: siteModels?.surfaces ?? [], renewables: siteModels?.renewables?.status, microgrid: siteModels?.microgrid?.status, surveyUplink: siteModels?.surveyUplink?.status, siteWaterFinishes: siteModels?.waterFinishes ?? 0, rainBasinFinishes: siteModels?.basinFinishes ?? 0, wetSurfaceFinishes: siteModels?.wetFinishes ?? 0, waterCuts: surroundings?.waterCuts ?? 0, tideSamplers: siteModels?.tideSamplers?.status, sitePlantFinishes: siteModels?.windFinishes ?? 0, siteMotion: siteMotion.value, lightingMode: lighting && lightingTime.current.mode, lightingPhase: lighting && lightingTime.current.phase, starVisibility: lighting?.starVisibility, shadows: lighting?.shadows ?? false, shadowUpdates: lighting?.shadowUpdates ?? 0, windFinishes: planting?.windFinishes ?? 0, weatherStations: weather?.count ?? 0, weatherRotorAngle: weather?.rotorAngle, fieldBeacons: fieldBeacons?.count ?? 0, activeFieldBeacons: fieldBeacons?.activeCount ?? 0, fieldBeaconAngles: fieldBeacons?.angles, detailedPlaces: nearIds.size, selected: state.current.selected, detailedAgents: stations.size, furnishedWorkplaces: [...stations.values()].filter(station => station.workplace).length, characterAssets: [...stations.values()].filter(station => station.character.assetId).length, crewMotion, roomStyle, crewConsoles: roomWork?.consoleCount ?? 0, walkingCrew: roomWork?.walking ?? 0, consoleCrew: roomWork?.operating ?? 0, activeEquipment: roomWork?.activeEquipment ?? 0, roomAmbience: roomWork?.ambience, surveyDrones: fleet?.count ?? 0, surveyScouts: fleet?.scouts ?? 0, surveyKingfishers: fleet?.kingfishers ?? 0, surveySkylarks: fleet?.skylarks ?? 0, surveyLiveries: fleet?.liveries, sweepingOptics: fleet?.sweepingOptics ?? 0, surveyRelays: fleet?.relays ?? 0, surveySignals: surveySignals?.count ?? 0, surveyDocks: dockLights?.count ?? 0, freight: freightFrame && { stage: freightFrame.stage, rover: freightFrame.rover, cargo: freightFrame.cargo, lifting: freightFrame.lifting, cargoOnRover: freightFrame.cargoOnRover, destinationStocked: freightFrame.destinationStocked, crossing: freightFrame.crossing?.progress }, surveyDockModes: dockLights?.modes, turnaround: siteModels?.turnaround?.status, surveyReceiving: siteModels?.receiving?.status, dispatch: siteModels?.dispatch?.status, flightAtlas: siteModels?.atlas?.status, formationTable: siteModels?.formationTable?.status, coverageGrid: siteModels?.coverage?.status, tramTracks: tramModels?.trackModules ?? 0, tramPlatforms: tramModels?.platforms, trams: tramModels && activeTram?.services.map(service => ({ status: service.status, pose: service.pose })), detailedDrones: fleet?.detailed ?? 0, droneDraws: fleet?.draws ?? 0, labels: labels.filter(label => label.sprite.visible).length, drawCalls: renderer.info.render.calls, geometries: renderer.info.memory.geometries, textures: renderer.info.memory.textures, frameP95Ms: Math.round(sorted[Math.floor(sorted.length * .95)]), samples: samples.length, rendererGeneration: engine.generation, sceneBuilds: sceneBuilds.current, sceneBuildMs, constructionFrames: constructionFrames.current, constructionFrame: framedConstruction.current }) }
    }; render()
    return () => {
      restoreMapView()
      readings?.publish(emptyWorldReadings)
      dispatchHandoffs.current = undefined
      delete element.dataset.courier
      delete element.dataset.rover
      delete element.dataset.walkwaySnap
      renderer.domElement.removeEventListener('pointerleave', leave)
      outline.geometry.dispose()
      outline.material.dispose()
      joint.geometry.dispose()
      joint.material.dispose()
      pedestrianModels?.dispose()
      courier.dispose()
      if (rover) rover.dispose()
      if (freightModels) freightModels.dispose()
      fleet?.dispose()
      surveySignals?.dispose()
      weather?.dispose()
      fieldBeacons?.dispose()
      dockLights?.dispose()
      tramModels?.dispose()
      planting?.dispose()
      siteModels?.dispose()
      refreshSite.current = undefined
      rain?.dispose()
      lighting?.dispose()
      roomWork?.dispose()
      releaseNear?.()
      sceneClosed = true; visibility.disconnect(); clearWalk(); cancel()
      views.current.set(scopeKey, {
        position: (cameraBookmark?.position??camera.position).clone(),
        target: (cameraBookmark?.target??controls.target).clone(),
      })
      restoreMapView()
      cancelAnimationFrame(frame); controls.removeEventListener('change', changed); renderer.domElement.removeEventListener('pointerdown', down); renderer.domElement.removeEventListener('pointermove', move); renderer.domElement.removeEventListener('pointerup', up); renderer.domElement.removeEventListener('pointercancel', cancel); renderer.domElement.removeEventListener('dblclick', enter); renderer.domElement.removeEventListener('lostpointercapture', cancel); window.removeEventListener('blur', cancel); for (const upper of upperGrids) { upper.geometry.dispose(); upper.material.dispose() }; for (const id of [...stations.keys()]) disposeStation(id); stationFactory.dispose(); buildingMesh.dispose(); agentMesh.dispose(); edgeGeometry.dispose(); edgeMaterial.dispose(); deckGeometry.dispose(); deckMaterial.dispose(); calloutGeometry.dispose(); calloutMaterial.dispose(); boxGeometry.dispose(); agentGeometry.dispose(); material.dispose(); grid.geometry.dispose(); grid.material.dispose(); for (const { sprite } of labels) { sprite.material.map?.dispose(); sprite.material.dispose() }; places?.dispose(); nearPlaces?.dispose(); furnishedRoom?.dispose(); surroundings?.dispose(); navigation.current = undefined; visuals.current = undefined
    }
  // Scene closures use the visual projection above. A fresh society snapshot
  // with only model/rule/instruction edits has identical visuals and keeps its
  // meshes, stations, camera, animation clock and label textures intact.
  }, [sceneKey, placeLibrary, fleetKey, tramKey, freightKey, editingFurnishings, waterKey, greenbelt, readings])
  useEffect(() => {
    if (!placeLibrary) return
    if (handoffs && handoffs !== observedHandoffs.current) dispatchHandoffs.current?.(handoffs)
    observedHandoffs.current = handoffs
  }, [handoffs, placeLibrary])
  useEffect(() => { refreshSite.current?.() }, [siteKey,placeLibrary,siteLayouts,linkedMotion])
  useEffect(() => { visuals.current?.() }, [selected, editing, statuses, roomEditor?.selection, siteEditor?.selection])
  useEffect(() => { if (focusRequest && focusRequest.id === selected) navigation.current?.focus() }, [focusRequest, selected])
  useEffect(() => { if (coverageFocus) navigation.current?.focusCoverage(coverageFocus.id) }, [coverageFocus])
  useEffect(() => { if (constructionFrame && constructionFrame !== framedConstruction.current && navigation.current) { navigation.current.fit(); framedConstruction.current = constructionFrame; constructionFrames.current++ } }, [constructionFrame, nodes, scopeId, placeLibrary])
  const selectedNode = nodes.find(node => node.id === selected)
  const flightFloor = surveyFlight?.docks?.[0]?.pad.floor
  const hasFormationTable = siteLayouts.some(layout => (flightFloor === undefined || layout.floor === flightFloor) &&
    layout.items.some(item => item.asset === formationTableAsset))
  const hasMicrogrid = siteLayouts.some(layout => layout.items.some(item => isMicrogridAsset(item.asset)))
  const hasUplink = siteLayouts.some(layout => layout.items.some(item => item.asset === surveyUplinkAsset))
  const hasSweepCourt = siteLayouts.some(layout => layout.items.some(item => item.asset === sweeperCourt))
  const hasChimes = !interior && siteLayouts.some(layout => layout.items.some(item => item.asset === windwardChimes))
  const hasBirdbath = !interior && siteLayouts.some(layout => layout.items.some(item => item.asset === finchBirdbath))
  return <div className="organization-map" ref={host} role="region" aria-label={worldWalk ? "3D world at eye level" : pedestrian?.eyeLevel ? "3D walkway at eye level" : formationView ? "3D flight formation" : "3D organization. Scroll to zoom, drag to orbit, double-click a building to enter. Use the tree for keyboard navigation."}>{problem && <p role="status">{problem}</p>}{!problem && assetError && <p role="status">{assetError}</p>}{!problem && !placeLibrary && (scopeRoom || siteAssets || nodes.some(node => node.kind !== 'agent')) && <div className="organization-map-empty" role="status"><strong>{assetError || 'Loading architecture assets…'}</strong></div>}{!problem && !hasPlaces && !siteEditor && <div className="organization-map-empty"><strong>Room to build.</strong><p>Tell your assistant what you want to build.</p></div>}{sceneTools && (outdoorLighting || hasChimes) && !problem && <details className="organization-scene-preview" key={scopeId} onKeyDown={event => {
    if (event.key !== 'Escape' || !event.currentTarget.open) return
    event.preventDefault()
    event.stopPropagation()
    event.currentTarget.open = false
    event.currentTarget.querySelector('summary')?.focus({ preventScroll: true })
  }}>
    <summary>Scene preview</summary>
    <div className="organization-map-atmosphere">{outdoorLighting && <><label className="organization-map-lighting">Lighting<select aria-label="Campus lighting" value={lightMode}
    onChange={event => setLightingChoice({ scope: scopeId, mode: event.currentTarget.value as CampusLighting })}>
    {Object.entries(campusLightingLabels).map(([mode, label]) => <option key={mode} value={mode}>{label}</option>)}
  </select></label>
    <label className="organization-map-lighting">Weather effects<select aria-label="Campus weather" value={weatherMode}
      onChange={event => setWeatherChoice({ scope: scopeId, mode: event.currentTarget.value as CampusWeather })}>
      {Object.entries(campusWeatherLabels).map(([mode, label]) => <option key={mode} value={mode}>{label}</option>)}
  </select></label></>}
    {hasChimes && <>
      <button type="button" className="quiet organization-map-chime-audio" aria-label="Chime audio" aria-pressed={chimeSound === 'on'}
        onClick={() => void toggleChimeSound()}>{chimeSound === 'on' ? 'Chimes on' : chimeSound === 'loading' ? 'Loading chimes…' : 'Chimes off'}</button>
      {chimeSound === 'error' && <span role="status" className="organization-map-chime-audio">Chime audio unavailable</span>}
    </>}
    </div>
  </details>}<div className="organization-map-controls"><button className="quiet" onClick={() => navigation.current?.fit()}>Fit this view</button>{selectedNode && <button className="quiet" onClick={() => { callbacks.current.onExplore?.(); navigation.current?.focus() }}>Focus selected</button>}{sceneTools && hasFormationTable && <button type="button" className="quiet" onClick={() => { callbacks.current.onExplore?.(); navigation.current?.focusTable() }}>Focus formation table</button>}{sceneTools && hasMicrogrid && <button type="button" className="quiet" onClick={() => { callbacks.current.onExplore?.(); navigation.current?.focusMicrogrid() }}>Focus microgrid</button>}{sceneTools && hasUplink && <button type="button" className="quiet" onClick={() => { callbacks.current.onExplore?.(); navigation.current?.focusUplink() }}>Focus uplink</button>}{sceneTools && hasSweepCourt && <button type="button" className="quiet" onClick={() => { callbacks.current.onExplore?.(); navigation.current?.focusSweepCourt() }}>Focus sweep court</button>}
  {sceneTools && hasChimes && <button type="button" className="quiet" onClick={() => { callbacks.current.onExplore?.(); navigation.current?.focusChimes() }}>Focus chimes</button>}
  {sceneTools && hasBirdbath && <button type="button" className="quiet" onClick={() => { callbacks.current.onExplore?.(); navigation.current?.focusBirdbath() }}>Focus birdbath</button>}
  {selectedNode && selectedNode.kind !== 'agent' && <button className="quiet" onClick={() => callbacks.current.onEnter(selectedNode.id)}>Enter selected place</button>}</div></div>
}
