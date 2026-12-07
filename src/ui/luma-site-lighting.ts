import { Group, PointLight, Vector3 } from 'three'
import type { Color } from 'three'

export type Practical = { position: Vector3; color: Color; intensity: number; range: number; level?: number }

// Site fixtures share the campus sky clock so the sources fade in during sunset.
const lightingLevels = [0, .25, 1]
export function practicalLightStrength(phase: number) {
  const phaseIndex = Math.floor(phase)
  const start = lightingLevels[phaseIndex], end = lightingLevels[(phaseIndex + 1) % lightingLevels.length]
  return start + (end - start) * (phase - phaseIndex)
}

const lightBudget = 8

/** Reuse a fixed number of unshadowed point lights across large outdoor layouts. */
export function makeSiteLighting(fixtures: readonly Practical[]) {
  if (!fixtures.length) return
  const group = new Group()
  group.name = 'Outdoor practical lights'
  const lights = Array.from({ length: Math.min(lightBudget, fixtures.length) }, () => new PointLight())
  group.add(...lights)
  group.visible = false
  const byDistance = fixtures.map(fixture => ({ fixture, distance: 0, intensity: 0 }))
  const previousView = new Vector3()
  let strength = -1
  let active = 0

  return {
    group,
    get status() { return { fixtures: fixtures.length, active, strength: Math.max(0, strength) } },
    update(view: Vector3, phase: number, changed = false) {
      const night = practicalLightStrength(phase)
      const crowded = fixtures.length > lights.length
      if (!changed && strength === night && !(crowded && previousView.distanceToSquared(view) >= .5625)) return
      previousView.copy(view)
      strength = night
      for (const entry of byDistance) {
        const level = entry.fixture.level ?? night
        entry.intensity = level > .005 ? entry.fixture.intensity * level : 0
        if (crowded) entry.distance = entry.intensity ? entry.fixture.position.distanceToSquared(view) : Infinity
      }
      if (crowded) byDistance.sort((a, b) => a.distance - b.distance)
      active = 0
      lights.forEach((light, i) => {
        const { fixture, intensity } = byDistance[i]
        light.intensity = intensity
        if (!intensity) return
        light.position.copy(fixture.position)
        light.color.copy(fixture.color)
        light.distance = fixture.range
        active++
      })
      group.visible = active > 0
    },
  }
}
