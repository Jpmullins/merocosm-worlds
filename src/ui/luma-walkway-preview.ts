import { BufferGeometry, Group, Line, LineDashedMaterial, Mesh, MeshBasicMaterial, RingGeometry, Vector3 } from 'three'
import type { Scene } from 'three'
import { createAssetCharacter, loadCharacterLibrary, retainCharacterLibrary } from './agent-character-assets.js'
import type { CharacterLibrary } from './agent-character-assets.js'
import type { CharacterAssetId, CrewMotion } from '../shared/character-assets.js'
import { advancePedestrianRoute, ferryBoardingLimit, pedestrianBeltSpeed, pedestrianFerryAt, pedestrianLiftAt, samplePedestrianRoute } from '../shared/luma-pedestrian-route.js'
import type { PedestrianRoute } from '../shared/luma-pedestrian-route.js'

export type WalkPhase = 'loading' | 'walking' | 'riding' | 'ferry' | 'waiting' | 'paused' | 'still' | 'arrived' | 'unavailable'
export type WalkReport = { phase: WalkPhase; metres: number }
export type WalkwayPreview = { route: PedestrianRoute; character: CharacterAssetId; metres: number; paused: boolean; follow: boolean; frameOnStart?: boolean; eyeLevel?: boolean;
  report: (status: WalkReport) => void }

export function makeWalkwayPreview(scene: Scene, frameRoute: (route: PedestrianRoute) => void) {
  const layer = new Group(), figure = new Group()
  const lineMaterial = new LineDashedMaterial({ color: '#278b73', dashSize: .26, gapSize: .20, toneMapped: false, depthWrite: false })
  const trail = new Line(new BufferGeometry(),lineMaterial)
  const ring = new RingGeometry(.23,.32,36)
  const start = new Mesh(ring,new MeshBasicMaterial({ color: '#3ab789', toneMapped: false, depthWrite: false }))
  const finish = new Mesh(ring,new MeshBasicMaterial({ color: '#dc9350', toneMapped: false, depthWrite: false }))
  for (const marker of [start,finish]) marker.rotation.x = -Math.PI / 2
  layer.add(trail,start,finish,figure)
  layer.visible = false
  scene.add(layer)

  let current: WalkwayPreview | undefined, actor: ReturnType<typeof createAssetCharacter> | undefined
  let library: CharacterLibrary | undefined, release: (() => void) | undefined
  let pending = false, failed = false, disposed = false, reported = '', settle = 0, generation = 0
  let pose: ReturnType<typeof samplePedestrianRoute> | undefined
  function report(phase: WalkPhase) {
    if (!current) return
    const metres = Math.floor(current.metres * 2) / 2
    const key = `${phase}:${metres}`
    if (key !== reported) { reported = key; current.report({ phase, metres: phase === 'arrived' ? current.metres : metres }) }
  }
  function releaseActor() {
    if (actor) { figure.remove(actor.figure); actor.dispose(); actor = undefined }
  }
  function adopt(next: WalkwayPreview | undefined) {
    current = next
    reported = ''
    failed = false
    settle = .32
    pending = false
    generation++
    releaseActor()
    release?.()
    release = undefined
    library = undefined
    pose = undefined
    layer.visible = !!next && !next.eyeLevel
    if (!next || next.eyeLevel) return
    const { route } = next
    const points = route.points.map(point => new Vector3(point.x,point.y+.03,point.z))
    trail.geometry.dispose()
    trail.geometry = new BufferGeometry().setFromPoints(points)
    trail.computeLineDistances()
    start.position.copy(points[0]); finish.position.copy(points[points.length - 1])
    if (next.frameOnStart !== false) frameRoute(route)
  }

  return {
    update(next: WalkwayPreview | undefined, seconds: number, reduceMotion: boolean, ferryReady?: (key: string, bank: 1 | -1) => boolean) {
      const changed = current !== next
      if (changed) adopt(next)
      if (!next) return changed
      const limit = ferryBoardingLimit(next.route,next.metres,ferryReady)
      const phase = (): WalkPhase => next.metres >= next.route.length ? 'arrived' : reduceMotion ? 'still' : next.paused ? 'paused'
        : next.metres >= limit ? 'waiting' : pedestrianFerryAt(next.route,next.metres) ? 'ferry'
          : pedestrianLiftAt(next.route,next.metres) ? 'riding' : 'walking'
      if (next.eyeLevel) {
        if (!reduceMotion && !next.paused) next.metres = advancePedestrianRoute(next.route, next.metres, Math.min(.05, seconds), 1.52, limit)
        report(phase())
        return changed
      }
      if (!library) {
        if (failed) { report('unavailable'); return changed }
        if (!pending) {
          pending = true
          const request = generation
          void loadCharacterLibrary([next.character]).then(result => {
            if (disposed || generation !== request) return
            pending = false
            library = result
            release = retainCharacterLibrary(result)
          }, () => {
            if (disposed || generation !== request) return
            pending = false
            failed = true
          })
        }
        report('loading')
        return changed
      }
      const added = !actor
      const courier = next.character === 'luma-courier'
      const arrival: CrewMotion = courier ? 'Hold cargo' : next.character === 'luma-guide' ? 'Guide' : 'Idle'
      if (!actor) {
        actor = createAssetCharacter(library,'luma-walkway-preview',{ character: next.character })
        actor.figure.position.set(0,0,0)
        actor.figure.scale.setScalar(.72)
        if (courier) {
          actor.setMotion('Hold cargo', 0)
          actor.tick(0)
        }
        actor.figure.traverse(object => { if (object instanceof Mesh) object.castShadow = object.receiveShadow = true })
        figure.add(actor.figure)
      }
      const previous = next.metres
      const arrived = previous >= next.route.length
      const active = !reduceMotion && !next.paused && !arrived
      const step = Math.min(.05,seconds)
      if (active) next.metres = advancePedestrianRoute(next.route,previous,step,courier ? 1.24 : 1.52,limit)
      const finished = next.metres >= next.route.length
      const riding = pedestrianLiftAt(next.route,next.metres) || pedestrianFerryAt(next.route,next.metres) || next.metres >= limit
      if (!pose || next.metres !== previous) {
        pose = samplePedestrianRoute(next.route,next.metres)
        figure.position.set(pose.x,pose.y+.004,pose.z)
        figure.rotation.y = pose.yaw + .12
      }
      if (!reduceMotion && !next.paused && (active || settle > 0)) {
        if (!finished) actor.setMotion(riding ? courier ? 'Hold cargo' : 'Idle' : courier ? 'Carry' : 'Walk')
        else if (!arrived || added) {
          actor.setMotion(arrival)
          if (arrival === 'Guide') settle += library.get(next.character)?.motions?.get(arrival)?.duration ?? 0
        }
        actor.tick(step)
        if (finished) settle -= step
      }
      report(phase())
      return changed || added || active || (!reduceMotion && !next.paused && settle > 0)
    },
    get pose() { return actor && pose ? { ...pose, metres: current?.metres, motion: actor.motion, character: actor.assetId } : undefined },
    get beltSpeed() { return current && pedestrianBeltSpeed(current.route, current.metres) },
    dispose() {
      disposed = true
      scene.remove(layer)
      releaseActor()
      release?.()
      trail.geometry.dispose(); lineMaterial.dispose(); ring.dispose(); start.material.dispose(); finish.material.dispose()
    },
  }
}
