import type { GeneratedDesign, GeneratedJoint, GeneratedLight, GeneratedPart } from '../shared/generated-design.js'
import { sweepRadiusMin } from '../shared/generated-sweep.js'
import { slideTranslation } from '../shared/generated-slide.js'

export const partNames:Record<GeneratedPart['shape'],string> = {
  shell:'Rounded shell',column:'Column',arch:'Arch',ring:'Ring',panel:'Panel',fin:'Fin',
  sprig:'Plant',lathe:'Turned profile',extrusion:'Extruded outline',sweep:'Curved sweep',water:'Water surface',terrain:'Terrain',
}

export function changePartShape(part:GeneratedPart,shape:GeneratedPart['shape']):GeneratedPart {
  if (shape===part.shape) return part
  if (shape==='water') {
    const outline:[number,number][] = part.shape==='extrusion' && part.plane==='xz' ? part.outline :
      [[-.48,-.18],[-.27,-.48],[.24,-.44],[.49,-.16],[.40,.34],[.06,.49],[-.39,.36]]
    return { shape,material:'water',label:part.label,at:part.at,size:[part.size[0],Math.min(.04,part.size[1]),part.size[2]],outline }
  }
  if (shape==='terrain') return { shape,material:'earth',label:part.label,at:part.at,size:part.size,
    heights:[[0,.16,0],[.16,.78,.22],[0,.10,0]] }
  const fields = { label:part.label,material:part.material==='water' || part.material==='earth' ? 'ceramic' as const : part.material,
    at:part.at,size:part.size,joint:part.joint,tint:part.tint,surface:part.surface }
  if (shape==='lathe') return { ...fields,shape,profile:[[.38,-.5],[.48,-.38],[.31,.3],[.37,.5]] }
  if (shape==='extrusion') return part.shape==='water' ? { ...fields,shape,plane:'xz',outline:part.outline } :
    { ...fields,shape,outline:[[-.46,-.36],[.3,-.47],[.5,.07],[.23,.46],[-.4,.37]] }
  if (shape==='sweep') {
    const radius = Math.max(sweepRadiusMin,Math.min(.085,Math.min(...fields.size)*.15))
    const width = Math.min(.37,.5-radius/fields.size[0])
    const height = Math.min(.34,.5-radius/fields.size[1])
    return { ...fields,shape,path:[[-width,-height,0,radius],[0,height,0,radius],[width,-height,0,radius]] }
  }
  return { ...fields,shape }
}

export function newGeneratedPart():GeneratedPart {
  return { shape:'shell',material:'ceramic',at:[0,.13,0],size:[.67,.26,.55] }
}

export function fitAssetBounds(parts:readonly GeneratedPart[],joints:readonly GeneratedJoint[]=[],lights:readonly GeneratedLight[]=[]):GeneratedDesign['size'] {
  const roundOut = (number:number)=>Math.ceil((number-1e-9)*1000)/1000
  const origins = [...parts,...lights.map(light=>({ ...light,size:[0,0,0] }))]
  const positions = origins.flatMap(part=>{
    const joint = part.joint===undefined ? undefined : joints[part.joint]
    if (joint?.motion!=='slide') return [part]
    const [x,y,z]=slideTranslation(joint,1)
    return [part,{ ...part,at:[part.at[0]+x,part.at[1]+y,part.at[2]+z] }]
  })
  return [
    roundOut(Math.max(.012,...positions.map(part=>Math.abs(part.at[0])*2+part.size[0]))),
    roundOut(Math.max(.012,...positions.map(part=>part.at[1]+part.size[1]/2))),
    roundOut(Math.max(.012,...positions.map(part=>Math.abs(part.at[2])*2+part.size[2]))),
  ]
}

export function removeGeneratedJoint(design:GeneratedDesign,index:number):GeneratedDesign {
  function remap<T extends { joint?:number }>(part:T):T {
    return part.joint===undefined || part.joint<index ? part : { ...part,joint:part.joint===index ? undefined : part.joint-1 }
  }
  return {
    ...design,joints:design.joints?.filter((_,at)=>at!==index),
    parts:design.parts.map(remap),
    ...(design.lights && { lights:design.lights.map(remap) }),
  }
}
