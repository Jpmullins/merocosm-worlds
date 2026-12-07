import type { SiteLayout } from '../shared/society.js'

export const samplingStation = 'luma/sampling-station'
export const aerialSurveyStation = 'luma/aerial-survey-station'
export const orchardScanner = 'luma/orchard-scanner'
export const waterlineProfiler = 'luma/waterline-profiler'
const stationNames = { [samplingStation]: 'Field sampling station', [aerialSurveyStation]: 'Aerial survey station', [orchardScanner]: 'Orchard canopy scanner', [waterlineProfiler]: 'Waterline profiler' }
export const samplingAssets = [samplingStation, aerialSurveyStation, orchardScanner, waterlineProfiler] as const
export type SurveySample = { id: string; progress: number; originPad?: string }
export const samplingId = (floor: number, propId: string) => `sample:${floor}:${propId}`

export function samplingTargets(layouts: readonly SiteLayout[]) {
  return layouts.flatMap(({ floor, items }) => samplingAssets.flatMap(asset => {
    return items.filter(item => item.asset === asset).map(({ id, x, z }, index) => ({
      id: samplingId(floor, id), name: stationNames[asset] + ' ' + (index + 1), x, z, floor, sampling: true,
      ...(asset === waterlineProfiler && { water: true }), ...(asset === orchardScanner && { canopy: true }),
    }))
  }))
}
