import {
  AnimationMixer, BufferAttribute, BufferGeometry, CatmullRomCurve3, Color, DoubleSide,
  DynamicDrawUsage, Group, Mesh, ShaderMaterial, Vector3,
} from 'three'
import type { SiteLayout, SiteProp } from '../shared/society.js'
import transfer from '../shared/luma-harbor-transfer.json' with { type: 'json' }
import saltglass from '../shared/luma-saltglass.json' with { type: 'json' }
import { siteKit } from '../shared/luma-site-kit.js'
import type { PlaceRig } from './organization-place-models.js'

export const harborSkiff = 'luma/saltglass-survey-skiff'
export const harborDock = 'luma/saltglass-service-dock'
export const harborInlet = 'luma/saltglass-inlet'
const { width, depth } = saltglass.cuts[harborInlet]
const { course, hull, sampleFraction, seconds } = saltglass.skiff
const { berth, outbound, sampling, homeward } = seconds
export const skiffLapSeconds = berth + outbound + sampling + homeward
const capacity = 2
const up = new Vector3(0, 1, 0)
export type HarborRoute = { course: CatmullRomCurve3; floor: number; dock: SiteProp }
export type HarborSkiffFrame = { route: HarborRoute; run: ReturnType<typeof sampleSkiffRun>; time: number; cassette: Vector3; yaw: number }
const cassetteSeat = new Vector3().fromArray(transfer.boatSeat)

export function harborSkiffRoutes(layouts: readonly SiteLayout[]) {
  const boats: HarborRoute[] = []
  const claimed = new Set<string>()
  const p = new Vector3(), tangent = new Vector3()
  const pier = siteKit[harborDock]
  for (const { floor, items } of layouts) for (const dock of items) {
    if (dock.asset !== harborDock) continue
    const turn = dock.rotation * Math.PI / 2
    const points = course.map(([x, z]) => new Vector3(x, 0, z))
    const relative = new CatmullRomCurve3(points, true)
    const candidate = items.find(item => {
      if (item.asset !== harborInlet || claimed.has(floor + '/' + item.id)) return false
      const basinWidth = item.rotation % 2 ? depth : width, basinDepth = item.rotation % 2 ? width : depth
      for (let step = 0; step < 96; step++) {
        const distance = step / 96
        relative.getPointAt(distance, p)
        relative.getTangentAt(distance, tangent)
        // The raised sampling arm extends farther outboard on the port side.
        p.x -= tangent.z * hull.portOffset
        p.z += tangent.x * hull.portOffset
        const reach = Math.abs(tangent.x) * hull.halfLength + Math.abs(tangent.z) * hull.halfBeam
        const span = Math.abs(tangent.z) * hull.halfLength + Math.abs(tangent.x) * hull.halfBeam
        if (Math.abs(p.x) <= pier.width / 2 + reach && Math.abs(p.z) <= pier.depth / 2 + span) return false
        p.applyAxisAngle(up, turn)
        const [xReach, zReach] = dock.rotation % 2 ? [span, reach] : [reach, span]
        if (Math.abs(p.x + dock.x - item.x) + xReach > basinWidth / 2 - .55 ||
            Math.abs(p.z + dock.z - item.z) + zReach > basinDepth / 2 - .55) return false
      }
      return true
    })
    if (!candidate) continue
    claimed.add(floor + '/' + candidate.id)
    const offset = new Vector3(dock.x, 0, dock.z)
    for (const point of points) point.applyAxisAngle(up, turn).add(offset)
    boats.push({ course: new CatmullRomCurve3(points, true), floor, dock })
    if (boats.length === capacity) return boats
  }
  return boats
}

const ease = (t: number) => t * t * (3 - 2 * t)
const acceleration = (t: number) => 6 * t * (1 - t)

export function sampleSkiffRun(time: number) {
  const laps = Math.floor(time / skiffLapSeconds)
  let local = time - laps * skiffLapSeconds
  if (local < berth) return { stage: 'moored', progress: 0, speed: 0, probe: 0, laps } as const
  local -= berth
  if (local < outbound) {
    const t = local / outbound
    return { stage: 'outbound', progress: ease(t) * sampleFraction, speed: acceleration(t) * sampleFraction / outbound, probe: 0, laps } as const
  }
  local -= outbound
  if (local < sampling) return { stage: 'sampling', progress: sampleFraction, speed: 0, probe: local / sampling, laps } as const
  const t = (local - sampling) / homeward
  return { stage: 'returning', progress: sampleFraction + ease(t) * (1 - sampleFraction),
    speed: acceleration(t) * (1 - sampleFraction) / homeward, probe: 0, laps } as const
}

// The hull and the wake ride the same two wave components as the tidal water surface.
export function harborWaterHeight(time: number, x: number, z: number) {
  return saltglass.tide + Math.sin(.74 * x + 1.34 * z - time * 1.72) * .025 +
    Math.sin(-1.68 * x + .37 * z - time * 2.25) * .016
}

function makeSkiffWake(route: HarborRoute) {
  const segments = 10, vertices = (segments + 1) * 4
  const geometry = new BufferGeometry()
  const position = new BufferAttribute(new Float32Array(vertices * 3), 3).setUsage(DynamicDrawUsage)
  const trail = new Float32Array(vertices * 2), indices: number[] = []
  for (let row = 0; row <= segments; row++) for (let edge = 0; edge < 4; edge++) {
    const i = row * 4 + edge
    trail.set([edge % 2, row / segments], i * 2)
    if (row < segments && edge % 2 === 0) indices.push(i, i + 1, i + 4, i + 1, i + 5, i + 4)
  }
  geometry.setIndex(indices)
  geometry.setAttribute('position', position)
  geometry.setAttribute('uv', new BufferAttribute(trail, 2))
  const material = new ShaderMaterial({
    transparent: true, depthWrite: false, side: DoubleSide,
    uniforms: { strength: { value: 0 }, time: { value: 0 }, tint: { value: new Color('#d8eee5') } },
    vertexShader: `
      varying vec2 wake;
      void main() {
        wake = uv;
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.);
      }
    `,
    fragmentShader: `
      uniform float strength;
      uniform float time;
      uniform vec3 tint;
      varying vec2 wake;
      void main() {
        float edge = .19 + .54 * pow(max(0.,sin(wake.x * 3.14159)),1.4);
        float lacing = .47 + .32*sin(wake.y * 70. - time*4.1 + wake.x*4.1)
                            + .18*sin(wake.y*116. + wake.x*6. - time*6.2);
        float fade = smoothstep(0.,.15,wake.y) * (1. - smoothstep(.35,1.,wake.y));
        gl_FragColor = vec4(tint, edge*lacing*fade*strength);
        #include <colorspace_fragment>
      }
    `,
  })
  const mesh = new Mesh(geometry, material)
  mesh.name = 'Tideglass skiff wake'
  mesh.frustumCulled = false
  const point = new Vector3(), tangent = new Vector3()
  const length = route.course.getLength()
  return {
    mesh,
    update(progress: number, speed: number, time: number) {
      mesh.visible = speed * length > .14
      if (!mesh.visible) return
      material.uniforms.strength.value = Math.min(.88, speed * length * .46)
      material.uniforms.time.value = time
      for (let row = 0; row <= segments; row++) {
        const fade = row / segments
        const behind = Math.max(0, progress - (hull.halfLength + fade * 3.65) / length)
        route.course.getPointAt(behind, point)
        route.course.getTangentAt(behind, tangent)
        for (let edge = 0; edge < 4; edge++) {
          const offset = (edge < 2 ? -1 : 1) * (.23 + fade * .37 + (edge % 2) * (.08 + fade * .16))
          const x = point.x + tangent.z * offset, z = point.z - tangent.x * offset
          position.setXYZ(row * 4 + edge, x, route.floor * 7 + harborWaterHeight(time, x, z) + .025, z)
        }
      }
      position.needsUpdate = true
    },
    dispose() { geometry.dispose(); material.dispose() },
  }
}

export function makeHarborSkiffs(rig: PlaceRig, routes: readonly HarborRoute[]) {
  if (!routes.length) return
  const group = new Group()
  group.name = 'Tideglass harbor patrol'
  const boats = routes.flatMap(route => {
    const model = rig.model.clone()
    const waterline = model.getObjectByName('SkiffWaterline')
    if (!waterline) return []
    // The authored waterline is the hull and rotation origin, even though the glTF is floor-aligned.
    model.position.sub(waterline.getWorldPosition(new Vector3()))
    const hull = new Group()
    hull.add(model)
    const wake = makeSkiffWake(route)
    group.add(hull, wake.mesh)
    const mixer = new AnimationMixer(model)
    mixer.clipAction(rig.clip).play()
    const frame: HarborSkiffFrame = { route, run: sampleSkiffRun(0), time: 0, cassette: new Vector3(), yaw: 0 }
    return [{ model, hull, mixer, wake, route, probe: -1, frame }]
  })
  if (!boats.length) return
  const frames = boats.map(boat => boat.frame)
  const point = new Vector3(), tangent = new Vector3()
  let last = -1, lead = sampleSkiffRun(0)
  function update(time: number) {
    if (last === time) return
    last = time
    for (const [i, boat] of boats.entries()) {
      const local = time + i * 8.2
      const run = sampleSkiffRun(local)
      const { hull, mixer, wake, route, frame } = boat
      route.course.getPointAt(run.progress, point)
      route.course.getTangentAt(run.progress, tangent)
      const length = route.course.getLength()
      const lift = route.floor * 7 + harborWaterHeight(time, point.x, point.z) + run.speed * length * .018
      hull.position.set(point.x, lift, point.z)
      hull.rotation.set(.030 * Math.sin(time * 1.54) - run.speed * length * .021,
        Math.atan2(tangent.x, tangent.z), .034 * Math.sin(time * 1.16 + i), 'YXZ')
      frame.run = run
      frame.time = local
      frame.cassette.copy(cassetteSeat).applyQuaternion(hull.quaternion).add(hull.position)
      frame.yaw = hull.rotation.y
      if (run.probe !== boat.probe) {
        mixer.setTime(run.probe * rig.clip.duration)
        boat.probe = run.probe
      }
      wake.update(run.progress, run.speed, time)
      if (!i) lead = run
    }
  }
  update(0)
  return {
    group, frames,
    get status() { return { count: boats.length, ...lead, time: last, position: boats[0].hull.position.toArray() } },
    update,
    dispose() {
      for (const { mixer, model, wake } of boats) {
        mixer.stopAllAction()
        mixer.uncacheRoot(model)
        wake.dispose()
      }
    },
  }
}
