export const surveyAirframes = {
  survey: { model: 'survey-drone', airspeed: 8, climb: 4, drain: 1.65, fanScale: 1 },
  scout: { model: 'survey-scout', airspeed: 10.1, climb: 5.4, drain: .94, fanScale: .83 },
  kingfisher: { model: 'survey-kingfisher', airspeed: 8.4, climb: 4.4, drain: 1.31, fanScale: 1.04 },
  skylark: { model: 'survey-skylark', airspeed: 8.8, climb: 4.5, drain: 1.17, fanScale: 1.06, optics: 'survey-skylark-optics' },
  relay: { model: 'survey-relay', airspeed: 8.8, climb: 4.8, drain: .62, fanScale: .93 },
} as const

// These finishes are glazed crew panels. Optics, navigation lights and fans retain their own materials.
export const surveyLiveryMaterials = new Set([
  'LUMA formation enamel', 'Glazed honey survey finish',
  'Kingfisher blue glazed enamel', 'Glazed mineral green avionics',
])
export type SurveyAirframe = keyof typeof surveyAirframes
export type SurveyFleetLayout = Partial<Record<SurveyAirframe, number>>

export function canopySweepAngle(progress: number) { return .55 * Math.sin(2 * Math.PI * progress) }
