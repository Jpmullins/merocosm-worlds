import { z } from 'zod'
import { generatedObject, generatedObjectLimit } from './generated-design.js'
import { generatedDesignEntry,generatedDesignRegistry,referencedGeneratedObject,resolveGeneratedObject } from './generated-design-library.js'
import { campusLightingModes } from './luma-lighting.js'
import { campusWeatherModes } from './luma-weather.js'
import { motionLinkIssues,worldMotionLinks } from './world-motion.js'
import { roomObjectIssue } from './generated-room.js'
import { lumaRoomStyles } from './luma-assets.js'

const sceneAppearance = {
  version:z.literal(1),
  layout:z.enum(['district','room']).optional(),
  roomStyle:z.enum(lumaRoomStyles).optional(),
  includePreset:z.boolean().optional(),
  landscape:z.enum(['garden','city','bare']).default('garden'),
  weather:z.enum(campusWeatherModes).optional(),
  lighting:z.enum(campusLightingModes).optional(),
  motionLinks:worldMotionLinks.optional(),
}
export const generatedScene = z.strictObject({
  ...sceneAppearance,
  objects:z.array(generatedObject).min(1).max(generatedObjectLimit),
}).refine(scene=>new Set(scene.objects.map(object=>object.id)).size===scene.objects.length, {
  path:['objects'],message:'Give each scene object a unique ID.',
}).superRefine((scene,ctx)=>{
  if (scene.layout==='room') for (const [index,object] of scene.objects.entries()) {
    const message = roomObjectIssue(object)
    if (message) ctx.addIssue({code:'custom',path:['objects',index],message})
  }
  for (const {index,message} of motionLinkIssues([{ floor:0,items:[],generated:scene.objects }],scene.motionLinks??[])) {
    ctx.addIssue({ code:'custom',path:['motionLinks',index],message })
  }
})
export type GeneratedScene = z.infer<typeof generatedScene>

export const generatedScenePlan = z.strictObject({
  ...sceneAppearance,
  designs:z.array(generatedDesignEntry).min(1).max(generatedObjectLimit),
  objects:z.array(referencedGeneratedObject).min(1).max(generatedObjectLimit),
})

export function realizeGeneratedScene(value:unknown):GeneratedScene {
  if (value && typeof value==='object' && !('designs' in value)) return generatedScene.parse(value)
  const { designs,objects,...appearance } = generatedScenePlan.parse(value)
  const registry = generatedDesignRegistry(designs)
  return generatedScene.parse({ ...appearance,objects:objects.map(item=>resolveGeneratedObject(item,registry)) })
}

export const generatedShapeGuide = [
  'Solid parts use shell, column, arch, ring, panel, fin or sprig. For a custom turned form use shape "lathe" with a profile of [radius,height] pairs increasing from bottom to top. The radius ranges from 0 to .5 and height from -.5 to .5. The renderer scales the profile by the declared part size.',
  'For a custom cut silhouette use shape "extrusion" with a simple outline of coordinate pairs in perimeter order. Each coordinate ranges from -.5 to .5. Use distinct corners and omit the repeated closing point. The default plane "xy" produces an upright profile with depth on Z. Plane "xz" produces a floor or roof profile with thickness on Y.',
  'For a curved rib, frame, rail or cable, use shape "sweep" with path points [x,y,z,radius]. XYZ are normalized from -.5 to .5 across the part size, and radius is in meters. Leave room for the radius on all axes. Use 2 to 12 points with softly rounded bends. For a continuous loop use closed:true and at least three distinct points without repeating the first one.',
  'For moving water use shape and material "water" with a simple outline of 3 to 18 normalized [x,z] pairs from -.5 to .5. The waterline is the top of the part (at Y plus half its height). Optional flow controls are direction in degrees from local +X toward +Z, speed from 0 to 2 meters per second, and ripple from 0 to 1. Tint controls the water color. Water responds to wind, rain and sky light. Compose the surrounding basin or banks from other parts. The water footprint blocks walking; use a raised deck for a crossing.',
  'For a hillside, embankment or graded route, use a stationary part with shape "terrain", material "earth", and heights as a rectangular grid of 2 to 10 rows and 2 to 10 columns. Samples from 0 to 1 measure height from the part’s base to its top. Rows run from local -Z to +Z; columns run from -X to +X. Put a low entry at the boundary and shape a continuous gentle grade, ideally below .4 meters of climb per horizontal meter. Paint a path on the grade with optional trail:{points:[[x,z],...],width,tint?} using 2 to 10 distinct points normalized from -.5 to .5 and a width in meters. A separate placed object may set terrainAnchor:true so its elevation is an offset above the terrain sampled underneath its origin.',
  'Materials are ceramic, enamel, metal, wood, glass, light, dark and leaf. A part may include tint "#RRGGBB" and a short label for the asset editor, such as "Canopy rib". Finishes are jade, peach, glacier and iris. Use a consistent palette and show meaningful seams, inset surfaces, supporting structures and accents.',
  'By default ceramic and enamel have a fine glaze, wood has ash grain and metal is brushed. To choose a surface texture explicitly set part.surface.texture to smooth, ash-timber, limestone, porcelain or brushed-metal. Surface scale from .25 to 4 multiplies the physical size of the pattern. On flat parts, an optional surface.grain of x, y or z sets the direction of wood grain or brushing.',
].join(' ')

export const generatedSlideGuide = 'For a door, hatch, or other part that should hold a position, use a joint with motion:"slide", axis x/y/z, amount .05 to 4 meters, seconds .25 to 30 for full travel, and optional direction -1 (default +1). Fit both endpoints of every attached part inside the design size. Set motionInputs.travel to a checkbox or a numeric input whose bounds stay within 0 to 1. A checkbox selects retracted or extended; a numeric value selects an intermediate position. Place the control on a fixed surface beside the moving part.'
export const generatedRouteGuide = 'To animate a whole prop along a path, add route:{points:[[x,y,z],...],mode:"loop"|"return",seconds,offset?,faceTravel?} to its placement. These offsets in meters are relative to the object origin and rotate with it: X and Z are within 42 m of the origin, and Y ranges from 0 to 18 m above its base. Use 3 to 16 points for loops without repeating the first point, or 2 to 16 for return trips. Give the rounded path 3 to 180 seconds for a full cycle. Offset from 0 to 1 staggers starts for repeated props. The default turns the local +Z nose along the path. Keep wheels, propellers, and mechanisms in design.joints. Link enabled and rate from a local panel or another world artifact.'
export const generatedLightingGuide = 'For a lamp that illuminates neighboring surfaces, add design.lights entries {at:[x,y,z],color:"#RRGGBB",intensity,range,mode?,joint?}. Use up to four sources within the design bounds; intensity is .1 to 60 candela, range .5 to 14 meters. Mode is always (default) or dusk, which follows the sky. A light can follow a joint. Place the source near the visible diffuser; material "light" parts glow when the fixture is on. Set motionInputs.light to a checkbox or a numeric dimmer bounded between 0 and 1.'
export const generatedMotionLinkGuide = 'To control other objects from a panel, declare links as {source:{floor,objectId},inputId,target:{floor,objectId,channel}}. A checkbox drives "enabled", a numeric input with positive bounds through 4 drives "rate", and a checkbox or number bounded between 0 and 1 drives "travel" on slide joints or "light" on lamps. One input can control several objects. Give each target channel one source, either a local motionInputs entry or a motion link.'
