import { worldAssetUrl } from './world-asset-url.js'
import { Color, InstancedMesh, Mesh, MeshBasicMaterial, Object3D, DynamicDrawUsage } from 'three'
import type { BufferGeometry } from 'three'
import { lumaAssetFiles } from '../shared/luma-assets.js'
import lighting from '../shared/luma-dock-lights.json' with { type: 'json' }
import { bundledModelLoader } from './bundled-model-loader.js'
import { flightApronSurface, surveyPadKey } from './luma-flight-yard.js'
import type { SurveyDock, SurveyDockMode } from './luma-flight-yard.js'

type DockPlacement = SurveyDock['pad'] & { rotation: number }
const colors: Record<SurveyDockMode, Color> = {
  standby: new Color('#344a46'),
  ready: new Color('#7cefc6'),
  launch: new Color('#b9ffe6'),
  away: new Color('#507994'),
  return: new Color('#ffeace'),
  charge: new Color('#fec277'),
}
const empty = new Color('#263d3d')
const { guides, gauge, height } = lighting
const parts = [...guides.map(guide => ({ ...guide, length: 1 })),
  ...Array.from({ length: gauge.count }, (_, segment) => ({
    x: (segment - (gauge.count - 1) / 2) * gauge.spacing, z: gauge.z, rotation: 0, length: gauge.lengthScale,
  }))]
const noDocks: readonly SurveyDock[] = []

export async function loadSurveyDockLights(placements: readonly DockPlacement[]) {
  const base = worldAssetUrl('luma-assets/')
  const model = await bundledModelLoader().loadAsync(new URL(lumaAssetFiles['luma/survey-dock-lens'], base).href)
  model.scene.updateMatrixWorld(true)
  const lens = model.scene.getObjectByProperty('isMesh', true)
  if (!(lens instanceof Mesh)) throw new Error('The survey dock lens geometry is missing.')
  const geometry = lens.geometry.clone().applyMatrix4(lens.matrixWorld)
  lens.geometry.dispose()
  for (const material of [lens.material].flat()) material.dispose()
  return makeSurveyDockLights(geometry, placements)
}

export function makeSurveyDockLights(geometry: BufferGeometry, placements: readonly DockPlacement[]) {
  const material = new MeshBasicMaterial({ toneMapped: false })
  const mesh = new InstancedMesh(geometry, material, placements.length * parts.length)
  const dockRoot = new Object3D(), local = new Object3D()
  for (const [index, pad] of placements.entries()) {
    dockRoot.position.set(pad.x, pad.floor * 7 + .03 + flightApronSurface, pad.z)
    dockRoot.rotation.y = pad.rotation
    dockRoot.updateMatrix()
    for (const [part, { x, z, rotation, length }] of parts.entries()) {
      local.position.set(x, height, z)
      local.scale.set(1, 1, length)
      local.rotation.y = rotation
      local.updateMatrix()
      mesh.setMatrixAt(index * parts.length + part, local.matrix.premultiply(dockRoot.matrix))
    }
  }
  mesh.computeBoundingSphere()
  const keys = placements.map(surveyPadKey)
  const previous = keys.map(() => ({ mode: undefined as SurveyDockMode | undefined, tick: -1, level: -1 }))
  const light = new Color()
  let modeCounts: Record<SurveyDockMode, number>
  let lastDocks: readonly SurveyDock[] | undefined
  let matching: (SurveyDock | undefined)[] = []
  function update(docks = noDocks, seconds = 0, animate = false) {
    if (docks !== lastDocks) {
      const byPad = new Map(docks.map(dock => [surveyPadKey(dock.pad), dock]))
      matching = keys.map(key => byPad.get(key))
      lastDocks = docks
    }
    modeCounts = { standby: 0, ready: 0, launch: 0, away: 0, return: 0, charge: 0 }
    let changed = false
    for (const [index, dock] of matching.entries()) {
      const mode = dock?.mode ?? 'standby'
      modeCounts[mode]++
      const showMotion = animate && (mode === 'launch' || mode === 'return' || mode === 'charge')
      const tick = showMotion ? Math.floor(seconds * 12) : -1
      const level = mode === 'charge' ? Math.floor((dock?.charge ?? 0) * 1.2) : 0
      const last = previous[index]
      if (last.mode === mode && last.tick === tick && last.level === level) continue
      last.mode = mode
      last.tick = tick
      last.level = level
      changed = true
      for (let part = 0; part < parts.length; part++) {
        const segment = part - guides.length
        let brightness = 1
        if (segment >= 0 && mode === 'charge') {
          const fill = Math.min(1, Math.max(0, level / 120 * gauge.count - segment))
          brightness = fill * (fill === 1 || !showMotion ? 1 : .8 + .2 * Math.cos(tick * Math.PI / 12))
        } else if (segment >= 0 && mode !== 'ready') {
          brightness = 0
        } else if (segment < 0 && showMotion && (mode === 'launch' || mode === 'return')) {
          const direction = mode === 'launch' ? 1 : -1
          brightness = .58 + .42 * Math.cos((tick * .10 + direction * part * .25) * Math.PI * 2) ** 2
        }
        mesh.setColorAt(index * parts.length + part, light.copy(empty).lerp(colors[mode], brightness))
      }
    }
    if (changed && mesh.instanceColor) mesh.instanceColor.needsUpdate = true
  }
  update()
  mesh.instanceColor?.setUsage(DynamicDrawUsage)
  return {
    mesh,
    get count() { return placements.length },
    get modes() { return modeCounts },
    update,
    dispose() { mesh.dispose(); geometry.dispose(); material.dispose() },
  }
}
