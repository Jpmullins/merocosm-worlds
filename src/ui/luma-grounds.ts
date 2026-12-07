import type { LumaLandscapeAsset } from '../shared/luma-assets.js'
import { isFlightYardAsset, isLumaFacade } from '../shared/luma-assets.js'
import { isModularFacade, modularFacades, modularFootprint } from '../shared/luma-architecture-kit.js'
import type { SocietyNode } from '../shared/society.js'
import { nodePosition } from './organization-map-layout.js'
import { fieldApronHeight, fieldOutpostFootprint, flightApronHeight, flightApronSurface, flightYardLayout, surveyHubApronHeight, surveyHubDoorX, surveyHubFootprint, surveyPadHeight, surveyPadWidth, weatherStationClearance } from './luma-flight-yard.js'
import { campusTramLines, tramStationFootprint } from './luma-tram-route.js'

export type GroundRect = { x: number; z: number; floor: number; width: number; depth: number }
export type WeatherPlacement = GroundRect & { owner: string; rotation: number }
export type FieldBeaconPlacement = NonNullable<ReturnType<typeof flightYardLayout>['beacon']> & { owner: string }
export type GardenPart = {
  asset: LumaLandscapeAsset
  owner: string
  position: { x: number; z: number; floor: number }
  width: number
  height: number
  rotation: number
  elevation?: number
  decorativeFootprint?: GroundRect
}

export type GroundPoint = { x: number; z: number }
type Point = GroundPoint
type GroundPosition = Point & { floor: number }
export type CampusCrossing = { position: GroundPosition; rotation: number }
export type CampusRoute = { from: string; to: string; segments: GroundRect[]; points: GroundPosition[]; crossing?: CampusCrossing }
export type RoverStop = { placeId: string; position: GroundPosition; rotation: number }
type Plot = { node: SocietyNode; position: Point & { floor: number }; box: GroundRect }
type Court = { plot: Plot; center: Point; rotation: number }
const walkWidth = 2.05
const doorX = {
  'luma/research-hall': -.75, 'luma/studio-hall': .21, 'luma/commons-hall': 0,
  'luma/greenhouse': 0, 'luma/supply-depot': 2.73, 'luma/observatory': 0, 'luma/flight-hangar': -3.478, 'luma/field-operations': 0,
  'luma/survey-hub': surveyHubDoorX,
}
const distance = (a: Point, b: Point) => Math.abs(a.x - b.x) + Math.abs(a.z - b.z)

function overlaps(a: GroundRect, b: GroundRect, margin = 0) {
  return a.floor === b.floor && Math.abs(a.x - b.x) < (a.width + b.width) / 2 + margin &&
    Math.abs(a.z - b.z) < (a.depth + b.depth) / 2 + margin
}

function walk(a: Point, b: Point, floor: number, width = walkWidth): GroundRect {
  return { x: (a.x + b.x) / 2, z: (a.z + b.z) / 2, width: Math.abs(a.x - b.x) + width,
    depth: Math.abs(a.z - b.z) + width, floor }
}

function align(plot: Plot, x: number, z: number) {
  const turn = plot.node.appearance?.rotation ?? 0
  const [dx, dz] = [[x, z], [z, -x], [-x, -z], [-z, x]][turn]
  return { x: plot.position.x + dx, z: plot.position.z + dz, floor: plot.position.floor }
}

function approach(court: Court, other: Point, obstacles: GroundRect[]) {
  const a = court.center
  const floor = court.plot.position.floor
  const x = Math.sign(other.x - a.x) || 1, z = Math.sign(other.z - a.z) || 1
  const exits = [{ x: a.x + 3*x, z: a.z }, { x: a.x, z: a.z + 2*z }, { x: a.x - 3*x, z: a.z }]
  return [a, ...exits].filter(point => !obstacles.some(box => overlaps(walk(a, point, floor), box)))
}

function connect(from: Court, to: Court, floorPlots: GroundRect[]) {
  const floor = from.plot.position.floor
  const vicinity = walk(from.center, to.center, floor, 30)
  const obstacles = floorPlots.filter(box => overlaps(vicinity, box))
  let best: Pick<CampusRoute, 'points' | 'segments'> | undefined
  let shortest = Infinity
  const blocked = (part: GroundRect) => obstacles.some(box => overlaps(part, box, .08))
  const entrancesA = approach(from, to.center, obstacles)
  const entrancesB = approach(to, from.center, obstacles)

  function tryRoute(points: Point[]) {
    const segments = []
    const centerline = [{ ...points[0], floor }]
    let length = 0
    for (let i = 1; i < points.length; i++) {
      const span = distance(points[i - 1], points[i])
      if (span < .001) continue
      length += span
      segments.push(walk(points[i - 1], points[i], floor))
      centerline.push({ ...points[i], floor })
    }
    if (!segments.length || length >= shortest || segments.some(blocked)) return
    best = { segments, points: centerline }
    shortest = length
  }

  for (const a of entrancesA) for (const b of entrancesB) {
    tryRoute([from.center, a, { x: a.x, z: b.z }, b, to.center])
    tryRoute([from.center, a, { x: b.x, z: a.z }, b, to.center])
  }
  if (best) return best
  // Reuse the edges of adjacent footprints as candidate detours when both elbows are blocked.
  for (const box of obstacles) for (const side of [-1, 1]) {
    const x = box.x + side * (box.width / 2 + walkWidth / 2 + .3)
    const z = box.z + side * (box.depth / 2 + walkWidth / 2 + .3)
    tryRoute([from.center, { x, z: from.center.z }, { x, z: to.center.z }, to.center])
    tryRoute([from.center, { x: from.center.x, z }, { x: to.center.x, z }, to.center])
  }
  return best
}

export function lumaGrounds(nodes: SocietyNode[], water: readonly GroundRect[] = []) {
  const plazas: GroundRect[] = [], walks: GroundRect[] = [], garden: GardenPart[] = []
  const aprons: GroundRect[] = []
  const flightYards = new Map<string, ReturnType<typeof flightYardLayout>>()
  const weatherStations: WeatherPlacement[] = []
  const fieldBeacons: FieldBeaconPlacement[] = []
  const routes: CampusRoute[] = []
  const courts: Court[] = []
  const floors = new Map<number, GroundRect[]>()
  for (const cut of water) {
    const floor = floors.get(cut.floor) ?? []
    floor.push(cut)
    floors.set(cut.floor,floor)
  }
  const plots: Plot[] = nodes.map((node, index) => {
    const position = nodePosition(node, index, nodes.length)
    const asset = node.appearance?.asset
    const facade = isLumaFacade(asset)
    const broad = node.kind === 'community' || node.appearance?.layout === 'district' && !node.appearance.asset
    const rotation = node.appearance?.rotation ?? 0
    const turn = rotation % 2
    const max = node.kind === 'agent' ? 2.7 : broad ? 18.3 : facade ? 9.15 : 10.92
    const min = facade ? 6.56 : max
    const box = asset === 'luma/tram-station' ? tramStationFootprint(position, rotation)
      : asset === 'luma/field-outpost' ? fieldOutpostFootprint(position, rotation)
        : asset === 'luma/survey-hub' ? surveyHubFootprint(position, rotation)
        : isModularFacade(asset) ? { ...position, ...modularFootprint(asset, rotation) }
        : { ...position, width: turn ? min : max, depth: turn ? max : min }
    const blockers = floors.get(box.floor) ?? []
    blockers.push(box)
    floors.set(box.floor, blockers)
    return { node, position, box }
  })
  // Reserve the detailed campus treatment for a bounded set of places in each map view.
  const decorated = plots.filter(plot => isLumaFacade(plot.node.appearance?.asset) || isModularFacade(plot.node.appearance?.asset)).slice(0, 32)
  const yards = plots.filter(plot => plot.node.kind !== 'agent' && isFlightYardAsset(plot.node.appearance?.asset)).slice(0, 32)
  for (const plot of yards) {
    const { floor } = plot.position
    const asset = plot.node.appearance?.asset
    const style = asset === 'luma/survey-hub' ? 'hub' : asset === 'luma/field-outpost' ? 'outpost' : 'hangar'
    const yard = flightYardLayout(plot.position, plot.node.appearance?.rotation, style)
    const { apron, apronAsset, pads, controller, rotation, beacon } = yard
    if (floors.get(floor)!.some(box => (!beacon || box !== plot.box) && overlaps(apron, box, .14))) continue
    floors.get(floor)!.push(apron)
    aprons.push(apron)
    const owner = plot.node.id
    flightYards.set(owner, yard)
    garden.push({ owner, asset: apronAsset, position: apron, width: apron.assetWidth,
      height: style === 'hub' ? surveyHubApronHeight : style === 'outpost' ? fieldApronHeight : flightApronHeight, rotation })
    if (beacon) fieldBeacons.push({ ...beacon, owner })
    for (const position of pads) garden.push({ owner, asset: 'luma/survey-charge-pad', position,
      width: surveyPadWidth, height: surveyPadHeight, rotation, elevation: flightApronSurface })
    garden.push({ owner, asset: 'luma/flight-controller', position: controller,
      width: .545, height: 1.129, rotation, elevation: flightApronSurface })
  }
  // Aprons have priority over instruments when several saved yards share a floor.
  for (const [owner, yard] of flightYards) {
    const blockers = floors.get(yard.apron.floor)!
    const station = yard.weatherSites.map(site => ({ ...site, width: weatherStationClearance, depth: weatherStationClearance, owner, rotation: yard.rotation }))
      .find(site => !blockers.some(box => overlaps(site, box, .15)))
    if (!station) continue
    weatherStations.push(station)
    blockers.push(station)
  }
  const tramLines = campusTramLines(nodes, [...plots.map(({ node, box }) => ({ ...box, owner: node.id })), ...water, ...aprons, ...weatherStations])
  for (const line of tramLines) floors.get(line.track.floor)!.push(line.track)
  for (const plot of decorated) {
    const asset = plot.node.appearance!.asset
    const modular = isModularFacade(asset) ? modularFacades[asset] : undefined
    const door = modular?.entrance ?? (isLumaFacade(asset) ? { x: doorX[asset], z: asset === 'luma/survey-hub' ? 4.23 : 3.73 } : undefined)
    if (!door) continue
    const airfield = isFlightYardAsset(asset)
    const center = modular ? align(plot, door.x, door.z + 2.28) : align(plot, airfield ? door.x : 0, 5.5)
    const swap = (plot.node.appearance?.rotation ?? 0) % 2
    const plazaWidth = modular ? 3.35 : airfield ? 2.24 : 8.22
    const rect = { ...center, width: swap ? 3.6 : plazaWidth, depth: swap ? plazaWidth : 3.6 }
    const threshold = { ...align(plot, door.x, door.z + (modular ? .56 : 0)),
      width: swap ? 1.2 : 2.27, depth: swap ? 2.27 : 1.2 }
    const otherPlots = floors.get(plot.position.floor)!.filter(box => box !== plot.box)
    if (otherPlots.some(box => overlaps(rect, box) || overlaps(threshold, box))) continue
    const rotation = (plot.node.appearance?.rotation ?? 0) * Math.PI / 2
    courts.push({ plot, center, rotation })
    plazas.push(rect, threshold)
  }

  const parent = new Map(courts.map(court => [court, court]))
  function root(court: Court): Court {
    let member = court
    while (parent.get(member) !== member) member = parent.get(member)!
    return member
  }
  const neighbors = courts.flatMap((from, index) => courts.slice(index + 1)
    .filter(to => from.plot.position.floor === to.plot.position.floor && distance(from.center, to.center) < 72)
    .map(to => ({ from, to, length: distance(from.center, to.center) })))
    .sort((a, b) => a.length - b.length)
  for (const { from, to } of neighbors) {
    const a = root(from), b = root(to)
    if (a === b) continue
    const route = connect(from, to, floors.get(from.plot.position.floor)!)
    if (!route) continue
    routes.push({ from: from.plot.node.id, to: to.plot.node.id, ...route })
    walks.push(...route.segments)
    parent.set(a, b)
  }

  const occupied: GroundRect[] = []
  function place(owner: string, asset: LumaLandscapeAsset, position: GardenPart['position'], width: number,
    height: number, rotation: number, breadth: number, checkPaving = true) {
    const swapped = Math.abs(Math.sin(rotation)) > .5
    const footprint = { ...position, width: swapped ? width * breadth : width, depth: swapped ? width : width * breadth }
    if (floors.get(position.floor)?.some(box => overlaps(footprint, box, .19)) ||
      occupied.some(rect => overlaps(footprint, rect, .18)) ||
      (checkPaving && [...plazas, ...walks].some(rect => overlaps(footprint, rect, .2)))) return false
    occupied.push(footprint)
    const decorativeFootprint = asset === 'luma/rover-transfer-bay' || asset === 'luma/campus-crossing' ? undefined : footprint
    garden.push({ owner, asset, position, width, height, rotation, decorativeFootprint })
    return true
  }

  const roverStops = new Map<string, RoverStop>()
  for (const { plot, rotation } of courts) {
    if (plot.node.appearance?.asset !== 'luma/supply-depot') continue
    const position = align(plot, -2.68, 5.5)
    if (place(plot.node.id, 'luma/rover-transfer-bay', position, 3.18, 1.88, rotation, .834, false)) {
      roverStops.set(plot.node.id, { placeId: plot.node.id, position, rotation })
    }
  }
  const crossed = new Set<string>()
  for (const route of routes) {
    const depot = [route.from, route.to].find(id => roverStops.has(id) && !crossed.has(id))
    if (!depot) continue
    const candidates = [...route.segments].filter(segment => Math.max(segment.width, segment.depth) >= 8)
      .sort((a, b) => Math.max(b.width, b.depth) - Math.max(a.width, a.depth))
    for (const segment of candidates) {
      const alongX = segment.width > segment.depth
      const position = { x: segment.x, z: segment.z, floor: segment.floor }
      const footprint = { ...position, width: alongX ? 1.70 : 3.93, depth: alongX ? 3.93 : 1.70 }
      if (plazas.some(plaza => overlaps(footprint, plaza, .2)) ||
        walks.some(walkway => walkway !== segment && overlaps(footprint, walkway, .16))) continue
      const rotation = alongX ? Math.PI / 2 : 0
      if (place(depot, 'luma/campus-crossing', position, 3.93, .489, rotation, 1.70 / 3.93, false)) {
        route.crossing = { position, rotation }
        crossed.add(depot)
        break
      }
    }
  }

  const pavilions = new Set<number>()
  for (const route of routes) for (const segment of route.segments) {
    if (pavilions.has(segment.floor) || Math.max(segment.width, segment.depth) < 9) continue
    const horizontal = segment.width > segment.depth
    for (const side of [1, -1]) {
      const position = { x: segment.x + (horizontal ? 0 : side*3.8), z: segment.z + (horizontal ? side*3.8 : 0), floor: segment.floor }
      if (place(route.from, 'luma/garden-pavilion', position, 6.4, 3.2, horizontal ? 0 : Math.PI / 2, .75)) {
        const door = {
          x: position.x - (horizontal ? 0 : side * 2.5),
          z: position.z - (horizontal ? side * 2.5 : 0),
        }
        walks.push(walk(segment, door, segment.floor, 2))
        pavilions.add(segment.floor)
        break
      }
    }
  }
  for (const { plot, rotation } of courts) {
    const owner = plot.node.id
    for (const dx of [-3.75, 3.75]) place(owner, 'luma/path-light', align(plot, dx, 6.77), .39, .73, rotation, 1, false)
    for (const [x, z, angle] of [[6.07, .75, Math.PI / 2], [-6.06, .75, Math.PI / 2], [0, -5.31, 0]]) {
      if (place(owner, 'luma/rain-garden', align(plot, x, z), 4.49, 1.17, angle + rotation, .44)) break
    }
    for (const [side, asset, width, height] of [
      [-1, 'luma/serviceberry-tree', 4.7, 5.08], [1, 'luma/apricot-tree', 4.26, 3.77],
    ] as const) for (const [x, z] of [[7.48, -3.68], [5.13, -6.53], [7.91, 4.28]]) {
      if (place(owner, asset, align(plot, side*x, z), width, height, 0, .94)) break
    }
    for (const side of [-1, 1]) {
      const meadow = side < 0 ? -2.4 : 2.4
      for (const [x, z] of [[meadow, 8.18], [meadow, -4.39], [side * 6.6, 4.9]]) {
        if (place(owner, 'luma/meadow-strip', align(plot, x, z), 3.24, .77, rotation, .4)) break
      }
    }
  }
  return { plazas, walks, routes, garden, aprons, roverStops, flightYards, weatherStations, tramLines, fieldBeacons,
    footprints: plots.map(plot => plot.box) }
}

export function keepWalkwaysClear(campus: ReturnType<typeof lumaGrounds> | undefined, walkways: readonly GroundRect[]) {
  if (!campus || !walkways.length) return campus
  const garden = campus.garden.filter(({ decorativeFootprint }) =>
    !decorativeFootprint || !walkways.some(walkway => overlaps(decorativeFootprint, walkway, .18)))
  return garden.length === campus.garden.length ? campus : { ...campus, garden }
}
