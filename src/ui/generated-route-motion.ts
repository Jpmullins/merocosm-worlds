import type { GeneratedObject } from '../shared/generated-design.js'
import { makeWorldRoutePath,quarterTurnAxes } from '../shared/generated-route.js'
import type { generatedSiteTerrain } from './generated-terrain-layout.js'

export type WorldRoutePose = { x:number;y:number;z:number;yaw:number;progress:number }
export type RouteGuard = (floor:number,id:string,from:WorldRoutePose,to:WorldRoutePose)=>boolean
type RoutePlayback = { phase:number;yaw?:number }

export function makePlacedWorldRoute(floor:number,item:GeneratedObject,terrain:ReturnType<typeof generatedSiteTerrain>,playback?:RoutePlayback) {
  const route = item.route
  if (!route) return
  const path = makeWorldRoutePath(route)
  const faceTravel = route.faceTravel!==false
  const period = route.seconds
  const originYaw = item.rotation*Math.PI/2
  const [cos,sin] = quarterTurnAxes[item.rotation]
  const floorHeight = terrain.floorHeight(floor)
  const lift = item.elevation??0
  function sample(seconds:number):WorldRoutePose {
    const local = path.sample(seconds)
    const x=item.x+cos*local.x+sin*local.z, z=item.z-sin*local.x+cos*local.z
    const ground = item.terrainAnchor ? terrain.heightAt(floor,x,z) ?? floorHeight : floorHeight
    return { x,y:ground+lift+local.y,z,yaw:originYaw+(faceTravel ? local.yaw : 0),progress:local.progress }
  }
  let elapsed=(playback?.phase??0)*period, pose=sample(elapsed), blocked=false
  if (playback?.yaw!==undefined) pose.yaw=playback.yaw
  return {
    get pose() { return pose },
    get playback() { return { phase:elapsed/period,yaw:pose.yaw } },
    get blocked() { return blocked },
    advance(seconds:number,rate:number,guard?:RouteGuard) {
      const nextTime = elapsed+seconds*rate
      const next = sample(nextTime)
      const angle = next.yaw-pose.yaw
      next.yaw=pose.yaw+Math.atan2(Math.sin(angle),Math.cos(angle))*Math.min(1,8*seconds)
      blocked = !!guard?.(floor,item.id,pose,next)
      if (blocked) return false
      elapsed=nextTime%period
      pose=next
      return true
    },
    hold() { blocked=false },
  }
}
