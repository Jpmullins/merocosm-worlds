import { siteKit } from '../shared/luma-site-kit.js'
import type { SiteLayout } from '../shared/society.js'
import type { GeneratedObject,GeneratedPart,GeneratedWater } from '../shared/generated-design.js'
import type { ArtifactDisplayAction } from '../shared/world-artifact.js'
import { sampleSweep } from '../shared/generated-sweep.js'
import { slideFraction,slideTranslation } from '../shared/generated-slide.js'
import type { GroundRect } from './luma-grounds.js'
import { siteMountHeight,sitePropBounds,turfSurfaceHeight } from './luma-site-layout.js'
import { walkEyeHeight } from './luma-walk-camera.js'
import { generatedPlacementHeight,generatedSiteTerrain,siteQuarterTurns } from './generated-terrain-layout.js'
import { routeFootprint } from '../shared/generated-route.js'
import { makePlacedWorldRoute } from './generated-route-motion.js'
import type { WorldRoutePose } from './generated-route-motion.js'

export type WalkControl = 'forward'|'back'|'left'|'right'|'lookLeft'|'lookRight'|'lookUp'|'lookDown'
export const worldWalkFov = 59
export const worldWalkLook = { yaw:.0048,pitch:.0039 }
export type WalkPose = { x:number;y:number;z:number;yaw:number;pitch:number }
export type WalkTarget = { floor:number;id:string;title:string;control?:{ label:string;action:ArtifactDisplayAction } }
export function sameWalkDisplayAction(a?:WalkTarget,b?:WalkTarget) {
  return !!(a?.control && b?.control && a.id===b.id && a.floor===b.floor &&
    a.control.action.id===b.control.action.id && a.control.action.kind===b.control.action.kind && a.control.label===b.control.label)
}
export type WorldWalk = {
  floor:number; keys:Set<WalkControl>; buttons:Set<WalkControl>; pose?:WalkPose
  suspended:boolean; report:(target?:WalkTarget)=>void; unavailable:()=>void
  inspect?:()=>void; activate?:()=>void; nudge?:(control:WalkControl)=>void
}
type Rect = { minX:number;maxX:number;minZ:number;maxZ:number }
type Solid = Rect & { bottom:number;top:number;surface?:boolean;water?:boolean;shoreline?:[number,number][];
  terrain?: (x:number,z:number)=>{height:number;grade:number} }
type SlidingSolid = { id:string;joint:number;start:Solid;shift:readonly [number,number,number] }
type IndexedSolid = Solid & { slide?:SlidingSolid;routed?:GeneratedObject }
export type WalkSpace = { bounds:Rect;ground:number;nearby:(x:number,z:number)=>readonly Solid[]
  blocksSlide:(id:string,joint:number,from:number,to:number,pose:WalkPose)=>boolean
  blocksRoute:(id:string,from:WorldRoutePose,to:WorldRoutePose,pose:WalkPose)=>boolean
}
export const walkRadius = .27
const eyeClearance = 1.72
const stepHeight = .40
const speed = 2.6
const tile = 4
const contact = .035
const walkableGrade = .84

const rect = ({x,z,width,depth}:GroundRect):Rect=>({
  minX:x-width/2,maxX:x+width/2,minZ:z-depth/2,maxZ:z+depth/2,
})
const clamp = (value:number,low:number,high:number)=>Math.max(low,Math.min(high,value))
const contains = (box:Rect,x:number,z:number,pad=0)=>x>=box.minX+pad && x<=box.maxX-pad &&
  z>=box.minZ+pad && z<=box.maxZ-pad
function overlaps(box:Solid,x:number,z:number) {
  const dx = x-clamp(x,box.minX,box.maxX), dz = z-clamp(z,box.minZ,box.maxZ)
  if (dx*dx+dz*dz >= walkRadius*walkRadius) return false
  if (!box.shoreline) return true
  let inside = false
  for (const [index,[x1,z1]] of box.shoreline.entries()) {
    const [x2,z2] = box.shoreline[(index+1)%box.shoreline.length]
    const edgeX=x2-x1,edgeZ=z2-z1
    const t = clamp(((x-x1)*edgeX+(z-z1)*edgeZ)/(edgeX*edgeX+edgeZ*edgeZ),0,1)
    if ((x-x1-edgeX*t)**2+(z-z1-edgeZ*t)**2 < walkRadius**2) return true
    if ((z1>z)!==(z2>z) && x<x1+(z-z1)*edgeX/edgeZ) inside=!inside
  }
  return inside
}
function sideContact(part:Solid,x:number,y:number,z:number) {
  return part.top>y+contact && part.bottom<y+eyeClearance-contact && overlaps(part,x,z)
}
function translatedSlide({start,shift:[x,y,z]}:SlidingSolid,position:number):Solid {
  const progress = slideFraction(position)
  return {
    minX:start.minX+x*progress,maxX:start.maxX+x*progress,minZ:start.minZ+z*progress,maxZ:start.maxZ+z*progress,
    bottom:start.bottom+y*progress,top:start.top+y*progress,
  }
}
function slideEnvelope(a:Solid,b:Solid):Solid {
  return {
    minX:Math.min(a.minX,b.minX),maxX:Math.max(a.maxX,b.maxX),
    minZ:Math.min(a.minZ,b.minZ),maxZ:Math.max(a.maxZ,b.maxZ),
    bottom:Math.min(a.bottom,b.bottom),top:Math.max(a.top,b.top),
  }
}

function routeHull(item:GeneratedObject,pose:WorldRoutePose):Solid {
  const [width,height,depth] = item.design.size
  const cos=Math.abs(Math.cos(pose.yaw)),sin=Math.abs(Math.sin(pose.yaw))
  const halfX=(width*cos+depth*sin)/2,halfZ=(width*sin+depth*cos)/2
  return { minX:pose.x-halfX,maxX:pose.x+halfX,minZ:pose.z-halfZ,maxZ:pose.z+halfZ,bottom:pose.y,top:pose.y+height }
}

function partVolume(object:GeneratedObject,part:GeneratedPart,at:GeneratedPart['at'],size:GeneratedPart['size'],floor:number,base:number):Solid {
  const [x,y,z] = at, [width,height,depth] = size
  const sideways = object.rotation%2===1
  const [cos,sin] = siteQuarterTurns[object.rotation]
  const joint = part.joint===undefined ? undefined : object.design.joints?.[part.joint]
  const motion = joint?.motion==='slide' ? undefined : joint
  // Moving parts reserve their sweep while lower slabs can support a step.
  const axis = motion ? ['x','y','z'].indexOf(motion.axis) : -1
  const sweep = motion?.motion==='glide' ? motion.amount : motion
    ? Math.hypot(...at.map((coordinate,index)=>index===axis ? 0 : Math.abs(coordinate-motion.at[index])+size[index]/2)) : 0
  const [extraX,extraY,extraZ] = at.map((_,index)=>(motion?.motion==='glide' ? axis===index : axis!==index) ? sweep : 0)
  return {
    ...rect({ x:object.x+x*cos+z*sin,z:object.z-x*sin+z*cos,floor,
      width:sideways ? depth+extraZ*2 : width+extraX*2,depth:sideways ? width+extraX*2 : depth+extraZ*2 }),
    bottom:base+y-height/2-extraY,top:base+y+height/2+extraY,
    surface:!motion && height<=.27 && Math.min(width,depth)>=.48,
  }
}

function generatedWaterVolume(object:GeneratedObject,part:GeneratedWater,floor:number,base:number):Solid {
  const [cos,sin] = siteQuarterTurns[object.rotation]
  const [localX,,localZ] = part.at
  const [width,,depth] = part.size
  const shoreline = part.outline.map(([u,v]):[number,number]=>{
    const x=localX+u*width, z=localZ+v*depth
    return [object.x+x*cos+z*sin,object.z-x*sin+z*cos]
  })
  return { ...partVolume(object,part,part.at,part.size,floor,base),surface:false,water:true,shoreline }
}

export function makeWorldWalkSpace(ground:GroundRect,walkY:number,layout:SiteLayout|undefined,buildings:readonly GroundRect[],water:readonly GroundRect[],
  slidePosition:(id:string,joint:number)=>number=()=>0,routePose?:(id:string)=>WorldRoutePose|undefined,
  room?:{mountHeight:number;furnishings:readonly Solid[]}):WalkSpace {
  const {floor} = ground
  const solids:IndexedSolid[] = [...room?.furnishings??[]]
  const slides = new Map<string,SlidingSolid[]>()
  const terrain = generatedSiteTerrain(layout ? [layout] : [],room?.mountHeight)
  const riders = new Map<string,{item:GeneratedObject;start:WorldRoutePose}>()
  for (const { at,...tile } of terrain.tiles.get(floor)??[]) solids.push({ ...tile,terrain:at })
  for (const prop of buildings) if (prop.floor===floor) {
    solids.push({ ...rect(prop),bottom:walkY,top:walkY+7 })
  }
  for (const cut of water) if (cut.floor===floor) {
    solids.push({ ...rect(cut),bottom:walkY-1,top:walkY+2,water:true })
  }
  for (const item of layout?.items??[]) {
    const {height} = siteKit[item.asset]
    const base = floor*7+siteMountHeight
    solids.push({ ...rect(sitePropBounds(item,floor)),bottom:base,top:base+height,surface:height<=.28 })
  }
  for (const object of layout?.generated??[]) {
    if (object.route) {
      const start = makePlacedWorldRoute(floor,object,terrain)!.pose
      const { minX,maxX,minZ,maxZ } = routeFootprint(object.route,object.rotation,object.design.size)
      riders.set(object.id,{ item:object,start })
      solids.push({ minX:object.x+minX,maxX:object.x+maxX,minZ:object.z+minZ,maxZ:object.z+maxZ,
        bottom:start.y,top:start.y+object.design.size[1],routed:object })
      continue
    }
    const base = generatedPlacementHeight(floor,object,terrain)
    for (const part of object.design.parts) {
      if (part.material==='leaf' || part.shape==='terrain') continue
      if (part.shape==='water') {
        solids.push(generatedWaterVolume(object,part,floor,base))
        continue
      }
      const joint = part.joint===undefined ? undefined : object.design.joints?.[part.joint]
      if (joint?.motion==='slide') {
        const [x,y,z] = part.at, [dx,dy,dz] = slideTranslation(joint,1)
        const start = partVolume(object,part,part.at,part.size,floor,base)
        const end = partVolume(object,part,[x+dx,y+dy,z+dz],part.size,floor,base)
        const slide:SlidingSolid = { id:object.id,joint:part.joint!,start,
          shift:[end.minX-start.minX,end.bottom-start.bottom,end.minZ-start.minZ] }
        const key = object.id+'/'+part.joint
        const group = slides.get(key)
        if (group) group.push(slide)
        else slides.set(key,[slide])
        solids.push({ ...slideEnvelope(start,end),slide })
        continue
      }
      if (part.shape==='sweep' && part.joint===undefined) {
        const samples = sampleSweep(part.path,part.size,!!part.closed)
        for (let i=0;i<samples.length-1;i+=3) {
          const section = samples.slice(i,i+4)
          const bounds = [0,1,2].map(axis=>[
            Math.min(...section.map(point=>point[axis]-point[3])),
            Math.max(...section.map(point=>point[axis]+point[3])),
          ])
          const [x,y,z] = bounds.map(([min,max],axis)=>part.at[axis]+(min+max)/2)
          const [w,h,d] = bounds.map(([min,max])=>max-min)
          solids.push({ ...partVolume(object,part,[x,y,z],[w,h,d],floor,base),surface:false })
        }
        continue
      }
      if (part.shape!=='arch' || part.joint!==undefined) {
        solids.push(partVolume(object,part,part.at,part.size,floor,base))
        continue
      }
      const [x,y,z] = part.at, [width,height,depth] = part.size
      const leg = width*.135, railHeight = height*.43
      solids.push(
        partVolume(object,part,[x-(width-leg)/2,y,z],[leg,height,depth],floor,base),
        partVolume(object,part,[x+(width-leg)/2,y,z],[leg,height,depth],floor,base),
        partVolume(object,part,[x,y+(height-railHeight)/2,z],[width,railHeight,depth],floor,base),
      )
    }
  }
  const buckets = new Map<string,IndexedSolid[]>(), large:IndexedSolid[] = []
  for (const solid of solids) {
    const minX = Math.floor((solid.minX-walkRadius)/tile),maxX = Math.floor((solid.maxX+walkRadius)/tile)
    const minZ = Math.floor((solid.minZ-walkRadius)/tile),maxZ = Math.floor((solid.maxZ+walkRadius)/tile)
    if ((maxX-minX+1)*(maxZ-minZ+1)>64) { large.push(solid);continue }
    for (let x=minX;x<=maxX;x++) for (let z=minZ;z<=maxZ;z++) {
      const key = x+':'+z, group = buckets.get(key)
      if (group) group.push(solid)
      else buckets.set(key,[solid])
    }
  }
  return {
    bounds:rect(ground),ground:walkY,
    nearby:(x,z)=>{
      const local = buckets.get(Math.floor(x/tile)+':'+Math.floor(z/tile))??[]
      const candidates = large.length ? [...local,...large] : local
      if (!slides.size && !riders.size) return candidates
      return candidates.map(part=>{
        if (part.slide) return translatedSlide(part.slide,slidePosition(part.slide.id,part.slide.joint))
        if (part.routed) return routeHull(part.routed,routePose?.(part.routed.id)??riders.get(part.routed.id)!.start)
        return part
      })
    },
    blocksSlide:(id,joint,from,to,pose)=>slides.get(id+'/'+joint)?.some(slide=>{
      const envelope = slideEnvelope(translatedSlide(slide,from),translatedSlide(slide,to))
      return sideContact(envelope,pose.x,pose.y,pose.z)
    })??false,
    blocksRoute:(id,from,to,pose)=>{
      const item = riders.get(id)?.item
      return !!item && sideContact(slideEnvelope(routeHull(item,from),routeHull(item,to)),pose.x,pose.y,pose.z)
    },
  }
}

function footAt(space:WalkSpace,x:number,z:number,previousY:number,spawning=false) {
  if (!contains(space.bounds,x,z,walkRadius)) return
  const solids = space.nearby(x,z)
  let y = space.ground, supported = false
  const overTerrain:{ height:number;inside:boolean;bottom:number }[] = []
  for (const part of solids) {
    if (part.terrain && overlaps(part,x,z)) {
      const sample = part.terrain(x,z)
      const inside = contains(part,x,z)
      overTerrain.push({ height:sample.height,inside,bottom:part.bottom })
      if (inside && sample.grade<=walkableGrade && (spawning || sample.height<=previousY+stepHeight) && sample.height>=y) {
        y=sample.height
        supported=true
      }
    } else if (part.surface && contains(part,x,z,.05) && part.top<=previousY+stepHeight && part.top>=y) {
      y=part.top
      supported=true
    }
  }
  if (overTerrain.some(part=>part.bottom<y+eyeClearance-contact &&
      part.height>y+(part.inside ? contact : stepHeight))) return
  if (solids.some(part=>!part.terrain && overlaps(part,x,z) &&
      (part.water ? !supported || !!part.shoreline && y<part.top+contact : part.top>y+contact && part.bottom<y+eyeClearance-contact &&
        !(part.surface && part.top<=previousY+stepHeight)))) return
  return y
}

export function walkSpawn(space:WalkSpace,focus:{x:number;z:number;height:number},heading:number):WalkPose|undefined {
  for (const radius of [6.5,4.5,8.5,2.7,1,0]) for (const offset of [0,.55,-.55,1.2,-1.2,Math.PI]) {
    const angle = heading+offset
    const x = clamp(focus.x+Math.sin(angle)*radius,space.bounds.minX+walkRadius,space.bounds.maxX-walkRadius)
    const z = clamp(focus.z+Math.cos(angle)*radius,space.bounds.minZ+walkRadius,space.bounds.maxZ-walkRadius)
    const y = footAt(space,x,z,space.ground+stepHeight,true)
    if (y===undefined) continue
    const pitch = Math.atan2(focus.height-y-walkEyeHeight,Math.max(1,Math.hypot(focus.x-x,focus.z-z)))
    return { x,y,z,yaw:Math.atan2(focus.x-x,focus.z-z),pitch:clamp(pitch,-.2,.16) }
  }
}

export function moveWorldWalk(pose:WalkPose,space:WalkSpace,seconds:number,active:(control:WalkControl)=>boolean) {
  const dt = Math.max(0,Math.min(.05,seconds))
  const twist = Number(active('lookRight'))-Number(active('lookLeft'))
  const tilt = Number(active('lookUp'))-Number(active('lookDown'))
  turnWorldWalk(pose,twist*dt*1.85,tilt*dt*1.25)
  const travel = Number(active('forward'))-Number(active('back'))
  const sidestep = Number(active('right'))-Number(active('left'))
  if (!travel && !sidestep) return !!(twist || tilt)
  const distance = speed*dt/Math.max(1,Math.hypot(travel,sidestep))
  const sin = Math.sin(pose.yaw), cos = Math.cos(pose.yaw)
  const dx = (sin*travel-cos*sidestep)*distance, dz = (cos*travel+sin*sidestep)*distance
  const nextX = dx ? footAt(space,pose.x+dx,pose.z,pose.y) : undefined
  if (nextX!==undefined) { pose.x+=dx;pose.y=nextX }
  const nextZ = dz ? footAt(space,pose.x,pose.z+dz,pose.y) : undefined
  if (nextZ!==undefined) { pose.z+=dz;pose.y=nextZ }
  return !!(twist || tilt || nextX!==undefined || nextZ!==undefined)
}

export function turnWorldWalk(pose:WalkPose,yaw:number,pitch:number) {
  pose.yaw = (pose.yaw+yaw)%(2*Math.PI)
  pose.pitch = clamp(pose.pitch+pitch,-1.2,1.2)
}

export function worldWalkGroundHeight(floor:number,bare:boolean) {
  return floor*7+(bare ? 0 : turfSurfaceHeight)
}
