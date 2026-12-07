import liveries from './luma-survey-liveries.json' with { type: 'json' }

export { liveries as surveyLiveries }
export type SurveyLivery = keyof typeof liveries
export const surveyLiveryIds = Object.keys(liveries) as SurveyLivery[]

const rangeLiveries = new Map<string, SurveyLivery>([
  ['northeast-yard', 'apricot'], ['northwest-yard', 'celadon'], ['southeast-yard', 'glacier'], ['southwest-yard', 'iris'],
])

export function sectorLiveries(yards: readonly string[]) {
  const reserved = new Set(yards.flatMap(yard => rangeLiveries.get(yard) ?? []))
  const available = surveyLiveryIds.filter(id => !reserved.has(id))
  let next = 0
  return new Map([...yards].sort().map((yard, index) => [yard,
    rangeLiveries.get(yard) ?? available[next++] ?? surveyLiveryIds[index % surveyLiveryIds.length]]))
}
