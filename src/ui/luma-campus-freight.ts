import { freightCargoMount, freightDockPose, planFreightRover } from './luma-rover-route.js'
import type { RoverCampus } from './luma-rover-route.js'
import type { CampusCrossing, RoverStop } from './luma-grounds.js'

export const freightShelf = { x: -1.025, y: .757 }
const groundInset = .03
const transferSeconds = 3.8
const turnSeconds = 1.15
const liftY = 1.005
const gripperReach = .414
const smooth = (n: number) => { const t = Math.max(0, Math.min(1, n)); return t * t * (3 - 2 * t) }
const mix = (a: number, b: number, t: number) => a + (b - a) * t
const mixYaw = (a: number, b: number, t: number) => a + Math.atan2(Math.sin(b - a), Math.cos(b - a)) * t

type Point = { x: number; y: number; z: number; yaw: number }
type RoverPose = ReturnType<NonNullable<ReturnType<typeof planFreightRover>>['sample']>
export type FreightStage = 'ready' | 'loading' | 'driving' | 'yielding' | 'unloading' | 'returning' | 'complete'
export type LiftPose = { slide: number; grip: number; yaw: number }
export type FreightFrame = {
  stage: FreightStage
  rover: RoverPose
  cargo: Point
  cargoOnRover: boolean
  destinationStocked: boolean
  lifting?: { id: string; pose: LiftPose }
  crossing?: { site: CampusCrossing; progress: number }
}
export type CampusFreightView = {
  docks: readonly RoverStop[]
  key: string
  advance: (seconds: number) => FreightFrame
  report: (frame: FreightFrame, reduced: boolean) => void
}

function onRover(rover: RoverPose): Point {
  return { x: rover.x + Math.sin(rover.yaw) * freightCargoMount.z, y: rover.y + freightCargoMount.y,
    z: rover.z + Math.cos(rover.yaw) * freightCargoMount.z, yaw: rover.yaw }
}

function dockCargo(dock: RoverStop, offset = freightShelf.x, height = freightShelf.y, yaw = dock.rotation): Point {
  return { x: dock.position.x + Math.cos(dock.rotation) * offset, y: dock.position.floor * 7 + groundInset + height,
    z: dock.position.z - Math.sin(dock.rotation) * offset, yaw }
}

function transfer(dock: RoverStop, rover: RoverPose, seconds: number, loading: boolean): { cargo: Point; pose: LiftPose } {
  const t = seconds / transferSeconds
  const tray = onRover(rover)
  const trayHeight = tray.y - dock.position.floor * 7 - groundInset
  const [startX, endX, startY, endY, startYaw, endYaw] = loading
    ? [freightShelf.x, 0, freightShelf.y, trayHeight, dock.rotation, rover.yaw]
    : [0, freightShelf.x, trayHeight, freightShelf.y, rover.yaw, dock.rotation]
  const lift = smooth(t / .26), slide = smooth((t - .26) / .34), lower = smooth((t - .60) / .24)
  const x = mix(startX, endX, slide)
  const y = t < .60 ? mix(startY, liftY, lift) : mix(liftY, endY, lower)
  const yaw = mixYaw(startYaw, endYaw, slide)
  const parked = smooth((t - .84) / .16)
  return { cargo: dockCargo(dock, x, y, yaw), pose: {
    slide: mix(x, freightShelf.x, parked), grip: mix(y + gripperReach, 1.161, parked), yaw: mixYaw(yaw - dock.rotation, 0, parked),
  } }
}

export function createCampusFreight(campus: RoverCampus, fromId: string, toId: string) {
  const source = campus.roverStops.get(fromId), destination = campus.roverStops.get(toId)
  const outbound = planFreightRover(campus, fromId, toId), inbound = planFreightRover(campus, toId, fromId)
  if (!source || !destination || !outbound || !inbound) return
  const depart = freightDockPose(source, false), receive = freightDockPose(destination, true)
  const reverse = freightDockPose(destination, false), returned = freightDockPose(source, true)
  const unloadAt = transferSeconds + outbound.duration
  const turnAt = unloadAt + transferSeconds
  const returnAt = turnAt + turnSeconds
  const duration = returnAt + inbound.duration
  let time = -1

  const frame = (): FreightFrame => {
    if (time < 0) return { stage: 'ready', rover: depart, cargo: dockCargo(source), cargoOnRover: false, destinationStocked: false }
    if (time < transferSeconds) {
      const task = transfer(source, depart, time, true)
      return { stage: 'loading', rover: depart, cargo: task.cargo, cargoOnRover: false, destinationStocked: false,
        lifting: { id: source.placeId, pose: task.pose } }
    }
    if (time < unloadAt) {
      const rover = outbound.sample(time - transferSeconds)
      return { stage: rover.phase === 'yielding' ? 'yielding' : 'driving', rover, cargo: onRover(rover), cargoOnRover: true,
        destinationStocked: false, crossing: outbound.crossing && rover.crossingProgress !== undefined ? { site: outbound.crossing, progress: rover.crossingProgress } : undefined }
    }
    if (time < turnAt) {
      const task = transfer(destination, receive, time - unloadAt, false)
      return { stage: 'unloading', rover: receive, cargo: task.cargo, cargoOnRover: false, destinationStocked: false,
        lifting: { id: destination.placeId, pose: task.pose } }
    }
    const cargo = dockCargo(destination)
    if (time >= duration) return { stage: 'complete', rover: returned, cargo, cargoOnRover: false, destinationStocked: true }
    if (time < returnAt) {
      const t = smooth((time - turnAt) / turnSeconds)
      return { stage: 'returning', rover: { ...receive, x: mix(receive.x, reverse.x, t), z: mix(receive.z, reverse.z, t),
        yaw: mixYaw(receive.yaw, reverse.yaw, t) }, cargo, cargoOnRover: false, destinationStocked: true }
    }
    const rover = inbound.sample(time - returnAt)
    return { stage: rover.phase === 'yielding' ? 'yielding' : 'returning', rover, cargo, cargoOnRover: false,
      destinationStocked: true, crossing: inbound.crossing && rover.crossingProgress !== undefined ? { site: inbound.crossing, progress: rover.crossingProgress } : undefined }
  }

  return {
    frame,
    duration,
    start() { if (time < 0 || time >= duration) time = 0 },
    stop() { time = -1 },
    advance(seconds: number) { if (time >= 0) time = Math.min(duration, time + Math.max(0, seconds)); return frame() },
  }
}
