import { worldAssetUrl } from './world-asset-url.js'
import { AnimationMixer, CubicBezierCurve3, Group, Mesh, Vector3 } from 'three'
import type { BufferGeometry, Material, Scene } from 'three'
import { bundledModelLoader } from './bundled-model-loader.js'
import type { WorldHandoff } from '../shared/world-work.js'

type Endpoint = (placeId: string) => Vector3 | undefined

function release(model: Group) {
  const geometries = new Set<BufferGeometry>(), materials = new Set<Material>()
  model.traverse(object => {
    if (!(object instanceof Mesh)) return
    geometries.add(object.geometry)
    for (const material of [object.material].flat()) materials.add(material)
  })
  for (const geometry of geometries) geometry.dispose()
  for (const material of materials) material.dispose()
}

export function makeLumaCourier(scene: Scene, endpoint: Endpoint) {
  const craft = new Group()
  craft.rotation.order = 'YXZ'
  craft.scale.setScalar(1.2)
  craft.visible = false
  let closed = false, loading = false, unavailable = false
  let model: Group | undefined, mixer: AnimationMixer | undefined
  let flight: { curve: CubicBezierCurve3; route: WorldHandoff; started: number; duration: number } | undefined
  const pending: WorldHandoff[] = []
  const heading = new Vector3()

  async function load() {
    loading = true
    try {
      const path = worldAssetUrl('luma-assets/courier.glb').href
      const asset = await bundledModelLoader().loadAsync(new URL(path, document.baseURI).href)
      if (closed) { release(asset.scene); return }
      model = asset.scene
      mixer = new AnimationMixer(model)
      for (const clip of asset.animations) mixer.clipAction(clip).play()
      craft.add(model)
      scene.add(craft)
    } catch {
      pending.length = 0
      unavailable = true
    } finally {
      loading = false
    }
  }

  function start(route: WorldHandoff, now: number) {
    const from = endpoint(route.fromPlaceId), to = endpoint(route.toPlaceId)
    if (!from || !to) return
    const distance = from.distanceTo(to)
    if (distance < .1) return
    const height = Math.max(from.y, to.y) + Math.min(12, 4 + distance * .16)
    const departure = from.clone().lerp(to, .18)
    const approach = from.clone().lerp(to, .79)
    departure.y = height
    approach.y = height
    flight = {
      curve: new CubicBezierCurve3(from, departure, approach, to),
      route, started: now, duration: Math.min(6, 3.1 + distance * .07),
    }
    craft.visible = true
  }

  function clear() {
    pending.length = 0
    flight = undefined
    craft.visible = false
  }

  return {
    enqueue(routes: readonly WorldHandoff[]) {
      if (unavailable) return
      for (const route of routes) {
        if (route.fromPlaceId !== route.toPlaceId && endpoint(route.fromPlaceId) && endpoint(route.toPlaceId)) {
          pending.push(route)
          if (pending.length > 2) pending.shift()
        }
      }
      if (pending.length && !model && !loading) void load()
    },
    tick(now: number, dt: number) {
      if (!model) return
      if (flight && now - flight.started >= flight.duration) {
        craft.visible = false
        flight = undefined
      }
      if (!flight && pending.length) start(pending.shift()!, now)
      if (!flight) return
      const time = (now - flight.started) / flight.duration
      const progress = time * time * (3 - 2 * time)
      flight.curve.getPoint(progress, craft.position)
      flight.curve.getTangent(progress, heading)
      craft.rotation.set(-heading.y * .22, Math.atan2(heading.x, heading.z), Math.sin(time * 2 * Math.PI) * .13)
      mixer?.update(dt)
    },
    clear,
    get inFlight() { return flight?.route.kind },
    dispose() {
      closed = true
      clear()
      scene.remove(craft)
      if (!model) return
      mixer?.stopAllAction()
      mixer?.uncacheRoot(model)
      release(model)
    },
  }
}
