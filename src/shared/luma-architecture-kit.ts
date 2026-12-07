import arcade from './luma-architecture-kit.json' with { type: 'json' }
import forum from './luma-forum-kit.json' with { type: 'json' }
import market from './luma-market-kit.json' with { type: 'json' }

const kit = { modules: { ...arcade.modules, ...forum.modules, ...market.modules },
  buildings: { ...arcade.buildings, ...forum.buildings, ...market.buildings } }

export type ArchitectureModuleId = keyof typeof kit.modules
export type ModularFacadeId = keyof typeof kit.buildings
type ModuleMeshId = ArchitectureModuleId | `${ArchitectureModuleId}-overview`
type QuarterTurn = 0 | 1 | 2 | 3
type Placement = { asset: ArchitectureModuleId; x: number; y: number; z: number; turn: QuarterTurn }
type Recipe = { columns: { x: number; z: number; bays: ArchitectureModuleId[]; roof: ArchitectureModuleId; turn?: QuarterTurn }[]; links: Placement[] }
type FacadeModuleSlot = { column: number; level: number | 'roof' }
export type FacadeModuleReplacement = FacadeModuleSlot & { asset: ArchitectureModuleId }

export const architectureModules = kit.modules
export const architectureModuleIds = Object.keys(architectureModules) as ArchitectureModuleId[]
export const architectureModuleFiles = Object.fromEntries(architectureModuleIds.flatMap(id => [id, `${id}-overview`].map(key =>
  [key, key.slice('luma/'.length) + '.glb']))) as Record<ModuleMeshId, string>
export const arcadeFacadeIds = Object.keys(arcade.buildings) as (keyof typeof arcade.buildings)[]
export const forumFacadeIds = Object.keys(forum.buildings) as (keyof typeof forum.buildings)[]
export const marketFacadeIds = Object.keys(market.buildings) as (keyof typeof market.buildings)[]
export const modularFacadeIds = [...arcadeFacadeIds, ...forumFacadeIds, ...marketFacadeIds]
export const isModularFacade = (asset: string | undefined): asset is ModularFacadeId => !!asset && Object.hasOwn(kit.buildings, asset)
export const isArchitectureModuleMesh = (id: string): id is ModuleMeshId => Object.hasOwn(architectureModuleFiles, id)

const slotKey = ({ column, level }: FacadeModuleSlot) => column + ':' + level
const recipe = (id: ModularFacadeId) => kit.buildings[id] as Recipe

function compatibleModules(original: ArchitectureModuleId) {
  const spec = architectureModules[original]
  return architectureModuleIds.filter(id => {
    const candidate = architectureModules[id]
    return candidate.slot === spec.slot && candidate.width === spec.width && candidate.depth === spec.depth &&
      (spec.slot === 'roof' || candidate.height === spec.height)
  })
}

export function facadeSlots(id: ModularFacadeId) {
  return recipe(id).columns.flatMap(({ bays, roof }, column) => [
    ...bays.map((asset, level) => ({ column, level, asset, choices: compatibleModules(asset) })),
    { column, level: 'roof' as const, asset: roof, choices: compatibleModules(roof) },
  ])
}

export const maxFacadeColumns = Math.max(...modularFacadeIds.map(id => recipe(id).columns.length))
export const maxFacadeLevels = Math.max(...modularFacadeIds.flatMap(id => recipe(id).columns.map(column => column.bays.length)))
export const maxFacadeReplacements = Math.max(...modularFacadeIds.map(id => facadeSlots(id).length))

export function validFacadeModules(id: string | undefined, replacements: readonly FacadeModuleReplacement[]) {
  if (!replacements.length) return true
  if (!isModularFacade(id)) return false
  const slots = new Map(facadeSlots(id).map(slot => [slotKey(slot), slot.choices]))
  return replacements.every(replacement => {
    const key = slotKey(replacement)
    const accept = slots.get(key)?.includes(replacement.asset)
    slots.delete(key)
    return accept
  })
}

function assembleFacade(id: ModularFacadeId, replacements: readonly FacadeModuleReplacement[] = []) {
  const description = kit.buildings[id], { columns, links } = recipe(id)
  const choices = new Map(replacements.map(choice => [slotKey(choice), choice.asset]))
  const parts = columns.flatMap(({ x, z, bays, roof, turn = 0 }, column) => {
    const cover = choices.get(slotKey({ column, level: 'roof' })) ?? roof
    const walls = bays.map((asset, level) => choices.get(slotKey({ column, level })) ?? asset)
    let y = 0
    return (['luma/arcade-plinth', ...walls, cover] as const).map(asset => {
      const placement = { asset, x, y, z, turn }
      y += architectureModules[asset].height
      return placement
    })
  }).concat(links)
  const dimensions = parts.reduce(({ width, height, depth }, part) => {
    const model = architectureModules[part.asset], swap = part.turn % 2
    return { width: Math.max(width, Math.abs(part.x)*2 + (swap ? model.depth : model.width)),
      height: Math.max(height, part.y + model.height),
      depth: Math.max(depth, Math.abs(part.z)*2 + (swap ? model.width : model.depth)) }
  }, { width: 0, height: 0, depth: 0 })
  return { name: description.name, room: description.room, entrance: description.entrance, parts, ...dimensions }
}

export const modularFacades = Object.fromEntries(modularFacadeIds.map(id => [id, assembleFacade(id)])) as Record<ModularFacadeId, ReturnType<typeof assembleFacade>>

export function configuredFacade(id: ModularFacadeId, replacements?: readonly FacadeModuleReplacement[]) {
  return replacements?.length ? assembleFacade(id, replacements) : modularFacades[id]
}

export function modularFootprint(id: ModularFacadeId, turns: number) {
  // All replacement pieces match the authored column's footprint.
  const { width, depth } = modularFacades[id]
  return turns % 2 ? { width: depth, depth: width } : { width, depth }
}
