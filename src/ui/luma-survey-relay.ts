import { createCampusSurvey, createSurveyTeams } from './luma-campus-survey.js'
import type { SurveyPlan, SurveyRelayStatus, SurveyStage, SurveyStatus } from './luma-campus-survey.js'
import type { FlightWind } from './luma-flight-weather.js'
import type { SurveySignal } from './luma-survey-fleet.js'
import type { SurveyUplinkSight } from './luma-survey-uplink.js'

const terrainControlRange = 25
const groundUplinkRange = 65
const relayCoverage = 53
const distance = (a: { x: number; z: number }, b: { x: number; z: number }) => Math.hypot(a.x - b.x, a.z - b.z)
const settled = (stage: SurveyStage) => stage === 'ready' || stage === 'charge' || stage === 'complete'

/** Campus sandbox links use horizontal range. A formation's pad offsets are retained throughout flight. */
export function createSurveyRelay(plan: SurveyPlan, wind: FlightWind, uplink?: SurveyUplinkSight['station']) {
  const relayPad = plan.pads.at(-1)!
  const teamPads = plan.pads.slice(0, -1)
  const teams = createSurveyTeams({ ...plan, pads: teamPads }, wind)
  const ground = uplink ?? { ...plan.controller, y: plan.pads[0].y + .65 }
  const sites = [plan.origin, ...plan.targets.map(site => ({ x: site.x + plan.origin.x, z: site.z + plan.origin.z }))]
  const footprint = Math.max(...teamPads.map(pad => distance(pad, plan.origin))) + .4
  const midpoint = (axis: 'x' | 'z') => (Math.min(...sites.map(site => site[axis])) + Math.max(...sites.map(site => site[axis]))) / 2
  const anchors = [{ x: midpoint('x'), z: midpoint('z') }, plan.origin,
    ...sites.slice(1).map(site => ({ x: (site.x + plan.origin.x)/2, z: (site.z + plan.origin.z)/2 }))]
  // Score both hops. Coverage of every waypoint plus the formation width also covers the straight legs between them.
  const ranked = anchors.map(point => ({ point, load: Math.max(distance(ground, point)/groundUplinkRange,
    ...sites.map(site => (distance(site, point) + footprint)/relayCoverage)) })).sort((a, b) => a.load-b.load)
  const [{ point, load }] = ranked
  const coverageGap = load > 1

  let active = false, teamsLaunched = false, cancelled = false, interrupted = false
  const teamsLanded = () => !teamsLaunched || teams.status.groups!.every(group => settled(group.stage))
  const relay = createCampusSurvey({ ...plan, pads: [relayPad], altitude: plan.altitude + 8.4,
    targets: [{ id: 'relay-station', name: 'Relay station', x: point.x - relayPad.x, z: point.z - relayPad.z }],
  }, 1, wind, 'relay', {
    clear: teamsLanded,
    otherFlightBudget: teams.maximumAirSeconds,
  }, () => teamsLaunched ? !teamsLanded() : !cancelled)

  const poses = [...teams.poses, ...relay.poses]
  const canLaunch = !coverageGap && relay.canLaunch && teams.canLaunch
  const complete = () => relay.stage === 'complete' && (!teamsLaunched || teams.status.stage === 'complete')
  function relayPhase(): SurveyRelayStatus['phase'] {
    if (!active) return 'ready'
    if (complete()) return 'complete'
    if (interrupted) return teamsLanded() ? 'returning' : 'interrupted'
    if (relay.onStation) return 'online'
    return relay.stage === 'launch' || relay.stage === 'survey' ? 'positioning' : 'returning'
  }
  function links(draw = false) {
    const signals: SurveySignal[] = []
    const signal = relay.poses[0]
    const uplink = relay.onStation && !interrupted && distance(signal, ground) <= groundUplinkRange
    let direct = 0, viaRelay = 0, disconnected = 0
    if (draw && uplink) signals.push({ from: ground, to: signal, relayed: true })
    for (const [index, drone] of teams.poses.entries()) {
      if (drone.y < teamPads[index].y + .05) continue
      if (distance(ground, drone) <= terrainControlRange) {
        direct++
        if (draw) signals.push({ from: ground, to: drone, relayed: false })
      } else if (uplink && distance(signal, drone) <= relayCoverage) {
        viaRelay++
        if (draw) signals.push({ from: signal, to: drone, relayed: true })
      } else disconnected++
    }
    return { signals, viaRelay, direct, disconnected }
  }
  function recover(lostLink: boolean) {
    cancelled = true
    interrupted ||= lostLink
    if (teamsLaunched) teams.recall()
    else relay.recall()
  }
  return {
    poses,
    formations: [...teams.formations, ...relay.formations],
    docks: [...teams.docks, ...relay.docks],
    canLaunch,
    coverageGap,
    windHold: relay.windHold || teams.windHold,
    get samples() { return teamsLaunched ? teams.samples : [] },
    get canRecall() { return active && !cancelled && (relay.stage === 'launch' || relay.stage === 'survey' || !teamsLanded()) },
    get signals() { return links(true).signals },
    get uplink(): SurveyUplinkSight | undefined {
      return uplink && { station: uplink, phase: relayPhase(), relay: relay.poses[0] }
    },
    get status(): SurveyStatus {
      const teamsStatus = teams.status
      const fleet = teamsLaunched ? teamsStatus : undefined
      const groups = fleet?.groups ?? teamsStatus.groups!.map(group => ({ ...group, stage: 'ready' as const,
        visited: [], airborne: 0, target: undefined, charge: 100, returnReason: undefined, holding: false }))
      const r = relay.status
      const group = { ...r, airframe: 'relay' as const, aircraft: 1, holding: relay.holding }
      const phase = relayPhase()
      const { direct, viaRelay, disconnected } = links()
      const stage = !active ? 'ready' : complete() ? 'complete' : !teamsLaunched && phase === 'positioning' ? 'launch'
        : cancelled && (!teamsLanded() || !settled(r.stage)) ? 'return'
        : fleet && !settled(fleet.stage) ? fleet.stage : !settled(r.stage) ? r.stage : 'charge'
      return { stage, airborne: r.airborne + (fleet?.airborne ?? 0), charge: Math.min(r.charge, fleet?.charge ?? 100),
        visited: fleet?.visited ?? [], groups: [...groups, group],
        relay: { phase, viaRelay, direct, disconnected, interrupted } }
    },
    launch() {
      if (!canLaunch || active && !complete()) return
      active = true
      cancelled = teamsLaunched = interrupted = false
      relay.launch()
    },
    recall() { if (active && !complete()) recover(false) },
    interrupt() { if (relay.onStation && teamsLaunched && !teamsLanded() && !cancelled) recover(true) },
    advance(seconds: number) {
      if (!active || !Number.isFinite(seconds) || seconds <= 0 || complete()) return
      for (let remaining = seconds; remaining > 0 && !complete();) {
        const step = Math.min(.05, remaining)
        remaining -= step
        relay.advance(step)
        if (teamsLaunched) {
          if (!cancelled && !teamsLanded() && (relay.status.returnReason === 'reserve' || links().disconnected > 0)) recover(true)
          teams.advance(step)
        } else if (relay.onStation && !cancelled) {
          teamsLaunched = true
          teams.launch()
        }
      }
    },
  }
}
