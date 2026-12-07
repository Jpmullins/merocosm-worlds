const legacyCharacterAssetIds = ['casual-a', 'casual-b', 'casual-c', 'casual-d', 'casual-e', 'casual-f', 'formal-a', 'formal-b', 'workwear-a', 'workwear-b', 'lab-a', 'lab-b', 'lab-c', 'lab-d'] as const
const originalCrew = ['luma-field', 'luma-studio', 'luma-review'] as const
export const lumaCharacterAssetIds = [...originalCrew, 'luma-courier', 'luma-guide'] as const
export const characterAssetIds = lumaCharacterAssetIds
export const storedCharacterAssetIds = [...legacyCharacterAssetIds, ...characterAssetIds] as const
export type CharacterAssetId = typeof characterAssetIds[number]
export function isLumaCharacter(id: string | undefined): id is CharacterAssetId {
  return lumaCharacterAssetIds.some(asset => asset === id)
}
export const crewClips = ['Idle', 'Work', 'Review', 'Acknowledge', 'Walk', 'Operate'] as const
export type CrewMotion = typeof crewClips[number] | 'Carry' | 'Hold cargo' | 'Guide'
const roleClips: Partial<Record<CharacterAssetId, readonly CrewMotion[]>> = {
  'luma-courier': ['Carry', 'Hold cargo'],
  'luma-guide': ['Guide'],
}
export function clipsForCharacter(id: CharacterAssetId) { return [...crewClips, ...(roleClips[id] ?? [])] }
export const skinToneIds = ['porcelain', 'warm', 'tan', 'brown', 'deep'] as const
export type SkinTone = typeof skinToneIds[number]
export type CharacterAppearance = { character?: typeof storedCharacterAssetIds[number]; skinTone?: SkinTone }
export function characterVariation(id: string) { let value = 2166136261; for (const letter of id) value = Math.imul(value ^ letter.codePointAt(0)!, 16777619) >>> 0; return value }
export function automaticCharacter(id: string): CharacterAssetId { return originalCrew[characterVariation(id) % originalCrew.length] }
export function resolveCharacter(character: CharacterAppearance['character'], id: string): CharacterAssetId {
  if (isLumaCharacter(character)) return character
  if (character?.startsWith('formal-')) return 'luma-review'
  if (character?.startsWith('lab-') || character?.startsWith('workwear-')) return 'luma-field'
  return automaticCharacter(id)
}
export const characterLabels: Record<CharacterAssetId, string> = {
  'luma-field': 'LUMA · field technician', 'luma-studio': 'LUMA · studio operator', 'luma-review': 'LUMA · review facilitator',
  'luma-courier': 'LUMA · field courier', 'luma-guide': 'LUMA · garden guide',
}
