import { DynamicDrawUsage, Group, InstancedMesh, Matrix4, Vector3 } from 'three'
import { packingInlet, packingOutfeed, packingStations, packingTray, planPackingLines, samplePackingTray } from '../shared/luma-orchard-packing.js'
import type { PackingStation } from '../shared/luma-orchard-packing.js'
import { siteKit } from '../shared/luma-site-kit.js'
import type { SiteLayout } from '../shared/society.js'
import { siteMountHeight } from './luma-site-layout.js'
import { bindOutdoorPose } from './luma-outdoor-ambient.js'
import type { PlaceLibrary } from './organization-place-models.js'

const liftJoints = {
  [packingInlet]: 'OrchardIntakeLift',
  [packingOutfeed]: 'OrchardCollectionLift',
} as const

export function makePackingLines(layouts: readonly SiteLayout[], library: PlaceLibrary, instances: readonly InstancedMesh[]) {
  const designs = planPackingLines(layouts)
  const templates = library.get(packingTray) ?? []
  if (!designs.length || !templates.length) return
  const group = new Group()
  group.name = 'Moving orchard harvest trays'
  const trayMeshes = templates.map(template => {
    const mesh = new InstancedMesh(template.geometry, template.material, designs.length)
    mesh.instanceMatrix.setUsage(DynamicDrawUsage)
    mesh.frustumCulled = false
    group.add(mesh)
    return mesh
  })
  const poses = new Map((Object.keys(packingStations) as PackingStation[]).flatMap(asset => {
    const rig = library.get(asset)?.[0]?.rig
    const meshes = instances.filter(mesh => mesh.userData.assetId === asset)
    const pose = rig && meshes.length ? bindOutdoorPose(rig, meshes) : undefined
    if (!rig || !pose) return []
    const lift = asset === packingInlet || asset === packingOutfeed ? pose.model.getObjectByName(liftJoints[asset]) : undefined
    return [[asset, { pose, lift, duration: rig.clip.duration, previous: new Map<number, number>() }]] as const
  }))
  const lines = designs.filter(line => line.stops.every(stop => poses.has(stop.asset)))
  if (!lines.length) {
    for (const mesh of trayMeshes) mesh.dispose()
    for (const unit of poses.values()) unit.pose.dispose()
    return
  }
  for (const mesh of trayMeshes) mesh.count = lines.length
  const actor = new Matrix4(), hidden = new Matrix4().makeScale(0, 0, 0)
  const width = Math.max(siteKit[packingTray].width, siteKit[packingTray].depth)
  const uniformScale = new Vector3(width, width, width)
  const phaseOffset = (slot: number) => slot * 2.6
  let seconds = 0, completed = 0, visible = 0
  let firstStage: string | undefined
  const firstPosition = new Vector3()

  function draw() {
    completed = visible = 0
    firstStage = undefined
    lines.forEach((line, slot) => {
      const elapsed = seconds + phaseOffset(slot)
      const cycle = elapsed % line.period
      const cargo = samplePackingTray(line, elapsed)
      completed += Math.floor(elapsed / line.period) - Math.floor(phaseOffset(slot) / line.period)
      let railHeight = cargo?.height
      for (const stop of line.stops) {
        const unit = poses.get(stop.asset)!
        const age = Math.min(unit.duration - .0001, Math.max(0, cycle - stop.start))
        const riding = cargo?.stop === stop && unit.lift
        if (unit.previous.get(stop.slot) !== age || riding) {
          unit.pose.mixer.setTime(age)
          unit.pose.apply(stop.slot)
          unit.previous.set(stop.slot, age)
        }
        // Sample the very same authored lift position for the crate and its platform.
        if (riding) railHeight = packingStations[stop.asset].tray[0][2] + riding.position.y
      }
      if (!cargo) {
        for (const mesh of trayMeshes) mesh.setMatrixAt(slot, hidden)
        return
      }
      const { floor, x, z, rotation, asset } = cargo.stop
      const turn = rotation * Math.PI / 2
      actor.makeRotationY(turn).scale(uniformScale).setPosition(
        x + cargo.travel * Math.sin(turn), floor * 7 + siteMountHeight + railHeight!, z + cargo.travel * Math.cos(turn))
      for (const mesh of trayMeshes) mesh.setMatrixAt(slot, actor)
      visible++
      if (slot === 0) {
        firstStage = packingStations[asset].kind === 'middle' ? asset.endsWith('washer') ? 'rinse' : 'inspect' : packingStations[asset].kind
        firstPosition.setFromMatrixPosition(actor)
      }
    })
    for (const mesh of trayMeshes) mesh.instanceMatrix.needsUpdate = true
  }
  draw()
  return {
    group, trayMeshes,
    get status() { return { lines: lines.length, visible, completed, seconds, stage: firstStage, tray: firstStage ? firstPosition.toArray() : undefined } },
    update(dt: number, animate = true) {
      if (!animate || dt <= 0) return false
      seconds += Math.min(.12, dt)
      draw()
      return true
    },
    dispose() {
      for (const mesh of trayMeshes) mesh.dispose()
      for (const unit of poses.values()) unit.pose.dispose()
    },
  }
}
