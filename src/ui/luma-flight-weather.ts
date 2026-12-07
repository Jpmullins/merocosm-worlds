type Wind = { x: number; z: number; speed: number; from: string }
export type FlightWind = Readonly<Wind>

export const flightConditions = {
  calm: { label: 'Calm', wind: { x: 0, z: 0, speed: 0, from: '' } },
  breeze: { label: 'West breeze', wind: { x: 3.2, z: 0, speed: 3.2, from: 'W' } },
  crosswind: { label: 'South crosswind', wind: { x: 0, z: -4.8, speed: 4.8, from: 'S' } },
  strong: { label: 'Strong northeast wind', wind: { x: -7.5, z: 7.5, speed: Math.hypot(7.5, 7.5), from: 'NE' } },
} as const satisfies Record<string, { label: string; wind: FlightWind }>
export type FlightConditions = keyof typeof flightConditions
export const defaultFlightConditions: FlightConditions = 'breeze'
export const maximumSurveyWind = 6.5

export function describeFlightWind(wind: FlightWind) {
  return wind.speed ? `${wind.speed.toFixed(1)} m/s from ${wind.from}` : 'Calm · 0.0 m/s'
}

/** The survey formation holds its track, spending some airspeed on crosswind correction. */
export function groundSpeed(x: number, z: number, wind: FlightWind, airspeed = 8) {
  const length = Math.hypot(x, z)
  if (!length) return airspeed
  const dx = x / length, dz = z / length
  const alongComponent = dx * wind.x + dz * wind.z
  const sideComponent = dx * wind.z - dz * wind.x
  return Math.max(1, Math.sqrt(Math.max(0, airspeed * airspeed - sideComponent * sideComponent)) + alongComponent)
}
