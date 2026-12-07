import catalog from './luma-facade-finishes.json' with { type: 'json' }

export const facadeFinishes = {
  original: { name: 'Original', colors: undefined },
  ...catalog.finishes,
}
export type FacadeFinish = keyof typeof facadeFinishes
export const facadeFinishIds = Object.keys(facadeFinishes) as FacadeFinish[]

type Role = keyof typeof catalog.materials
const materialRoles = new Map(Object.entries(catalog.materials).flatMap(([role, names]) =>
  names.map(name => [name, role as Role] as const)))

export function facadeFinishColor(finish: FacadeFinish, materialName: string) {
  const role = materialRoles.get(materialName.replace(/\.\d{3}$/, ''))
  return role && facadeFinishes[finish].colors?.[role]
}
