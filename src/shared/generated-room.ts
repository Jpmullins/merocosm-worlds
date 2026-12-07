import type { GeneratedObject } from './generated-design.js'
import { routeFootprint } from './generated-route.js'

export const roomObjectHalfWidth = 4.5
export const roomFloorSurface = .22

export function roomObjectIssue(object:GeneratedObject) {
  const [width,height,depth] = object.design.size
  const [halfX,halfZ] = object.rotation%2 ? [depth/2,width/2] : [width/2,depth/2]
  const { minX,maxX,minZ,maxZ } = object.route ? routeFootprint(object.route,object.rotation,object.design.size)
    : { minX:-halfX,maxX:halfX,minZ:-halfZ,maxZ:halfZ }
  if (object.x+minX < -roomObjectHalfWidth || object.x+maxX > roomObjectHalfWidth ||
      object.z+minZ < -roomObjectHalfWidth || object.z+maxZ > roomObjectHalfWidth) {
    return 'Keep the object and its path within the room floor.'
  }
  const routeHeight = object.route ? Math.max(...object.route.points.map(point=>point[1])) : 0
  if (roomFloorSurface+(object.elevation??0)+height+routeHeight>7) return 'Keep the object below the next floor.'
}
