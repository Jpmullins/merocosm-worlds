import type { GeneratedObject,GeneratedTerrain } from '../shared/generated-design.js'
import type { SiteLayout } from '../shared/society.js'
import { terrainSurface } from '../shared/generated-terrain.js'
import { siteMountHeight } from './luma-site-layout.js'

export const siteQuarterTurns = [[1,0],[0,1],[-1,0],[0,-1]] as const
const generatedFloorHeight = (floor:number,mountHeight=siteMountHeight)=>floor*7+mountHeight

export function placedTerrain(floor:number,item:GeneratedObject,part:GeneratedTerrain,mountHeight?:number) {
  const [cos,sin] = siteQuarterTurns[item.rotation]
  const [partX,partY,partZ] = part.at
  const [width,height,depth] = part.size
  const x=item.x+partX*cos+partZ*sin,z=item.z-partX*sin+partZ*cos
  const base=generatedFloorHeight(floor,mountHeight)+(item.elevation??0)+partY-height/2
  const halfX=(cos ? width : depth)/2,halfZ=(cos ? depth : width)/2
  const mesh = terrainSurface(part.heights)
  return {
    minX:x-halfX,maxX:x+halfX,minZ:z-halfZ,maxZ:z+halfZ,bottom:base,top:base+height,
    at(worldX:number,worldZ:number) {
      const dx=worldX-x,dz=worldZ-z
      const point = mesh.at((dx*cos-dz*sin)/width+.5,(dx*sin+dz*cos)/depth+.5)
      return { height:base+height*point.height,grade:Math.hypot(point.du*height/width,point.dv*height/depth) }
    },
  }
}

export function generatedSiteTerrain(layouts:readonly SiteLayout[],mountHeight?:number) {
  const tiles = new Map<number,ReturnType<typeof placedTerrain>[]>()
  for (const { floor,generated } of layouts) for (const item of generated??[]) for (const part of item.design.parts) {
    if (part.shape!=='terrain') continue
    const tile = placedTerrain(floor,item,part,mountHeight)
    const layer = tiles.get(floor)
    if (layer) layer.push(tile)
    else tiles.set(floor,[tile])
  }
  return {
    tiles,
    floorHeight:(floor:number)=>generatedFloorHeight(floor,mountHeight),
    heightAt(floor:number,x:number,z:number) {
      let height:number|undefined
      for (const tile of tiles.get(floor)??[]) {
        if (x<tile.minX || x>tile.maxX || z<tile.minZ || z>tile.maxZ) continue
        height=Math.max(height??-Infinity,tile.at(x,z).height)
      }
      return height
    },
  }
}

export function generatedPlacementHeight(floor:number,item:GeneratedObject,terrain?:ReturnType<typeof generatedSiteTerrain>) {
  const anchor = item.terrainAnchor ? terrain?.heightAt(floor,item.x,item.z) : undefined
  return (anchor??terrain?.floorHeight(floor)??generatedFloorHeight(floor))+(item.elevation??0)
}
