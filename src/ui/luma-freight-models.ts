import { worldAssetUrl } from './world-asset-url.js'
import { Group, Vector3 } from 'three'
import { bundledModelLoader } from './bundled-model-loader.js'
import { assembleLumaRover, disposeRoverModels, poseRoverCrossing } from './luma-rover.js'
import { createAssetCharacter, loadCharacterLibrary, retainCharacterLibrary } from './agent-character-assets.js'
import { freightShelf } from './luma-campus-freight.js'
import type { FreightFrame } from './luma-campus-freight.js'
import type { RoverStop } from './luma-grounds.js'

export async function loadFreightModels(docks: readonly RoverStop[]) {
  const base = worldAssetUrl('luma-assets/')
  const loader = bundledModelLoader()
  const load = (name: string) => loader.loadAsync(new URL(name + '.glb', base).href)
  const results = await Promise.allSettled([
    load('freight-rover'), load('service-rover-wheel'), load('freight-lift'), load('freight-tote'), loadCharacterLibrary(),
  ] as const)
  const [body, wheels, lift, crate, crew] = results
  const sources = [body, wheels, lift, crate].flatMap(item => item.status === 'fulfilled' ? [item.value.scene] : [])
  if (body.status !== 'fulfilled' || wheels.status !== 'fulfilled' || lift.status !== 'fulfilled' || crate.status !== 'fulfilled' || crew.status !== 'fulfilled') {
    disposeRoverModels(sources)
    const failure = results.find(item => item.status === 'rejected')
    throw failure?.reason ?? new Error('The freight models could not load.')
  }
  const group = new Group()
  try {
    const rover = assembleLumaRover(body.value.scene, wheels.value.scene)
    const tote = crate.value.scene
    const lifts = docks.map(dock => {
      const rig = lift.value.scene.clone(true)
      rig.position.set(dock.position.x, dock.position.floor * 7 + .03, dock.position.z)
      rig.rotation.y = dock.rotation
      const bridge = rig.getObjectByName('FreightBridge'), hoist = rig.getObjectByName('FreightHoist')
      if (!bridge || !hoist) throw new Error('Transfer lift is missing its carriage or gripper.')
      group.add(rig)
      return { id: dock.placeId, bridge, hoist }
    })
    const technician = createAssetCharacter(crew.value, 'freight-pedestrian-crossing', { character: 'luma-field' })
    const releaseCrew = retainCharacterLibrary(crew.value)
    technician.figure.position.set(0, 0, 0)
    technician.figure.scale.setScalar(.57)
    technician.figure.visible = false
    group.add(rover.group, tote, technician.figure)

    const axis = new Vector3()
    let previousYaw: number | undefined
    return {
      group,
      update(frame: FreightFrame, seconds: number) {
        const { rover: pose, cargo, lifting, crossing } = frame
        const delta = previousYaw === undefined ? 0 : pose.yaw - previousYaw
        const turn = Math.atan2(Math.sin(delta), Math.cos(delta))
        previousYaw = pose.yaw
        rover.group.position.set(pose.x, pose.y, pose.z)
        rover.group.rotation.y = pose.yaw
        rover.update(pose.distance, Math.max(-.48, Math.min(.48, turn * 10)))
        tote.position.set(cargo.x, cargo.y, cargo.z)
        tote.rotation.y = cargo.yaw
        for (const { id, bridge, hoist } of lifts) {
          const working = lifting?.id === id ? lifting.pose : undefined
          bridge.position.x = hoist.position.x = working?.slide ?? freightShelf.x
          hoist.position.y = working?.grip ?? 1.161
          hoist.rotation.y = working?.yaw ?? 0
        }
        poseRoverCrossing(technician, crossing?.site, crossing?.progress, seconds, axis)
      },
      dispose() {
        technician.dispose()
        releaseCrew()
        disposeRoverModels(sources)
      },
    }
  } catch (cause) {
    disposeRoverModels(sources)
    throw cause
  }
}
