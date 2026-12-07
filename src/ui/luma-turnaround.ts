import { Color, DynamicDrawUsage, MeshBasicMaterial } from 'three'
import type { InstancedMesh } from 'three'
import { nearestSurveyYard, surveyPadKey } from './luma-flight-yard.js'
import type { SurveyDock, SurveyDockMode } from './luma-flight-yard.js'

export const turnaroundChannels = ['ready', 'flight', 'charge'] as const
export type TurnaroundChannel = typeof turnaroundChannels[number]
export const turnaroundLocker = 'luma/power-pack-locker'

type Position = SurveyDock['pad']
type Counts = Record<TurnaroundChannel, number>
const colors = { ready: new Color('#92f6ce'), flight: new Color('#86caff'), charge: new Color('#ffc481') }
const off = new Color('#314348')
const empty: readonly SurveyDock[] = []
const modeChannel: Partial<Record<SurveyDockMode, TurnaroundChannel>> = {
  ready: 'ready', launch: 'flight', away: 'flight', return: 'flight', charge: 'charge',
}
const count = (): Counts => ({ ready: 0, flight: 0, charge: 0 })

/** Read the same dock states as the launch apron, grouped by the nearest yard on this floor. */
export function makeTurnaroundIndicators(positions: readonly Position[], meshes: readonly InstancedMesh[]) {
  if (!meshes.length) return
  const lenses = meshes.map(mesh => ({ mesh, channel: mesh.userData.turnaroundSignal as TurnaroundChannel, material: mesh.material }))
  const material = new MeshBasicMaterial({ toneMapped: false })
  const color = new Color()
  const groups = new Map<readonly Position[], number[]>()
  let linked = 0, totals = count()
  let indicators: { slots: number[]; keys: string[]; previous?: Counts; docks?: (SurveyDock | undefined)[] }[] = []
  let previousDocks: readonly SurveyDock[] | undefined

  return {
    get status() { return { lockers: positions.length, linked, ...totals } },
    connect(yards: readonly (readonly Position[])[]) {
      linked = 0
      totals = count()
      groups.clear()
      positions.forEach((position, slot) => {
        const yard = nearestSurveyYard(position, yards)
        if (!yard) return
        const slots = groups.get(yard) ?? []
        slots.push(slot)
        groups.set(yard, slots)
        linked++
      })
      indicators = [...groups].map(([pads, slots]) => ({ slots, keys: pads.map(surveyPadKey) }))
      previousDocks = undefined
      for (const { mesh } of lenses) {
        mesh.material = material
        for (let slot = 0; slot < mesh.count; slot++) mesh.setColorAt(slot, off)
        mesh.instanceColor!.setUsage(DynamicDrawUsage).needsUpdate = true
      }
    },
    update(docks: readonly SurveyDock[] = empty) {
      if (!indicators.length) return
      if (previousDocks !== docks) {
        const byPad = new Map(docks.map(dock => [surveyPadKey(dock.pad), dock]))
        for (const yard of indicators) yard.docks = yard.keys.map(key => byPad.get(key))
        previousDocks = docks
      }
      totals = count()
      for (const yard of indicators) {
        const current = count()
        for (const dock of yard.docks ?? []) {
          const channel = dock && modeChannel[dock.mode]
          if (channel) current[channel]++
        }
        for (const channel of turnaroundChannels) totals[channel] += current[channel]
        for (const { mesh, channel } of lenses) {
          const value = current[channel]
          if (value === yard.previous?.[channel]) continue
          color.copy(off).lerp(colors[channel], value > 0 ? .48 + .52 * value / yard.keys.length : 0)
          for (const slot of yard.slots) mesh.setColorAt(slot, color)
          mesh.instanceColor!.needsUpdate = true
        }
        yard.previous = current
      }
    },
    dispose() {
      for (const lens of lenses) lens.mesh.material = lens.material
      material.dispose()
    },
  }
}
