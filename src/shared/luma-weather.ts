export const campusWeatherModes = ['clear', 'rain'] as const
export type CampusWeather = typeof campusWeatherModes[number]
export const campusWeatherLabels: Record<CampusWeather, string> = { clear: 'Clear', rain: 'Light rain' }
