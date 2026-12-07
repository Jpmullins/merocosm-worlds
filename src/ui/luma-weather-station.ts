import { worldAssetUrl } from './world-asset-url.js'
import { Group, Mesh, Texture } from 'three'
import type { Material } from 'three'
import { lumaAssetFiles } from '../shared/luma-assets.js'
import { bundledModelLoader } from './bundled-model-loader.js'
import type { FlightWind } from './luma-flight-weather.js'
import type { WeatherPlacement } from './luma-grounds.js'

export async function loadWeatherStations(placements: readonly WeatherPlacement[]) {
  const base = worldAssetUrl('luma-assets/')
  const gltf = await bundledModelLoader().loadAsync(new URL(lumaAssetFiles['luma/weather-station'], base).href)
  return makeWeatherStations(gltf.scene, placements)
}

export function makeWeatherStations(template: Group, placements: readonly WeatherPlacement[]) {
  if (!template.getObjectByName('WeatherVane') || !template.getObjectByName('AnemometerRotor')) {
    throw new Error('Weather station is missing its direction vane or anemometer pivot.')
  }
  const group = new Group()
  const stations = placements.map(placement => {
    const station = template.clone(true)
    station.position.set(placement.x, placement.floor * 7 + .03, placement.z)
    station.rotation.y = placement.rotation
    group.add(station)
    return { rotation: placement.rotation, vane: station.getObjectByName('WeatherVane')!, rotor: station.getObjectByName('AnemometerRotor')! }
  })
  let rotorAngle = 0
  return {
    group,
    get count() { return stations.length },
    get rotorAngle() { return rotorAngle },
    update(seconds: number, wind: FlightWind, animate: boolean) {
      if (animate) rotorAngle = (rotorAngle + seconds * wind.speed * 1.75) % (Math.PI * 2)
      const heading = Math.atan2(-wind.x, -wind.z)
      for (const { rotation, vane, rotor } of stations) {
        // The Blender pointer faces local +Z in glTF. Aim it into the shared wind field.
        if (wind.speed) {
          const turn = heading - rotation - vane.rotation.y
          vane.rotation.y += Math.atan2(Math.sin(turn), Math.cos(turn)) * (animate ? 1 - Math.exp(-3 * seconds) : 1)
        }
        rotor.rotation.y = rotorAngle
      }
    },
    dispose() {
      const geometries = new Set<Mesh['geometry']>(), materials = new Set<Material>(), textures = new Set<Texture>()
      template.traverse(object => {
        if (!(object instanceof Mesh)) return
        geometries.add(object.geometry)
        for (const material of [object.material].flat()) materials.add(material)
      })
      for (const geometry of geometries) geometry.dispose()
      for (const material of materials) {
        for (const value of Object.values(material)) if (value instanceof Texture) textures.add(value)
        material.dispose()
      }
      for (const texture of textures) texture.dispose()
    },
  }
}
