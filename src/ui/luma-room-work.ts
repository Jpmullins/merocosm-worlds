import { AnimationMixer, Color, Group, LoopOnce, Mesh, MeshBasicMaterial, PlaneGeometry, Vector3 } from 'three'
import type { CrewMotion } from '../shared/character-assets.js'
import { isLumaCharacter } from '../shared/character-assets.js'
import type { CharacterAssetId } from '../shared/character-assets.js'
import { isLumaConsole } from '../shared/luma-assets.js'
import type { LumaAssetId } from '../shared/luma-assets.js'
import type { SocietyNode } from '../shared/society.js'
import type { PlaceLibrary, PlaceRig } from './organization-place-models.js'
import { roomLayoutForPlace } from './luma-room-layout.js'
import { floorDistance, routeAcrossRoom } from './luma-room-routing.js'
import type { FloorPoint, RoomFootprint } from './luma-room-routing.js'
import { hasCompletedWork } from './agent-characters.js'

type Character = { assetId?: CharacterAssetId; motion: CrewMotion; touchPoint: (target: Vector3) => Vector3 | undefined }
type Worker = { station: Group; character: Character }
type Console = {
  stance: Vector3
  face: number
  pad: Mesh<PlaneGeometry, MeshBasicMaterial>
  rig?: ReturnType<typeof equipmentRig>
}
type Journey = {
  console: Console
  waypoints: FloorPoint[]
  phase: 'approach' | 'align' | 'work' | 'return'
  finished: boolean
}

const pace = 1.24
const silhouetteYaw = .12
const mint = new Color('#c9fce5')

function equipmentRig(rig: PlaceRig, at: Vector3, face: number, scale: Vector3, ambient = false) {
  const model = rig.model.clone()
  const centered = new Group()
  centered.position.copy(rig.origin).negate()
  centered.add(model)
  const group = new Group()
  group.position.copy(at)
  group.rotation.y = face
  group.scale.copy(scale).divideScalar(rig.footprint)
  group.add(centered)
  const mixer = new AnimationMixer(model)
  const cycle = mixer.clipAction(rig.clip)
  if (ambient) cycle.play()
  else cycle.setLoop(LoopOnce, 1)
  return {
    group,
    get running() { return cycle.isRunning() },
    get elapsed() { return mixer.time },
    operate() { if (!cycle.isRunning()) cycle.reset().play() },
    tick(seconds: number, enabled: boolean) {
      if (!enabled) { if (!ambient) cycle.stop(); return }
      if (cycle.isRunning()) mixer.update(seconds)
    },
    dispose() {
      mixer.stopAllAction()
      mixer.uncacheRoot(model)
    },
  }
}

function turnToward(group: Group, goal: number, dt: number) {
  const delta = Math.atan2(Math.sin(goal - group.rotation.y), Math.cos(goal - group.rotation.y))
  const maxTurn = dt * 5.8
  group.rotation.y += Math.max(-maxTurn, Math.min(maxTurn, delta))
  return Math.abs(delta) <= maxTurn
}

export function makeLumaRoomWork(room: SocietyNode, people: number, library: PlaceLibrary) {
  const parts = roomLayoutForPlace(room, people)
  if (!parts.some(part => isLumaConsole(part.asset) || library.get(part.asset)?.[0]?.ambient)) return undefined
  const group = new Group(), geometry = new PlaneGeometry(.258, .103)
  const origin = room.position ?? { x: 0, z: 0, floor: 0 }
  const rotation = (room.appearance?.rotation ?? 0) * Math.PI / 2
  const up = new Vector3(0, 1, 0)
  const furniture: RoomFootprint[] = [], consoles: Console[] = []
  const ambient: ReturnType<typeof equipmentRig>[] = []
  const riggedAssets = new Set<LumaAssetId>()
  for (const part of parts) {
    if (part.asset === 'luma/floor-deck' || part.asset === 'luma/reading-rug') continue
    const template = library.get(part.asset)?.[0]
    if (!template) continue
    const center = new Vector3(part.x, origin.floor * 7 + part.y + .03, part.z).applyAxisAngle(up, rotation)
    center.x += origin.x
    center.z += origin.z
    const face = rotation + part.rotation
    const dx = (Math.abs(Math.cos(face)) * template.width + Math.abs(Math.sin(face)) * template.depth) * part.width / 2 + .28
    const dz = (Math.abs(Math.sin(face)) * template.width + Math.abs(Math.cos(face)) * template.depth) * part.width / 2 + .28
    furniture.push({ minX: center.x - dx, maxX: center.x + dx, minZ: center.z - dz, maxZ: center.z + dz })
    const scale = new Vector3(part.width, part.height / template.height, part.width)
    if (template.ambient) {
      const fixture = equipmentRig(template.ambient, center, face, scale, true)
      ambient.push(fixture)
      riggedAssets.add(part.asset)
      group.add(fixture.group)
    }
    if (!isLumaConsole(part.asset) || !template.markers) continue
    const anchor = (name: string) => template.markers!.get(name)?.clone()
      .multiply(scale)
      .applyAxisAngle(up, face).add(center)
    const stance = anchor('LumaWorkStance'), touch = anchor('LumaWorkTouch')
    if (!stance || !touch) continue
    const material = new MeshBasicMaterial({ color: mint, transparent: true, opacity: .08, depthWrite: false })
    const pad = new Mesh(geometry, material)
    pad.rotation.set(-Math.PI / 2, face, 0, 'YXZ')
    pad.position.copy(touch)
    group.add(pad)
    const rig = template.rig && equipmentRig(template.rig, center, face, scale)
    if (rig) {
      riggedAssets.add(part.asset)
      group.add(rig.group)
    }
    consoles.push({ stance, face: face + Math.PI + silhouetteYaw, pad, rig })
  }
  if (!consoles.length && !ambient.length) { geometry.dispose(); return undefined }
  const floor = { minX: origin.x - 4.65, maxX: origin.x + 4.65, minZ: origin.z - 4.65, maxZ: origin.z + 4.65 }
  const journeys = new Map<string, Journey>()
  const acknowledging = new Set<string>()
  const available = new Set(consoles)
  const attempts = new Map<string, number>()
  let generation = 0
  const contact = new Vector3()

  function release(id: string) {
    const journey = journeys.get(id)
    attempts.delete(id)
    acknowledging.delete(id)
    if (!journey) return
    journey.console.pad.material.opacity = .08
    available.add(journey.console)
    journeys.delete(id)
    ++generation
  }

  function reserve(id: string, point: FloorPoint) {
    if (attempts.get(id) === generation) return
    attempts.set(id, generation)
    const choices = [...available].sort((a, b) => floorDistance(point, a.stance) - floorDistance(point, b.stance))
    for (const console of choices) {
      const waypoints = routeAcrossRoom(point, console.stance, floor, furniture)
      if (!waypoints) continue
      const journey: Journey = { console, waypoints, phase: 'approach', finished: false }
      available.delete(console)
      journeys.set(id, journey)
      return journey
    }
  }

  return {
    group,
    riggedAssets,
    release,
    has(id: string) { return journeys.has(id) },
    get walking() { return [...journeys.values()].filter(journey => journey.phase === 'approach' || journey.phase === 'return').length },
    get operating() { return [...journeys.values()].filter(journey => journey.phase === 'work').length },
    get consoleCount() { return consoles.length },
    get activeEquipment() { return consoles.filter(console => console.rig?.running).length },
    get ambience() { return ambient.length ? { fixtures: ambient.length, elapsed: ambient[0].elapsed } : undefined },
    tickEquipment(seconds: number, enabled: boolean) {
      for (const console of consoles) console.rig?.tick(seconds, enabled)
      for (const fixture of ambient) fixture.tick(seconds, enabled)
    },
    update(id: string, worker: Worker, home: Vector3, status: string | undefined, enabled: boolean, dt: number): CrewMotion | undefined {
      const { station, character } = worker
      const here = station.position
      if (!enabled || !isLumaCharacter(character.assetId) || home.y !== origin.floor * 7 + .22) {
        release(id)
        station.rotation.y = 0
        return
      }
      const running = status === 'running'
      if (acknowledging.has(id)) {
        if (!running && character.motion === 'Acknowledge') return 'Acknowledge'
        acknowledging.delete(id)
      }
      if (!running) attempts.delete(id)
      const journey = journeys.get(id) ?? (running ? reserve(id, here) : undefined)
      if (!journey) return
      journey.finished = hasCompletedWork(status)
      if (!running && journey.phase !== 'return') {
        const waypoints = routeAcrossRoom(here, home, floor, furniture)
        if (!waypoints) { release(id); station.rotation.y = 0; return }
        journey.waypoints = waypoints
        journey.phase = 'return'
        journey.console.pad.material.opacity = .08
      }
      if (journey.phase === 'work') {
        const touch = character.touchPoint(contact)
        const proximity = touch ? Math.max(0, 1 - touch.distanceTo(journey.console.pad.position) / .19) : 0
        journey.console.pad.material.opacity = .24 + .63 * proximity
        if (proximity >= .26) journey.console.rig?.operate()
        return 'Operate'
      }
      if (journey.phase === 'align') {
        if (turnToward(station, journey.console.face, dt)) journey.phase = 'work'
        return 'Idle'
      }
      const point = journey.waypoints[0]
      if (point) {
        const distance = floorDistance(here, point)
        if (distance > .016) {
          const facing = Math.atan2(point.x - here.x, point.z - here.z) + silhouetteYaw
          if (!turnToward(station, facing, dt)) return 'Idle'
          const step = Math.min(distance, pace * dt)
          here.x += (point.x - here.x) * step / distance
          here.z += (point.z - here.z) * step / distance
          return 'Walk'
        }
        here.x = point.x
        here.z = point.z
        journey.waypoints.shift()
      }
      if (!journey.waypoints.length) {
        if (journey.phase === 'approach') journey.phase = 'align'
        else if (turnToward(station, 0, dt)) {
          release(id)
          if (journey.finished && !running) {
            acknowledging.add(id)
            return 'Acknowledge'
          }
        }
      }
      return 'Idle'
    },
    dispose() {
      for (const console of consoles) {
        console.pad.material.dispose()
        console.rig?.dispose()
      }
      for (const fixture of ambient) fixture.dispose()
      geometry.dispose()
    },
  }
}
