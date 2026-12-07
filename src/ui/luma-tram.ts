import { worldAssetUrl } from './world-asset-url.js'
import { Group, InstancedMesh, Mesh, Object3D, Texture } from 'three'
import type { Material } from 'three'
import { lumaAssetFiles } from '../shared/luma-assets.js'
import { bundledModelLoader } from './bundled-model-loader.js'
import { tramEndClearance, tramTrackModuleLength } from './luma-tram-route.js'
import type { TramLine, TramPose } from './luma-tram-route.js'
import { boardingGateAsset, makeTramPlatforms, platformSignalAsset } from './luma-tram-platform.js'
import type { PlatformService } from './luma-tram-platform.js'

const sides = ['Left', 'Right'] as const
const ends = ['Front', 'Rear'] as const

function releaseTramModels(...groups: Group[]) {
  const geometries = new Set<Mesh['geometry']>(), materials = new Set<Material>(), textures = new Set<Texture>()
  for (const group of groups) group.traverse(object => {
    if (!(object instanceof Mesh)) return
    geometries.add(object.geometry)
    for (const material of [object.material].flat()) materials.add(material)
    if (object instanceof InstancedMesh) object.dispose()
  })
  for (const geometry of geometries) geometry.dispose()
  for (const material of materials) {
    for (const value of Object.values(material)) if (value instanceof Texture) textures.add(value)
    material.dispose()
  }
  for (const texture of textures) texture.dispose()
}

export async function loadCampusTrams(lines: readonly TramLine[]) {
  const base = worldAssetUrl('luma-assets/')
  const loader = bundledModelLoader()
  const results = await Promise.allSettled((['luma/campus-tram', 'luma/tram-track', boardingGateAsset, platformSignalAsset] as const)
    .map(id => loader.loadAsync(new URL(lumaAssetFiles[id], base).href)))
  const models = results.map(result => result.status === 'fulfilled' ? result.value.scene : undefined)
  const [car, rail, gate, signal] = models
  try {
    if (!car || !rail) throw new Error('The tram car or rail modules are unavailable.')
    const fixtures = gate && signal ? { gate, signal } : undefined
    const scene = makeCampusTrams(car, rail, lines, fixtures)
    if (!fixtures) releaseTramModels(...[gate, signal].filter(model => model !== undefined))
    return scene
  } catch (error) {
    releaseTramModels(...models.filter(model => model !== undefined))
    throw error
  }
}

export function makeCampusTrams(car: Group, rail: Group, lines: readonly TramLine[], fixtures?: { gate: Group; signal: Group }) {
  const group = new Group()
  const trams = new Map(lines.map(line => {
    const body = car.clone(true)
    body.name = 'Campus tram ' + line.id
    const doors = sides.flatMap(side => ends.map(end => {
      const pivot = body.getObjectByName('Door' + side + end)
      if (!pivot) throw new Error(`Missing tram door pivot ${side}${end}.`)
      return { side, end, pivot, closed: pivot.position.clone() }
    }))
    const wheels = sides.flatMap(side => ends.map(end => {
      const pivot = body.getObjectByName('Wheel' + side + end)
      if (!pivot) throw new Error(`Missing tram wheel pivot ${side}${end}.`)
      return pivot
    }))
    group.add(body)
    return [line.id, { body, doors, wheels }]
  }))

  const railMatrices = lines.flatMap(line => {
    const length = line.length + 2 * tramEndClearance
    const pieces = Math.ceil(length / tramTrackModuleLength)
    const spacing = length / pieces
    const piece = new Object3D()
    piece.rotation.y = line.yaw
    piece.scale.z = spacing / tramTrackModuleLength
    return Array.from({ length: pieces }, (_, index) => {
      const along = (index + .5) * spacing - length / 2
      piece.position.set(line.track.x + Math.sin(line.yaw) * along, line.track.floor * 7 + .03, line.track.z + Math.cos(line.yaw) * along)
      piece.updateMatrix()
      return piece.matrix.clone()
    })
  })
  rail.updateMatrixWorld(true)
  if (railMatrices.length) rail.traverse(object => {
    if (!(object instanceof Mesh)) return
    const mesh = new InstancedMesh(object.geometry.clone().applyMatrix4(object.matrixWorld), object.material, railMatrices.length)
    railMatrices.forEach((matrix, index) => mesh.setMatrixAt(index, matrix))
    mesh.computeBoundingSphere()
    group.add(mesh)
  })
  const platforms = fixtures && makeTramPlatforms(fixtures.gate, fixtures.signal, lines)
  if (platforms) group.add(platforms.group)

  return {
    group,
    trackModules: railMatrices.length,
    update(id: string, pose: TramPose) {
      const tram = trams.get(id)
      if (!tram) return
      tram.body.position.set(pose.x, pose.floor * 7 + .03, pose.z)
      tram.body.rotation.y = pose.yaw
      for (const { side, end, pivot, closed } of tram.doors) {
        const slide = side === pose.doorSide ? pose.doorOpening : 0
        pivot.position.set(closed.x + (side === 'Left' ? -.066 : .066) * slide, closed.y,
          closed.z + (end === 'Front' ? .693 : -.693) * slide)
      }
      for (const wheel of tram.wheels) wheel.rotation.x = pose.wheelDistance / .169 % (2 * Math.PI)
    },
    get platforms() { return platforms?.status },
    updatePlatforms(id: string, service: PlatformService, seconds: number, animate: boolean) {
      platforms?.update(id, service, seconds, animate)
    },
    dispose() { releaseTramModels(car, rail, group, ...(fixtures ? [fixtures.gate, fixtures.signal] : [])) },
  }
}
