import { configuredFacade, isModularFacade, modularFootprint } from '../shared/luma-architecture-kit.js'
import type { SocietyNode } from '../shared/society.js'
import { isFlightYardAsset } from '../shared/luma-assets.js'
import { surveyPadKey } from './luma-flight-yard.js'
import type { flightYardLayout, SurveyDock } from './luma-flight-yard.js'
import type { SurveyDronePose } from './luma-survey-fleet.js'
import { nodePosition } from './organization-map-layout.js'
import { flightConditions, groundSpeed, maximumSurveyWind } from './luma-flight-weather.js'
import type { FlightWind } from './luma-flight-weather.js'
import { canopySweepAngle, surveyAirframes } from './luma-airframes.js'
import type { SurveyAirframe } from './luma-airframes.js'
import type { SurveyLivery } from '../shared/luma-survey-liveries.js'
import type { SurveySample, samplingTargets } from './luma-survey-samples.js'
import { coverageObservationSeconds, coverageTileCount, overCoverageTile } from './luma-coverage-grid.js'
import type { CoverageReading, CoverageTile } from './luma-coverage-grid.js'

type Point = { x: number; z: number }
type Yard = ReturnType<typeof flightYardLayout>
type Site = Point & { id: string; name: string; sampling?: boolean; water?: boolean; canopy?: boolean; tiles?: readonly CoverageTile[] }
export type SurveyStage = 'ready' | 'launch' | 'survey' | 'return' | 'charge' | 'complete'
export type SurveyStatus = {
  stage: SurveyStage
  airborne: number
  charge: number
  visited: readonly string[]
  target?: string
  returnReason?: 'recall' | 'reserve'
  groups?: readonly SurveyGroupStatus[]
  relay?: SurveyRelayStatus
  grid?: { recorded: number; cells: number }
}
export type SurveyGroupStatus = Omit<SurveyStatus, 'groups' | 'relay'> & { airframe: SurveyAirframe; aircraft: number; holding: boolean;
  yardId?: string; yardName?: string; livery?: SurveyLivery; field?: string }
export type SurveyRelayStatus = {
  phase: 'ready' | 'positioning' | 'online' | 'interrupted' | 'returning' | 'complete'
  viaRelay: number; direct: number; disconnected: number; interrupted: boolean
}

const origin = { x: 0, z: 0 }
const distance = (a: Point, b: Point) => Math.hypot(a.x - b.x, a.z - b.z)
const ease = (t: number) => t * t * (3 - 2 * t)
const scanSeconds = 1.5
const chargePerSecond = 11
const reserve = 16
export const campusSurveyLoopLimit = 8
const formationNames: Record<SurveyAirframe, string> = {
  survey: 'Survey team', scout: 'Scout team', relay: 'LUMA Link relay', kingfisher: 'Kingfisher team', skylark: 'Skylark team',
}

export function surveySites(nodes: readonly SocietyNode[], floor: number, yardId: string, center: Point, withinSector?: (site: Point) => boolean,
  stations: ReturnType<typeof samplingTargets> = []) {
  const remaining: Site[] = nodes.flatMap((node, index) => {
    if (node.kind === 'agent' || node.id === yardId || isFlightYardAsset(node.appearance?.asset)) return []
    const position = nodePosition(node, index, nodes.length)
    return position.floor === floor && (!withinSector || withinSector(position)) ? [{ id: node.id, name: node.name, ...position }] : []
  })
  remaining.push(...stations.filter(site => site.floor === floor && (!withinSector || withinSector(site))))
  const ordered: Site[] = []
  let current: Point = center
  while (remaining.length && ordered.length < campusSurveyLoopLimit) {
    remaining.sort((a, b) => distance(a, current) - distance(b, current) || a.id.localeCompare(b.id))
    const next = remaining.shift()!
    ordered.push(next)
    current = next
  }
  return [...ordered, ...remaining.sort((a, b) => distance(a, center) - distance(b, center) || a.id.localeCompare(b.id))]
}

/** The formation translates above the roof envelope of its campus loop. Pad offsets remain fixed in flight. */
export function planCampusSurvey(yard: Yard, sites: readonly Site[], nodes: readonly SocietyNode[], heights: ReadonlyMap<string, number>) {
  const points = [yard.apron, ...sites]
  const margin = Math.max(...yard.pads.map(pad => distance(pad, yard.apron))) + 9.5
  const minX = Math.min(...points.map(p => p.x)) - margin, maxX = Math.max(...points.map(p => p.x)) + margin
  const minZ = Math.min(...points.map(p => p.z)) - margin, maxZ = Math.max(...points.map(p => p.z)) + margin
  let altitude = yard.pads[0].y + 10
  let launchBlocked = false
  nodes.forEach((node, index) => {
    const { x, z, floor } = nodePosition(node, index, nodes.length)
    if (x < minX || x > maxX || z < minZ || z > maxZ) return
    const asset = node.appearance?.asset
    const facade = node.kind !== 'agent' && isModularFacade(asset) ? asset : undefined
    const height = facade ? configuredFacade(facade, node.appearance?.facadeModules).height
      : node.kind === 'agent' ? 3 : heights.get(node.id) ?? 7
    const roof = floor * 7 + height
    altitude = Math.max(altitude, roof + 3)
    const extent = node.kind === 'agent' ? 1 : node.kind === 'community' ? 9.5 : 5.5
    const { width, depth } = facade ? modularFootprint(facade, node.appearance?.rotation ?? 0) : { width: extent * 2, depth: extent * 2 }
    if (floor !== yard.apron.floor && roof > yard.pads[0].y && yard.pads.some(pad =>
      Math.abs(pad.x - x) < width / 2 + 1.15 && Math.abs(pad.z - z) < depth / 2 + 1.15)) launchBlocked = true
  })
  const targets: Site[] = sites.map(({ id, name, x, z, sampling, water, canopy, tiles }) => ({
    id, name, x: x - yard.apron.x, z: z - yard.apron.z, sampling, water, canopy, ...(tiles && { tiles }),
  }))
  return { pads: yard.pads, columns: yard.columns, altitude, targets, launchBlocked, origin: yard.apron, controller: yard.controller }
}

export type SurveyPlan = ReturnType<typeof planCampusSurvey>
export function surveyPlanAirframe(plan: SurveyPlan): SurveyAirframe {
  if (plan.targets.some(target => target.water)) return 'kingfisher'
  if (plan.targets.some(target => target.canopy)) return 'skylark'
  return plan.pads.length > 4 ? 'survey' : 'scout'
}

type Leg = { kind: 'lift' | 'travel' | 'observe' | 'station' | 'home' | 'hold' | 'land'; to: Point; duration: number }
type LandingSequence = { clear: () => boolean; otherFlightBudget: number }

export function createCampusSurvey(plan: SurveyPlan, aircraft: number, wind: FlightWind = flightConditions.calm.wind,
  airframe: SurveyAirframe = 'survey', landing?: LandingSequence, stayOnStation?: () => boolean) {
  const profile = surveyAirframes[airframe]
  const count = Math.min(plan.pads.length, Math.max(1, Math.trunc(aircraft) || 1))
  const rowDelay = .28
  const rows = Math.ceil(count / plan.columns)
  const climbSeconds = Math.max(2.5, (plan.altitude - plan.pads[0].y) / profile.climb)
  const verticalSeconds = climbSeconds + (rows - 1) * rowDelay
  const poses: SurveyDronePose[] = plan.pads.map((pad, slot) => ({ ...pad, airframe, rotorAngle: slot * .478 }))
  const formation = { id: airframe, name: formationNames[airframe], poses: poses.slice(0, count) }
  const visited: string[] = []
  const samples: SurveySample[] = []
  const fields = new Map<string, { id: string; tiles: boolean[]; recorded: number }>(plan.targets.flatMap(target => target.tiles ? [[target.id, {
    id: target.id, tiles: Array<boolean>(coverageTileCount).fill(false), recorded: 0,
  }]] as const : []))
  const coverage: readonly CoverageReading[] = [...fields.values()]
  const originPad = surveyPadKey(plan.pads[0])
  let stage: SurveyStage = 'ready', charge = 100, returnReason: SurveyStatus['returnReason']
  let leg: Leg | undefined, from = origin, offset = origin, elapsed = 0, airSeconds = 0, targetIndex = 0
  let yaw = plan.pads[0].yaw, startYaw = yaw, goalYaw = yaw
  const docks: SurveyDock[] = plan.pads.map((pad, index) => ({
    pad,
    get mode() {
      if (index >= count) return 'standby'
      if (stage === 'ready' || stage === 'complete') return 'ready'
      if (stage === 'survey' || stage === 'launch' && poses[index].y > pad.y + 2) return 'away'
      return stage
    },
    get charge() { return index < count ? charge : 0 },
  }))

  const activeTarget = () => plan.targets[targetIndex]
  const observationSeconds = (target: Site) => target.tiles ? coverageObservationSeconds : scanSeconds
  const windHold = wind.speed > maximumSurveyWind
  const flightDrain = profile.drain + wind.speed * wind.speed * .009
  function travelSeconds(from: Point, to: Point) {
    return Math.max(.6, distance(from, to) / groundSpeed(to.x - from.x, to.z - from.z, wind, profile.airspeed))
  }
  function landingBudget() {
    return landing && !landing.clear() ? Math.max(0, verticalSeconds + landing.otherFlightBudget + .1 - airSeconds) : 0
  }
  const canExplore = !plan.launchBlocked && !windHold && plan.targets.length > 0 &&
    (Math.max(travelSeconds(origin, plan.targets[0]) + travelSeconds(plan.targets[0], origin) + observationSeconds(plan.targets[0]) + verticalSeconds,
      landingBudget()) + verticalSeconds) * flightDrain <= 100 - reserve
  function begin(kind: Leg['kind'], to: Point, duration: number) {
    leg = { kind, to, duration }
    from = offset
    elapsed = 0
    startYaw = yaw
    goalYaw = kind === 'land' ? plan.pads[0].yaw : distance(from, to) > .01 ? Math.atan2(to.x - from.x, to.z - from.z) : yaw
  }
  function landOrHold() {
    if (landing && !landing.clear()) begin('hold', origin, .1)
    else begin('land', origin, verticalSeconds)
  }
  function goHome() {
    stage = 'return'
    if (distance(offset, origin) < .01) landOrHold()
    else begin('home', origin, travelSeconds(offset, origin))
  }
  function nextSite() {
    const target = activeTarget()
    if (!target || returnReason) { goHome(); return }
    const outbound = travelSeconds(offset, target)
    const required = (Math.max(outbound + observationSeconds(target) + travelSeconds(target, origin), landingBudget()) + verticalSeconds) * flightDrain + reserve
    if (charge < required) {
      returnReason = 'reserve'
      goHome()
      return
    }
    stage = 'survey'
    begin('travel', target, outbound)
  }
  function finishObservation() {
    const target = activeTarget()
    const reading = fields.get(target.id)
    if (!reading || reading.recorded === coverageTileCount) {
      visited.push(target.name)
      if (target.sampling) samples.push({ id: target.id, progress: 1, originPad })
    }
    targetIndex++
    nextSite()
  }
  function continueStation() {
    if (!stayOnStation?.()) { finishObservation(); return }
    const stationStep = .15
    const returnCharge = (stationStep + Math.max(travelSeconds(offset, origin), landingBudget()) + verticalSeconds) * flightDrain + reserve
    if (charge < returnCharge) { returnReason = 'reserve'; goHome(); return }
    begin('station', offset, stationStep)
  }
  function completeLeg(kind: Leg['kind']) {
    switch (kind) {
      case 'lift': nextSite(); break
      case 'travel': begin('observe', offset, observationSeconds(activeTarget())); break
      case 'observe':
        if (stayOnStation) continueStation()
        else finishObservation()
        break
      case 'station': continueStation(); break
      case 'home':
      case 'hold': landOrHold(); break
      case 'land': stage = 'charge'; leg = undefined; break
    }
  }
  function readCoverage() {
    const target = activeTarget()
    if (!target?.tiles) return
    const reading = fields.get(target.id)!
    for (let index = 0; index < count; index++) {
      const tile = target.tiles[index], pad = plan.pads[index]
      if (!tile || reading.tiles[tile.slot] || elapsed + 1e-8 < tile.completesAfter) continue
      if (!overCoverageTile({ x: pad.x + offset.x, z: pad.z + offset.z }, tile)) continue
      reading.tiles[tile.slot] = true
      reading.recorded++
    }
  }
  function positionAircraft() {
    const sensorAngle = leg?.kind === 'observe' && activeTarget()?.canopy ? canopySweepAngle(elapsed / leg.duration) : 0
    for (let slot = 0; slot < count; slot++) {
      const pad = plan.pads[slot], pose = poses[slot], row = Math.floor(slot / plan.columns)
      const climb = Math.max(0, Math.min(1, (elapsed - row * rowDelay) / climbSeconds))
      const descent = Math.max(0, Math.min(1, (elapsed - (rows - 1 - row) * rowDelay) / climbSeconds))
      const lift = leg?.kind === 'lift' ? ease(climb) : leg?.kind === 'land' ? 1 - ease(descent) : leg ? 1 : 0
      pose.x = pad.x + offset.x
      pose.z = pad.z + offset.z
      pose.y = pad.y + (plan.altitude + row * .48 - pad.y) * lift
      pose.yaw = leg ? yaw : pad.yaw
      pose.bank = leg?.kind === 'travel' || leg?.kind === 'home' ? .08 * Math.sin(Math.PI * elapsed / leg.duration) : 0
      pose.rotorAngle = (slot * .478 + airSeconds * 31) % (Math.PI * 2)
      if (airframe === 'skylark') pose.sensorAngle = sensorAngle
    }
  }

  return {
    poses,
    formations: [formation],
    docks,
    coverage,
    canLaunch: Boolean(canExplore),
    windHold,
    get samples() {
      const target = activeTarget()
      return leg?.kind === 'observe' && target?.sampling ? [...samples, { id: target.id, progress: elapsed / leg.duration }] : samples
    },
    maximumAirSeconds: (100 - reserve) / flightDrain,
    get stage() { return stage },
    get onStation() { return leg?.kind === 'station' },
    get holding() { return leg?.kind === 'hold' },
    get status(): SurveyStatus {
      return { stage, charge: Math.round(charge), airborne: poses.filter((pose, slot) => pose.y > plan.pads[slot].y + .05).length,
        target: stage === 'survey' ? activeTarget()?.name : undefined, visited: [...visited], returnReason,
        ...(coverage.length ? { grid: { recorded: coverage.reduce((sum, field) => sum + field.recorded, 0),
          cells: coverage.length * coverageTileCount } } : {}) }
    },
    launch() {
      if ((stage !== 'ready' && stage !== 'complete') || !canExplore) return
      visited.length = 0
      samples.length = 0
      for (const field of fields.values()) { field.tiles.fill(false); field.recorded = 0 }
      targetIndex = 0
      airSeconds = 0
      charge = 100
      returnReason = undefined
      stage = 'launch'
      begin('lift', origin, verticalSeconds)
    },
    recall() {
      if (stage !== 'launch' && stage !== 'survey') return
      returnReason = 'recall'
      if (stage === 'survey') goHome()
    },
    advance(seconds: number) {
      if ((!leg && stage !== 'charge') || !Number.isFinite(seconds) || seconds <= 0) return
      let remaining = seconds
      while (leg && remaining > 0) {
        const current = leg
        const used = Math.min(remaining, current.duration - elapsed)
        elapsed = Math.min(current.duration, elapsed + used)
        remaining -= used
        const fraction = ease(elapsed / current.duration)
        offset = { x: from.x + (current.to.x - from.x) * fraction, z: from.z + (current.to.z - from.z) * fraction }
        yaw = startYaw + Math.atan2(Math.sin(goalYaw - startYaw), Math.cos(goalYaw - startYaw)) * fraction
        charge = Math.max(0, charge - used * flightDrain)
        airSeconds += used
        if (current.kind === 'observe') readCoverage()
        if (elapsed === current.duration) completeLeg(current.kind)
      }
      if (stage === 'charge') {
        charge = Math.min(100, charge + remaining * chargePerSecond)
        if (charge >= 100) stage = 'complete'
      }
      positionAircraft()
    },
  }
}

/** The upper bank clears the apron first and lands after the lower bank is parked. */
export function createSurveyTeams(plan: SurveyPlan, wind: FlightWind) {
  const scoutPads = plan.pads.slice(8)
  const survey = createCampusSurvey({
    ...plan, pads: plan.pads.slice(0, 8), targets: plan.targets.filter((_, index) => index % 2 === 0),
  }, 8, wind)
  let active = false, surveyLaunched = false, skipSurvey = false
  const returned = (stage: SurveyStage) => stage === 'charge' || stage === 'complete'
  const scout = createCampusSurvey({
    ...plan, pads: scoutPads, altitude: plan.altitude + 3.8, targets: plan.targets.filter((_, index) => index % 2 === 1),
  }, scoutPads.length, wind, 'scout', {
    clear: () => skipSurvey || surveyLaunched && returned(survey.stage),
    otherFlightBudget: survey.maximumAirSeconds,
  })
  const poses = [...survey.poses, ...scout.poses]
  const canLaunch = survey.canLaunch && scout.canLaunch
  const complete = () => scout.stage === 'complete' && (!surveyLaunched || survey.stage === 'complete')
  return {
    poses,
    formations: [...survey.formations, ...scout.formations],
    docks: [...survey.docks, ...scout.docks],
    canLaunch,
    windHold: survey.windHold || scout.windHold,
    get samples() { return active ? [...scout.samples, ...(surveyLaunched ? survey.samples : [])] : [] },
    maximumAirSeconds: Math.max(scout.maximumAirSeconds, survey.maximumAirSeconds + 5),
    get status(): SurveyStatus {
      const upper = scout.status
      const lower = surveyLaunched ? survey.status : { airborne: 0, charge: 100, visited: [], stage: 'ready' } as const
      const states = [lower.stage, upper.stage]
      const stage = !active ? 'ready' : (['launch', 'survey', 'return', 'charge'] as const).find(phase => states.includes(phase)) ?? 'complete'
      return {
        stage, airborne: lower.airborne + upper.airborne, charge: Math.min(lower.charge, upper.charge),
        visited: [...lower.visited, ...upper.visited],
        groups: [{ ...lower, airframe: 'survey', aircraft: 8, holding: surveyLaunched && survey.holding },
          { ...upper, airframe: 'scout', aircraft: scoutPads.length, holding: scout.holding }],
      }
    },
    launch() {
      if (!canLaunch || (active && !complete())) return
      active = true
      surveyLaunched = false
      skipSurvey = false
      scout.launch()
    },
    recall() {
      if (!active) return
      if (!surveyLaunched) skipSurvey = true
      else survey.recall()
      scout.recall()
    },
    advance(seconds: number) {
      if (!active || !Number.isFinite(seconds) || seconds <= 0 || complete()) return
      // A common step keeps the launch and landing gates consistent across frame rates.
      for (let remaining = seconds; remaining > 0 && !complete();) {
        const step = Math.min(.05, remaining)
        remaining -= step
        scout.advance(step)
        if (surveyLaunched) survey.advance(step)
        else if (!skipSurvey && scout.stage === 'survey') { survey.launch(); surveyLaunched = true }
        else if (scout.stage === 'return') skipSurvey = true
      }
    },
  }
}
