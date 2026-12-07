import { storedCharacterAssetIds, skinToneIds } from './character-assets.js'
import { storedPlaceAssetIds } from './place-assets.js'
import { architectureModuleIds, isModularFacade, maxFacadeColumns, maxFacadeLevels, maxFacadeReplacements, validFacadeModules } from './luma-architecture-kit.js'
import { facadeFinishIds } from './luma-facade-finishes.js'
import { lumaRoomStyles } from './luma-assets.js'
import { roomFurnishingIds, roomFurnishingLimit } from './room-furnishing-catalog.js'
import { siteKitIds, sitePropLimit } from './luma-site-kit.js'
import { generatedMotionInputs, generatedObject, generatedObjectLimit, generatedObjectRevision, reviseGeneratedObject } from './generated-design.js'
import { roomObjectIssue } from './generated-room.js'
import { motionLinkIssues,motionObjectKey,worldMotionConnections,worldMotionLinks } from './world-motion.js'
import { campusWeatherModes } from './luma-weather.js'
import { campusLightingModes } from './luma-lighting.js'
import { z } from 'zod'
import { identifier } from './identifier.js'

export const roomStyles = ['studio', 'library', 'meeting', 'office', 'lounge', ...lumaRoomStyles] as const
export const roomFurnishing = z.strictObject({
  id: identifier, asset: z.enum(roomFurnishingIds),
  x: z.number().min(-4.5).max(4.5), z: z.number().min(-4.5).max(4.5),
  rotation: z.number().int().min(0).max(3).default(0), scale: z.number().min(.5).max(2).default(1),
})
export const roomFurnishings = z.strictObject({
  floor: z.number().int().min(0).max(100),
  includePreset: z.boolean().default(true),
  items: z.array(roomFurnishing).max(roomFurnishingLimit),
}).refine(value => new Set(value.items.map(item => item.id)).size === value.items.length, 'Each furnishing needs its own ID.')
export type RoomFurnishing = z.infer<typeof roomFurnishing>
export type RoomFurnishings = z.infer<typeof roomFurnishings>
export const siteProp = z.strictObject({
  id: identifier, asset: z.enum(siteKitIds),
  x: z.number().min(-10000).max(10000), z: z.number().min(-10000).max(10000),
  rotation: z.number().int().min(0).max(3).default(0),
  finish: z.string().regex(/^[a-z][a-z0-9-]{0,39}$/).optional(),
})
export const siteLayout = z.strictObject({ floor: z.number().int().min(0).max(100), items: z.array(siteProp).max(sitePropLimit),
  generated:z.array(generatedObject).max(generatedObjectLimit).optional() })
  .refine(value => {
    const ids = [...value.items,...value.generated ?? []].map(item => item.id)
    return new Set(ids).size === ids.length
  }, 'Each site prop needs its own ID on this floor.')
export type SiteProp = z.infer<typeof siteProp>
export type SiteLayout = z.infer<typeof siteLayout>
const siteLayouts = z.array(siteLayout).max(101).refine(value => new Set(value.map(layout => layout.floor)).size === value.length &&
  value.reduce((count,layout) => count + layout.items.length,0) <= sitePropLimit &&
  value.reduce((count,layout) => count + (layout.generated?.length ?? 0),0) <= generatedObjectLimit,
'Save one site layout per floor within the place limit.')
const roomSites = siteLayouts.superRefine((sites,ctx)=>{
  for (const [index,site] of sites.entries()) {
    if (site.items.length) ctx.addIssue({code:'custom',path:[index,'items'],message:'Use the room furniture library for bundled indoor furnishings.'})
    for (const [slot,object] of (site.generated??[]).entries()) {
      const message = roomObjectIssue(object)
      if (message) ctx.addIssue({code:'custom',path:[index,'generated',slot],message})
    }
  }
})
const roomSpace = z.literal('room').optional()
const facadeModules = z.array(z.strictObject({
  column: z.int().min(0).max(maxFacadeColumns - 1),
  level: z.union([z.int().min(0).max(maxFacadeLevels - 1), z.literal('roof')]),
  asset: z.enum(architectureModuleIds),
})).max(maxFacadeReplacements)

export const placeAppearance = z.strictObject({ facadeModules: facadeModules.optional(), facadeFinish: z.enum(facadeFinishIds).optional(), character: z.enum(storedCharacterAssetIds).optional(), skinTone: z.enum(skinToneIds).optional(), asset: z.enum(storedPlaceAssetIds).optional(), layout: z.enum(['district', 'building', 'room']).optional(), landscape: z.enum(['city', 'garden', 'bare']).optional(), weather: z.enum(campusWeatherModes).optional(), lighting: z.enum(campusLightingModes).optional(), roomStyle: z.enum(roomStyles).optional(), rotation: z.number().int().min(0).max(3).optional() })
export const societyNode = z.strictObject({
  id: identifier, parentId: identifier.optional(), name: z.string().trim().min(1).max(160),
  kind: z.enum(['community', 'company', 'department', 'council', 'team', 'office', 'agent']),
  purpose: z.string().max(4000).default(''),
  position: z.strictObject({ x: z.number().min(-10000).max(10000), z: z.number().min(-10000).max(10000), floor: z.number().int().min(0).max(100) }).optional(),
  appearance: placeAppearance.extend({
    rotation: z.number().int().min(0).max(3).default(0),
    furnishings: z.array(roomFurnishings).max(101).refine(value => new Set(value.map(room => room.floor)).size === value.length, 'Save one furniture layout per floor.').optional(),
    sites:siteLayouts.optional(),roomSites:roomSites.optional(),
    motionLinks:worldMotionLinks.optional(),roomMotionLinks:worldMotionLinks.optional(),
  }).refine(appearance => validFacadeModules(appearance.asset, appearance.facadeModules ?? []), {
    path: ['facadeModules'], message: 'Choose one compatible module per slot on the selected modular building.',
  }).refine(appearance => !appearance.facadeFinish || isModularFacade(appearance.asset), {
    path: ['facadeFinish'], message: 'Choose a modular building to apply a facade finish.',
  }).superRefine((appearance,ctx) => {
    for (const {index,message} of motionLinkIssues(appearance.sites??[],appearance.motionLinks??[])) {
      ctx.addIssue({ code:'custom',path:['motionLinks',index],message })
    }
    for (const {index,message} of motionLinkIssues(appearance.roomSites??[],appearance.roomMotionLinks??[])) {
      ctx.addIssue({ code:'custom',path:['roomMotionLinks',index],message })
    }
  }).optional(),
  agent: z.object({ role: z.string().max(100) }).optional(),
})
export type SocietyNode = z.infer<typeof societyNode>
export function furnishingsOnFloor(node: SocietyNode, floor = node.position?.floor ?? 0) {
  return node.appearance?.furnishings?.find(room => room.floor === floor)
}

export type SceneDocument = { name: string; nodes: SocietyNode[] }
