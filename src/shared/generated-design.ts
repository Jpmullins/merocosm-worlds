import { z } from 'zod'
import { identifier } from './identifier.js'
import { unitArtifactInput,worldArtifact } from './world-artifact.js'
import type { WorldArtifact } from './world-artifact.js'
import { sweepIssue,sweepPointLimit,sweepRadiusMin } from './generated-sweep.js'
import { slideTranslation } from './generated-slide.js'
import { terrainGridLimit } from './generated-terrain.js'
import { routeFootprint,worldRoute } from './generated-route.js'

export const generatedObjectLimit = 96
const scalar = z.number().min(-12).max(12)
const vector = z.tuple([scalar,scalar,scalar])
const extent = z.number().min(.012).max(24)
const dimensions = z.tuple([extent,extent,extent])
export const designBrief = z.string().trim().min(1).max(360)
const jointIndex = z.int().min(0).max(3)
export const designFinishes = ['jade','peach','glacier','iris'] as const
export const generatedMaterials = ['ceramic','enamel','metal','wood','glass','light','dark','leaf'] as const
export const generatedTextureStyles = ['smooth','ash-timber','limestone','porcelain','brushed-metal'] as const
const builtinShapes = ['shell','column','arch','ring','panel','fin','sprig'] as const
export const terrainMaterials = ['earth','ceramic','enamel','wood','metal','dark'] as const
export const generatedShapes = [...builtinShapes,'lathe','extrusion','sweep','water','terrain'] as const
const partFields = {
  label:z.string().trim().min(1).max(60).optional(),material:z.enum(generatedMaterials),
  at: vector, size: dimensions, joint: jointIndex.optional(), tint:z.string().regex(/^#[0-9a-f]{6}$/i).optional(),
  surface:z.strictObject({
    texture:z.enum(generatedTextureStyles).optional(), scale:z.number().min(.25).max(4).optional(),
    grain:z.enum(['x','y','z']).optional(),
  }).optional(),
}
const normalized = z.number().min(-.5).max(.5)
const outlinePoint = z.tuple([normalized,normalized])
type OutlinePoint = z.infer<typeof outlinePoint>
function simpleOutline(points:OutlinePoint[]) {
  const cross = (a:OutlinePoint,b:OutlinePoint,c:OutlinePoint) =>
    (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
  const onEdge = (a:OutlinePoint,b:OutlinePoint,p:OutlinePoint,crossing:number) => Math.abs(crossing)<1e-9 &&
    p.every((value,index)=>value>=Math.min(a[index],b[index]) && value<=Math.max(a[index],b[index]))
  let area = 0
  for (const [i,a] of points.entries()) {
    const b = points[(i+1)%points.length], previous = points[(i+points.length-1)%points.length]
    if (Math.hypot(a[0]-b[0],a[1]-b[1])<.005 || Math.abs(cross(previous,a,b))<1e-7) return false
    area += a[0]*b[1]-b[0]*a[1]
    for (let j=i+2;j<points.length;j++) {
      if (i===0 && j===points.length-1) continue
      const c = points[j], d = points[(j+1)%points.length]
      const abC = cross(a,b,c), abD = cross(a,b,d), cdA = cross(c,d,a), cdB = cross(c,d,b)
      if ((abC*abD<0 && cdA*cdB<0) || onEdge(a,b,c,abC) || onEdge(a,b,d,abD) ||
          onEdge(c,d,a,cdA) || onEdge(c,d,b,cdB)) return false
    }
  }
  return Math.abs(area)>.002
}
export const generatedDesignPart = z.discriminatedUnion('shape',[
  z.strictObject({ ...partFields,shape:z.enum(builtinShapes) }),
  z.strictObject({ ...partFields,shape:z.literal('lathe'),
    profile:z.array(z.tuple([z.number().min(0).max(.5),normalized])).min(2).max(18),
  }).refine(({profile})=>profile.some(([radius])=>radius>=.01) &&
    profile.every(([,height],index)=>index===0 || height-profile[index-1][1]>=.004),
  'Use a turned profile with at least one positive radius and heights rising from bottom to top.'),
  z.strictObject({ ...partFields,shape:z.literal('extrusion'),plane:z.enum(['xy','xz']).optional(),outline:z.array(outlinePoint).min(3).max(18) })
    .refine(({outline})=>simpleOutline(outline),'Use one simple outline with distinct corners and no crossing edges.'),
  z.strictObject({ ...partFields,shape:z.literal('sweep'),closed:z.boolean().optional(),
    path:z.array(z.tuple([normalized,normalized,normalized,z.number().min(sweepRadiusMin).max(4)])).min(2).max(sweepPointLimit),
  }).superRefine(({path,size,closed},ctx)=>{
    const message = sweepIssue(path,size,!!closed)
    if (message) ctx.addIssue({ code:'custom',path:['path'],message })
  }),
  z.strictObject({ ...partFields,shape:z.literal('water'),material:z.literal('water'),
    outline:z.array(outlinePoint).min(3).max(18),
    flow:z.strictObject({
      direction:z.number().min(0).max(360).optional(),
      speed:z.number().min(0).max(2).optional(),
      ripple:z.number().min(0).max(1).optional(),
    }).optional(),
  }).refine(({outline})=>simpleOutline(outline),'Use one simple water outline with distinct corners and no crossing edges.')
    .refine(({joint,surface})=>joint===undefined && surface===undefined,'Water uses flow settings and stays level.'),
  z.strictObject({ ...partFields,shape:z.literal('terrain'),material:z.enum(terrainMaterials),
    heights:z.array(z.array(z.number().min(0).max(1)).min(2).max(terrainGridLimit)).min(2).max(terrainGridLimit),
    trail:z.strictObject({
      points:z.array(outlinePoint).min(2).max(10),width:z.number().min(.55).max(5),
      tint:z.string().regex(/^#[0-9a-f]{6}$/i).optional(),
    }).optional(),
  }).refine(({heights,joint})=>joint===undefined && heights.every(row=>row.length===heights[0].length),
    'Use a rectangular height grid and keep terrain stationary.')
    .refine(({trail})=>!trail || trail.points.every(([x,z],index)=>index===0 ||
      Math.hypot(x-trail.points[index-1][0],z-trail.points[index-1][1])>.004),
    'Use distinct consecutive trail points.'),
])
const joint = z.strictObject({
  at: vector, axis: z.enum(['x','y','z']),
  motion: z.enum(['turn','swing','glide','slide']), amount: z.number().min(.05).max(4), seconds: z.number().min(.25).max(30),
  direction:z.union([z.literal(-1),z.literal(1)]).optional(),
}).refine(value=>value.motion==='slide' || value.amount<=1.6 && value.direction===undefined &&
  (value.motion==='turn' || value.seconds>=2),
  'Use a .25–30 second cycle for turns and a 2–30 second cycle for glides and swings. Direction applies to slide joints.')
const light = z.strictObject({
  at:vector,color:z.string().regex(/^#[0-9a-f]{6}$/i),
  intensity:z.number().min(.1).max(60),range:z.number().min(.5).max(14),
  mode:z.enum(['always','dusk']).optional(),joint:jointIndex.optional(),
})
export const generatedDesign = z.strictObject({
  version: z.literal(1), name: z.string().trim().min(1).max(70),
  finish: z.enum(designFinishes), size: dimensions,
  parts: z.array(generatedDesignPart).min(1).max(64), joints: z.array(joint).max(4).optional(),
  lights:z.array(light).max(4).optional(),
}).refine(design => {
  const [width,height,depth] = design.size
  return design.parts.every(({ at:[x,y,z], size:[w,h,d], joint }) => {
    const motion = joint===undefined ? undefined : design.joints?.[joint]
    const inside = (x:number,y:number,z:number)=>Math.abs(x)+w/2<=width/2+.0001 && y-h/2>=-.0001 &&
      y+h/2<=height+.0001 && Math.abs(z)+d/2<=depth/2+.0001
    if (joint!==undefined && !motion || !inside(x,y,z)) return false
    if (motion?.motion!=='slide') return true
    const [dx,dy,dz] = slideTranslation(motion,1)
    return inside(x+dx,y+dy,z+dz)
  }) &&
    (design.joints?.every((_, index) => design.parts.some(part => part.joint === index)) ?? true)
}, 'Keep each part within its design dimensions throughout a slide and attach at least one part to every joint.')
  .refine(design=>{
    const [width,height,depth] = design.size
    const inside = (x:number,y:number,z:number)=>Math.abs(x)<=width/2+.0001 && y>=-.0001 &&
      y<=height+.0001 && Math.abs(z)<=depth/2+.0001
    return design.lights?.every(({at:[x,y,z],joint})=>{
      const motion = joint===undefined ? undefined : design.joints?.[joint]
      if (joint!==undefined && !motion || !inside(x,y,z)) return false
      if (motion?.motion!=='slide') return true
      const [dx,dy,dz] = slideTranslation(motion,1)
      return inside(x+dx,y+dy,z+dz)
    })??true
  },'Keep each light within the design dimensions throughout a slide and choose an existing joint.')

export const generatedMotionInputs = z.strictObject({ enabled:identifier.optional(),rate:identifier.optional(),travel:identifier.optional(),light:identifier.optional() })
export type GeneratedMotionInputs = z.infer<typeof generatedMotionInputs>
const placementFields = {
  rotation: z.int().min(0).max(3).default(0),
  elevation:z.number().min(0).max(6).optional(), artifact:worldArtifact.optional(),
  terrainAnchor:z.boolean().optional(),
  route:worldRoute.optional(),
  motionInputs:generatedMotionInputs.optional(),
}
const assembly = z.strictObject({ design:generatedDesign,...placementFields })
function validMotion({ design,artifact,motionInputs,route }:z.infer<typeof assembly>) {
  if (!motionInputs) return true
  const { enabled,rate,travel,light } = motionInputs
  if (!artifact || (!enabled && !rate && !travel && !light)) return false
  if ((enabled || rate) && !route && !design.joints?.length) return false
  if (enabled && !artifact.blocks.some(block=>block.id===enabled && block.type==='check')) return false
  if (travel && (!design.joints?.some(joint=>joint.motion==='slide') ||
    unitArtifactInput(artifact.blocks.find(block=>block.id===travel))===undefined)) return false
  if (light && (!design.lights?.length || unitArtifactInput(artifact.blocks.find(block=>block.id===light))===undefined)) return false
  return !rate || artifact.blocks.some(block=>block.id===rate && block.type==='number' && block.min>0 && block.max<=4)
}
const motionError = 'Bind moving geometry to a checkbox or a numeric rate with a positive range through 4×. Slide position and light brightness accept a checkbox or a number from 0 to 1.'
const staysGrounded = ({ terrainAnchor,design }:z.infer<typeof assembly>)=>!terrainAnchor || !design.parts.some(part=>part.shape==='terrain')
const anchorError = 'Terrain sets its own height. Use Follow terrain on objects placed on it.'
const canTravel = ({route,design}:z.infer<typeof assembly>)=>!route || !design.parts.some(part=>part.shape==='terrain' || part.shape==='water')
const routeError = 'Motion paths move props. Terrain and water surfaces remain in place.'
export const generatedAssembly = assembly.refine(validMotion,motionError).refine(staysGrounded,anchorError).refine(canTravel,routeError)
export type GeneratedAssembly = z.infer<typeof generatedAssembly>

export const generatedObjectPlacement = z.strictObject({
  id: identifier,
  ...placementFields,
  x: z.number().min(-10000).max(10000), z: z.number().min(-10000).max(10000),
})
export const generatedObject = generatedObjectPlacement.extend({ design:generatedDesign }).refine(({ x,z,rotation,design,route }) => {
  if (route) {
    const { minX,maxX,minZ,maxZ } = routeFootprint(route,rotation,design.size)
    return x+minX>=-10000 && x+maxX<=10000 && z+minZ>=-10000 && z+maxZ<=10000
  }
  const [w,,d] = design.size
  return Math.abs(x) + (rotation % 2 ? d : w)/2 <= 10000 && Math.abs(z) + (rotation % 2 ? w : d)/2 <= 10000
}, 'Keep the generated object and its path inside the map boundary.').refine(validMotion,motionError)
  .refine(staysGrounded,anchorError).refine(canTravel,routeError)

export type GeneratedDesign = z.infer<typeof generatedDesign>
export type GeneratedObject = z.infer<typeof generatedObject>
export type GeneratedPart = GeneratedDesign['parts'][number]

const hasChanges = (changes:object)=>Object.values(changes).some(value=>value!==undefined)
const partIndex = z.int().min(0).max(63)
const surfaceRevision = partFields.surface.unwrap().partial().refine(hasChanges).nullable().optional()
const partRevision = z.discriminatedUnion('type',[
  z.strictObject({ type:z.literal('update'),index:partIndex,changes:z.strictObject({
    label:partFields.label.unwrap().nullable().optional(),material:z.enum([...generatedMaterials,'earth','water']).optional(),
    at:partFields.at.optional(),size:partFields.size.optional(),joint:jointIndex.nullable().optional(),
    tint:partFields.tint.unwrap().nullable().optional(),surface:surfaceRevision,
  }).refine(hasChanges) }),
  z.strictObject({ type:z.literal('replace'),index:partIndex,part:generatedDesignPart }),
  z.strictObject({ type:z.literal('remove'),index:partIndex }),
  z.strictObject({ type:z.literal('append'),part:generatedDesignPart }),
])
const designRevision = z.strictObject({
  name:generatedDesign.shape.name.optional(),finish:generatedDesign.shape.finish.optional(),size:dimensions.optional(),
  joints:generatedDesign.shape.joints,lights:generatedDesign.shape.lights,
  parts:z.array(partRevision).min(1).max(64).optional(),
}).refine(hasChanges)
const routeRevision = z.strictObject({
  points:worldRoute.shape.points.optional(),mode:worldRoute.shape.mode.removeDefault().optional(),seconds:worldRoute.shape.seconds.optional(),
  offset:worldRoute.shape.offset,faceTravel:worldRoute.shape.faceTravel,
}).refine(hasChanges)
export const generatedObjectRevision = z.strictObject({
  x:generatedObjectPlacement.shape.x.optional(),z:generatedObjectPlacement.shape.z.optional(),
  rotation:placementFields.rotation.removeDefault().optional(),elevation:placementFields.elevation.unwrap().nullable().optional(),
  terrainAnchor:placementFields.terrainAnchor,route:routeRevision.nullable().optional(),design:designRevision.optional(),
}).refine(hasChanges,'Supply at least one change to the saved object.')

function reviseParts(parts:GeneratedPart[],edits:z.infer<typeof partRevision>[]) {
  const byIndex = new Map<number,GeneratedPart|null>()
  const added:GeneratedPart[] = []
  for (const edit of edits) {
    if (edit.type==='append') { added.push(edit.part); continue }
    const original = parts[edit.index]
    if (!original || byIndex.has(edit.index)) throw new Error('Choose an existing part index once per revision.')
    if (edit.type==='replace') byIndex.set(edit.index,edit.part)
    else if (edit.type==='remove') byIndex.set(edit.index,null)
    else {
      const {surface,...fields} = edit.changes
      const changed = Object.fromEntries(Object.entries(fields).map(([key,value])=>[key,value??undefined]))
      byIndex.set(edit.index,generatedDesignPart.parse({ ...original,...changed,
        ...(surface!==undefined && { surface:surface===null ? undefined : {...original.surface,...surface} }),
      }))
    }
  }
  return [...parts.flatMap((part,index)=>{
    const changed = byIndex.get(index)
    return changed===null ? [] : [changed??part]
  }),...added]
}

export function reviseGeneratedObject(object:GeneratedObject,changes:z.infer<typeof generatedObjectRevision>) {
  const { design,route,elevation,...placement } = changes
  const { parts,...fields } = design??{}
  return generatedObject.parse({ ...object,...placement,
    ...(elevation!==undefined && { elevation:elevation??undefined }),
    ...(route!==undefined && { route:route===null ? undefined : {...object.route,...route} }),
    ...(design && { design:{ ...object.design,...fields,
      parts:parts ? reviseParts(object.design.parts,parts) : object.design.parts,
    } }),
  })
}

export type GeneratedWater = Extract<GeneratedPart,{ shape:'water' }>
export type GeneratedTerrain = Extract<GeneratedPart,{ shape:'terrain' }>
export const defaultWaterFlow = { direction:20,speed:.22,ripple:.48 } as const
export type GeneratedTexture = Exclude<typeof generatedTextureStyles[number],'smooth'>
const generatedMaterialTextures:Partial<Record<GeneratedPart['material'],GeneratedTexture>> = {
  ceramic:'porcelain',enamel:'porcelain',wood:'ash-timber',metal:'brushed-metal',
}
export function generatedPartTexture({material,surface}:Pick<GeneratedPart,'material'|'surface'>) {
  if (surface?.texture==='smooth') return
  return surface?.texture??generatedMaterialTextures[material]
}
export type GeneratedJoint = NonNullable<GeneratedDesign['joints']>[number]
export type GeneratedLight = NonNullable<GeneratedDesign['lights']>[number]
export type DesignFinish = GeneratedDesign['finish']
type Part = GeneratedPart
type BuiltinPart = Extract<Part,{ shape:typeof builtinShapes[number] }>
const glaze: Record<DesignFinish,string> = { jade:'Celadon',peach:'Apricot',glacier:'Glacier',iris:'Iris' }

export function designFinishFor(brief: string): DesignFinish {
  if (/iris|purple|lavender|violet/i.test(brief)) return 'iris'
  if (/blue|ice|glacier|cobalt|navy/i.test(brief)) return 'glacier'
  if (/apricot|peach|pink|coral|orange|warm/i.test(brief)) return 'peach'
  return 'jade'
}

const buildPart = (shape: BuiltinPart['shape'], material: BuiltinPart['material'], at: Part['at'], size: Part['size'], joint?: number): BuiltinPart =>
  ({ shape,material,at,size,...(joint !== undefined && { joint }) })

function sculpture(finish: DesignFinish, still: boolean): GeneratedDesign {
  const joint = still ? undefined : 0
  return generatedDesign.parse({ version:1, name:glaze[finish]+' orbit sculpture', finish, size:[2.58,3.22,1.36],
    parts:[
      buildPart('shell','ceramic',[0,.095,0],[2.53,.19,1.33]),
      buildPart('shell','dark',[0,.194,0],[2.34,.072,1.16]),
      buildPart('shell','wood',[0,.243,0],[2.31,.056,1.13]),
      buildPart('column','enamel',[0,.478,0],[.77,.447,.71]),
      buildPart('arch','ceramic',[0,1.74,0],[2.04,2.62,.31]),
      buildPart('shell','metal',[0,1.318,0],[1.26,.148,.14]),
      buildPart('ring','metal',[0,1.99,0],[1.17,1.17,.088],joint),
      buildPart('ring','enamel',[0,1.99,.072],[.91,.91,.094],joint),
      buildPart('column','glass',[0,1.99,0],[.267,.382,.267],joint),
      buildPart('column','light',[0,1.99,.114],[.12,.194,.12],joint),
      ...[-.91,.91].map(x => buildPart('shell','light',[x,.294,0],[.212,.05,.095])),
    ], joints: still ? [] : [{ at:[0,1.99,0],axis:'y',motion:'turn',amount:1,seconds:12 }] })
}

function directory(finish: DesignFinish, still: boolean): GeneratedDesign {
  const joint = still ? undefined : 0
  const slots = [-.22,0,.22]
  return generatedDesign.parse({ version:1,name:glaze[finish]+' wayfinding totem',finish,size:[1.68,2.97,.94],
    parts:[
      buildPart('shell','ceramic',[0,.076,0],[1.63,.152,.91]),
      buildPart('shell','dark',[0,.171,0],[1.53,.059,.77]),
      buildPart('arch','ceramic',[0,1.496,0],[1.46,2.64,.53]),
      buildPart('shell','enamel',[0,1.336,0],[1.17,1.76,.33]),
      buildPart('panel','dark',[0,1.615,.175],[.99,.87,.064]),
      buildPart('panel','glass',[0,1.617,.218],[.853,.713,.035]),
      ...slots.flatMap((x, i) => [
        buildPart('shell',i===1?'enamel':'metal',[x,1.58,.244],[.124,.407,.019]),
        buildPart('panel','light',[x,1.839,.248],[.133,.034,.019]),
        buildPart('panel','wood',[x,.848,.205],[.102,.193,.035]),
      ]),
      buildPart('column','metal',[0,2.479,0],[.87,.077,.365]),
      buildPart('ring','enamel',[0,2.495,0],[.717,.717,.14],joint),
      buildPart('column','light',[0,2.49,0],[.129,.296,.129]),
    ], joints: still ? [] : [{ at:[0,2.495,0],axis:'y',motion:'turn',amount:1,seconds:15 }] })
}

function exchange(finish: DesignFinish, still: boolean): GeneratedDesign {
  const joint = still ? undefined : 0
  return generatedDesign.parse({ version:1,name:glaze[finish]+' seed exchange',finish,size:[2.6,2.8,1.42],
    parts:[
      buildPart('shell','ceramic',[0,.088,0],[2.53,.176,1.37]),
      buildPart('shell','dark',[0,.187,0],[2.24,.060,1.22]),
      buildPart('arch','ceramic',[0,1.471,-.035],[2.29,2.54,.988]),
      buildPart('shell','enamel',[0,.578,0],[1.97,.78,1.05]),
      buildPart('shell','wood',[0,.972,.033],[1.98,.115,1.24]),
      buildPart('panel','dark',[0,1.432,-.319],[1.39,.93,.091]),
      buildPart('shell','enamel',[0,2.312,.101],[1.74,.174,.824]),
      buildPart('panel','light',[0,2.254,.484],[1.24,.041,.042]),
      ...[-.52,0,.52].flatMap((x,i) => [
        buildPart('shell','metal',[x,1.071,.11],[.41,.089,.563]),
        buildPart('shell',i===1?'ceramic':'enamel',[x,1.214,.146],[.323,.249,.283]),
        buildPart('panel','light',[x,1.268,.292],[.154,.028,.016]),
        buildPart('panel','wood',[x,.575,.544],[.434,.368,.043]),
      ]),
      buildPart('panel','glass',[0,1.633,.408],[1.37,.796,.049],joint),
      buildPart('shell','metal',[0,1.279,.44],[1.30,.061,.034],joint),
    ], joints: still ? [] : [{ at:[0,1.633,.408],axis:'y',motion:'glide',amount:.59,seconds:9 }] })
}

export function artifactStand(artifact:WorldArtifact):GeneratedAssembly {
  const design = { ...directory('jade',true),name:'Celadon information stand' }
  return { design,rotation:0,artifact }
}

export function generateObjectFromBrief(input: string): GeneratedDesign | undefined {
  const brief = input.trim()
  if (!brief || brief.length > 360) return
  const finish = designFinishFor(brief)
  const still = /\b(static|still|stationary|motionless)\b|no motion/i.test(brief)
  if (/sculpture|orbit|kinetic|artwork/i.test(brief)) return sculpture(finish,still)
  if (/wayfind|directory|sign|totem/i.test(brief)) return directory(finish,still)
  if (/exchange|kiosk|seed|cabinet/i.test(brief)) return exchange(finish,still)
}

export function generatedDistrictObjects(brief: string): GeneratedObject[] {
  const finish = designFinishFor(brief)
  const kinds = /observatory|orbit|space/i.test(brief) ? [sculpture,directory,exchange]
    : /market|seed|exchange/i.test(brief) ? [exchange,sculpture,directory] : [directory,sculpture,exchange]
  const line = /promenade|avenue|linear/i.test(brief)
  const courtWidth = line ? 8.5 : 13.2
  const courtDepth = line ? 21 : 12.72
  const objects: GeneratedObject[] = [
    { id:'paving',x:0,z:0,rotation:0,design:generatedDesign.parse({ version:1,name:'Inset courtyard paving',finish,
      size:[courtWidth,.19,courtDepth],parts:[
        buildPart('shell','ceramic',[0,.052,0],[courtWidth,.104,courtDepth]),
        ...[-1,1].map(side => buildPart('panel','wood',[side*(courtWidth/2-.462),.11,0],[.54,.043,courtDepth-.64])),
        ...Array.from({length:line?16:10},(_,i) => buildPart('panel','metal',[0,.116,-courtDepth*.43+i*courtDepth*.86/(line?15:9)],[courtWidth-1.9,.021,.017])),
      ],
    }) },
  ]
  const positions: [number,number,number][] = line ? [[0,0,0],[-2.54,5.4,0],[2.51,-5.7,2]]
    : [[0,-1.2,0],[-4.1,2.35,1],[4.1,2.35,3]]
  for (const [index, [x,z,rotation]] of positions.entries()) {
    objects.push({ id:'commission-'+index,x,z,rotation,elevation:.117,design:kinds[index](finish,false),
      ...(index === 0 && { motionInputs:{ enabled:'drive',rate:'rate' },
        artifact:{ title:'District field notes',blocks:[
          { id:'brief',type:'text',text:brief },
          { id:'palette',type:'metric',label:'Material palette',value:glaze[finish] },
          { id:'inspect',type:'check',label:'Inspect the generated district',done:false },
          { id:'drive',type:'check',label:'Run the station mechanism',done:true },
          { id:'rate',type:'number',label:'Motion rate',value:1,min:.25,max:2,step:.25,unit:'×' },
          { id:'shift',type:'choice',label:'Shift',value:'day',options:[{id:'day',label:'Day'},{id:'evening',label:'Evening'}] },
          { id:'note',type:'notes',label:'Shift notes',value:'' },
          { id:'schedule',type:'chart',label:'Station motion',unit:'×',bars:[
            { label:'Current',input:'rate' },{ label:'Standard',value:1 },{ label:'Maximum',value:2 },
          ] },
        ],sections:[
          { title:'District brief',blocks:['brief','palette','inspect'] },
          { title:'Station controls',columns:2,blocks:['rate','shift','drive'] },
          { title:'Performance',blocks:['schedule'] },
          { title:'Handoff',blocks:['note'] },
        ] },
      }),
    })
  }
  const planter = generatedDesign.parse({ version:1,name:glaze[finish]+' rain garden',finish,size:[1.91,1.38,1.19],
    parts:[
      buildPart('shell','ceramic',[0,.088,0],[1.89,.176,1.16]),
      buildPart('shell','enamel',[0,.381,0],[1.82,.53,1.12]),
      buildPart('shell','dark',[0,.648,0],[1.59,.062,.856]),
      buildPart('sprig','leaf',[0,.986,0],[1.58,.658,.89]),
    ],
  })
  for (const [index,[x,z]] of [[-1,-1],[-1,1],[1,-1],[1,1]].entries()) {
    objects.push({ id:'rain-bed-'+index,x:x*(courtWidth/2-1.3),z:z*(courtDepth/2-1.03),elevation:.117,rotation:0,design:planter })
  }
  return objects
}
