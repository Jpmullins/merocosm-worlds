import { z } from 'zod'
import { sampleSweep } from './generated-sweep.js'
import type { SweepPoint } from './generated-sweep.js'

export const worldRoutePointLimit = 16
const lateral = z.number().min(-42).max(42)
const waypoint = z.tuple([lateral,z.number().min(0).max(18),lateral])
export const worldRoute = z.strictObject({
  points:z.array(waypoint).min(2).max(worldRoutePointLimit),
  mode:z.enum(['loop','return']).default('loop'),
  seconds:z.number().min(3).max(180),
  offset:z.number().min(0).max(1).optional(),
  faceTravel:z.boolean().optional(),
}).refine(({points,mode})=>mode!=='loop' || points.length>=3,'Give a loop at least three waypoints.')
  .refine(({points,mode})=>points.every(([x,y,z],index)=>{
    const next = points[index+1] ?? (mode==='loop' ? points[0] : undefined)
    return !next || Math.hypot(x-next[0],y-next[1],z-next[2])>=.1
  }),'Separate neighboring waypoints by at least 0.1 m.')
  .refine(({points,mode})=>points.every((point,index)=>{
    const previous = points[index-1] ?? (mode==='loop' ? points.at(-1) : undefined)
    const next = points[index+1] ?? (mode==='loop' ? points[0] : undefined)
    if (!previous || !next) return true
    const a = point.map((value,axis)=>value-previous[axis])
    const b = point.map((value,axis)=>next[axis]-value)
    return a.reduce((dot,value,axis)=>dot+value*b[axis],0)>-.995*Math.hypot(...a)*Math.hypot(...b)
  }),'Use a bend at each waypoint instead of reversing direction inside the path.')
export type WorldRoute = z.infer<typeof worldRoute>
export type WorldRoutePoint = z.infer<typeof waypoint>

export const quarterTurnAxes = [[1,0],[0,1],[-1,0],[0,-1]] as const

export function routeFootprint(route:WorldRoute,rotation:number,size:readonly [number,number,number]) {
  const [cos,sin] = quarterTurnAxes[rotation]
  const xs = route.points.map(([x,,z])=>x*cos+z*sin), zs = route.points.map(([x,,z])=>z*cos-x*sin)
  const [w,,d] = size
  const radius = Math.hypot(w,d)/2
  return { minX:Math.min(0,...xs)-radius,maxX:Math.max(0,...xs)+radius,
    minZ:Math.min(0,...zs)-radius,maxZ:Math.max(0,...zs)+radius }
}

export function sampleWorldRoute(route:WorldRoute) {
  return sampleSweep(route.points.map(point=>[...point,0] as SweepPoint),[1,1,1],route.mode==='loop')
}

export function makeWorldRoutePath(route:WorldRoute) {
  const points = sampleWorldRoute(route)
  const ends = [0]
  for (let index=1;index<points.length;index++) {
    const a=points[index-1],b=points[index]
    ends.push(ends[index-1]+Math.hypot(b[0]-a[0],b[1]-a[1],b[2]-a[2]))
  }
  const length=ends.at(-1)!
  function sample(elapsed:number) {
    const time = ((elapsed/route.seconds+(route.offset??0))%1+1)%1
    const returning = route.mode==='return' && time>.5
    const progress = route.mode==='loop' ? time : (1-Math.cos(time*2*Math.PI))/2
    const distance = length*progress
    let first=0,last=ends.length-2
    while (first<last) {
      const mid=(first+last)>>1
      if (distance>ends[mid+1]) first=mid+1
      else last=mid
    }
    const a=points[first],b=points[first+1]
    const t=Math.max(0,Math.min(1,(distance-ends[first])/Math.max(1e-9,ends[first+1]-ends[first])))
    const dx=b[0]-a[0],dz=b[2]-a[2]
    const yaw = Math.atan2(dx,dz)+(returning ? Math.PI : 0)
    return { x:a[0]+dx*t,y:a[1]+(b[1]-a[1])*t,z:a[2]+dz*t,yaw,progress }
  }
  return { sample }
}
