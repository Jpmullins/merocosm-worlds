export const campusLightingModes = ['daylight', 'golden-hour', 'blue-hour', 'cycle'] as const
export type CampusLighting = typeof campusLightingModes[number]
export const campusLightingLabels: Record<CampusLighting, string> = {
  daylight: 'Daylight', 'golden-hour': 'Golden hour', 'blue-hour': 'Blue hour', cycle: 'Day cycle',
}
