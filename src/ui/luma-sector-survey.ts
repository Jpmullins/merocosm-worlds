import type { SocietyNode } from '../shared/society.js'
import { sectorLiveries } from '../shared/luma-survey-liveries.js'
import { campusSurveyLoopLimit, createCampusSurvey, planCampusSurvey, surveyPlanAirframe, surveySites } from './luma-campus-survey.js'
import type { SurveyGroupStatus, SurveyStatus } from './luma-campus-survey.js'
import type { flightYardLayout } from './luma-flight-yard.js'
import type { FlightWind } from './luma-flight-weather.js'
import type { samplingTargets } from './luma-survey-samples.js'
import { assignCoverageField, coverageTileCount } from './luma-coverage-grid.js'
import type { CoverageField } from './luma-coverage-grid.js'

export type SurveyBase = { id: string; name: string; layout: ReturnType<typeof flightYardLayout> }
const clearance = 1.48
export const rangeYardCount = 4

export function planSectorSurvey(first: SurveyBase, second: SurveyBase, nodes: readonly SocietyNode[], obstacles: readonly SocietyNode[], heights: ReadonlyMap<string, number>,
  stations: ReturnType<typeof samplingTargets> = []) {
  const a = first.layout.apron, b = second.layout.apron
  const span = Math.hypot(b.x-a.x, b.z-a.z)
  if (!span || a.floor !== b.floor) return undefined
  const x = (b.x-a.x)/span, z = (b.z-a.z)/span
  const midpoint = { x: (a.x+b.x)/2, z: (a.z+b.z)/2 }
  const projection = (point: { x: number; z: number }) => (point.x-midpoint.x)*x + (point.z-midpoint.z)*z
  const firstMargin = Math.max(...first.layout.pads.map(pad => projection(pad) - projection(a))) + clearance
  const secondMargin = Math.max(...second.layout.pads.map(pad => projection(b) - projection(pad))) + clearance
  const padBounds = [-span/2 + firstMargin, span/2 - secondMargin]
  const siteProjections = surveySites(nodes, a.floor, first.id, a, undefined, stations).map(projection)
  let earliest = Infinity, latest = -Infinity
  for (const value of siteProjections) {
    earliest = Math.min(earliest, value)
    latest = Math.max(latest, value)
  }
  // Shift the divider only as much as needed to give both yards a site, within the limits set by the pads.
  const low = Math.max(padBounds[0], earliest + firstMargin)
  const high = Math.min(padBounds[1], latest - secondMargin)
  const divider = low <= high ? Math.max(low, Math.min(high, 0)) : 0
  const groups = [first, second].map((base, index) => {
    const direction = index === 0 ? -1 : 1
    const center = base.layout.apron
    const margin = index === 0 ? firstMargin : secondMargin
    const eligible = (point: { x: number; z: number }) => direction*(projection(point)-divider) >= margin - 1e-8
    const sites = surveySites(nodes, center.floor, base.id, center, eligible, stations).slice(0, campusSurveyLoopLimit)
    return { id: base.id, name: base.name, padCount: base.layout.pads.length, sites, separated: eligible(center),
      plan: planCampusSurvey(base.layout, sites, obstacles, heights) }
  })
  // The joint corridor is a strip of empty air. Translations between allowed waypoints stay in
  // their half-plane even at the edges of the formation, including vertical climbs and returns.
  const sectorsClear = groups.every(group => group.separated)
  const siteCount = groups.reduce((sum, group) => sum + group.sites.length, 0)
  return { groups, sectorsClear, siteCount }
}

export function planSurveyRange(bases: readonly SurveyBase[], nodes: readonly SocietyNode[], obstacles: readonly SocietyNode[], heights: ReadonlyMap<string, number>,
  stations: ReturnType<typeof samplingTargets>, fields?: readonly CoverageField[]) {
  if (bases.length !== rangeYardCount || new Set(bases.map(base => base.id)).size !== rangeYardCount ||
    bases.some(base => base.layout.apron.floor !== bases[0].layout.apron.floor)) return
  const groups = bases.map(base => {
    const center = base.layout.apron
    const boundaries = bases.filter(other => other.id !== base.id).map(other => {
      const dx = other.layout.apron.x - center.x, dz = other.layout.apron.z - center.z
      const distance = Math.hypot(dx, dz)
      if (distance === 0) return undefined
      const project = (point: { x: number; z: number }) => ((point.x - center.x) * dx + (point.z - center.z) * dz) / distance
      const reach = Math.max(...base.layout.pads.map(project))
      return { project, limit: distance / 2 - reach - clearance }
    })
    // The outline is convex. Every point on a route between allowed centers stays within it,
    // and the projected pad offsets leave an empty strip between formations.
    const eligible = (point: { x: number; z: number }) => boundaries.every(edge => edge && edge.project(point) <= edge.limit + 1e-8)
    const candidates = fields ? fields.flatMap(field => {
      const tiles = eligible(field) && assignCoverageField(base, field)
      return tiles ? [{ ...field, name: base.name.replace(/ survey hub$/i, '') + ' coverage field', sampling: true, tiles }] : []
    }).sort((a, b) => Math.hypot(a.x - center.x, a.z - center.z) - Math.hypot(b.x - center.x, b.z - center.z) ||
      a.id.localeCompare(b.id)) : surveySites(nodes, center.floor, base.id, center, eligible, stations)
    const instruments = candidates.filter(site => site.sampling)
    const sites = (instruments.length ? instruments : candidates).slice(0, fields ? 1 : campusSurveyLoopLimit)
    return { id: base.id, name: base.name, padCount: base.layout.pads.length, sites, separated: eligible(center),
      field: fields ? sites[0]?.id : undefined,
      plan: planCampusSurvey(base.layout, sites, obstacles, heights) }
  })
  return { groups, sectorsClear: groups.every(group => group.separated), siteCount: groups.reduce((sum, group) => sum + group.sites.length, 0) }
}

type SectorSurveyPlan = NonNullable<ReturnType<typeof planSectorSurvey> | ReturnType<typeof planSurveyRange>>

export function createSectorSurvey(layout: SectorSurveyPlan, wind: FlightWind) {
  const liveries = sectorLiveries(layout.groups.map(group => group.id))
  const crews = layout.groups.map(group => {
    const airframe = surveyPlanAirframe(group.plan)
    const simulation = createCampusSurvey(group.plan, group.padCount, wind, airframe)
    const livery = liveries.get(group.id)!
    for (const pose of simulation.poses) pose.livery = livery
    return { ...group, airframe, simulation, livery }
  })
  const canLaunch = layout.sectorsClear && crews.every(crew => crew.simulation.canLaunch)
  const coverage = crews.flatMap(({ simulation }) => simulation.coverage)
  return {
    poses: crews.flatMap(crew => crew.simulation.poses),
    formations: crews.map(({ id, name, simulation, livery }) => ({ id, name, livery, poses: simulation.formations[0].poses })),
    docks: crews.flatMap(crew => crew.simulation.docks),
    coverage,
    canLaunch,
    windHold: crews.some(crew => crew.simulation.windHold),
    get samples() { return crews.flatMap(crew => crew.simulation.samples) },
    get canRecall() { return crews.some(({ simulation }) => ['launch', 'survey'].includes(simulation.stage) && !simulation.status.returnReason) },
    get status(): SurveyStatus {
      const groups: SurveyGroupStatus[] = crews.map(crew => ({ ...crew.simulation.status, airframe: crew.airframe,
        aircraft: crew.padCount, holding: crew.simulation.holding, yardId: crew.id, yardName: crew.name, livery: crew.livery,
        field: 'field' in crew ? crew.field : undefined }))
      const stage = (['launch', 'survey', 'return', 'charge', 'ready'] as const).find(phase => groups.some(group => group.stage === phase)) ?? 'complete'
      return { stage, airborne: groups.reduce((sum, group) => sum + group.airborne, 0), charge: Math.min(...groups.map(group => group.charge)),
        visited: groups.flatMap(group => group.visited), groups,
        ...(coverage.length ? { grid: { recorded: coverage.reduce((sum, field) => sum + field.recorded, 0),
          cells: coverage.length * coverageTileCount } } : {}) }
    },
    launch() {
      if (!canLaunch || crews.some(({ simulation }) => simulation.stage !== 'ready' && simulation.stage !== 'complete')) return
      for (const { simulation } of crews) simulation.launch()
    },
    recall() { for (const { simulation } of crews) simulation.recall() },
    advance(seconds: number) { for (const { simulation } of crews) simulation.advance(seconds) },
  }
}
