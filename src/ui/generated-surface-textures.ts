import type { BufferGeometry,MeshStandardMaterial } from 'three'
import catalog from '../shared/luma-surface-materials.json' with { type:'json' }
import type { GeneratedPart,GeneratedTexture } from '../shared/generated-design.js'
import { loadLumaSurface } from './luma-surface-materials.js'

export type MaterialTile = [width:number,length:number]
const axes = ['x','y','z']
const faceAxes = [[1,2],[0,2],[0,1]]

export function generatedMaterialTile(part:GeneratedPart,texture:GeneratedTexture):MaterialTile {
  const [width,length] = catalog[texture].tileMeters
  const scale = part.surface?.scale??1
  return [width*scale,length*scale]
}

// Positions are local to the part. The UVs travel with the mesh, including on a moving joint.
export function mapGeneratedSurface(part:GeneratedPart,source:BufferGeometry,tile:MaterialTile) {
  if (part.shape==='sweep') return source
  const geometry = source.index ? source.toNonIndexed() : source
  if (geometry!==source) source.dispose()
  const position = geometry.getAttribute('position'), uv = geometry.getAttribute('uv')
  const [tileWidth,tileLength] = tile
  if (part.shape==='ring') {
    const repeatsAcross = Math.max(1,Math.round(Math.PI*part.size[2]/tileWidth))
    const repeatsAround = Math.max(1,Math.round(Math.PI*(part.size[0]+part.size[1])/(2*tileLength)))
    for (let index=0;index<uv.count;index++) uv.setXY(index,uv.getY(index)*repeatsAcross,uv.getX(index)*repeatsAround)
    return geometry
  }
  const turned = part.shape==='lathe' || part.shape==='column'
  const repeats = Math.max(1,Math.round(Math.PI*(part.size[0]+part.size[2])/(2*tileWidth)))
  const grain = axes.indexOf(part.surface?.grain??'')
  const get = (index:number,axis:number)=>position.getComponent(index,axis)
  for (let index=0;index<position.count;index+=3) {
    if (turned && Math.max(Math.abs(position.getY(index)-position.getY(index+1)),
      Math.abs(position.getY(index)-position.getY(index+2)))>.000001) {
      for (let vertex=index;vertex<index+3;vertex++) uv.setXY(vertex,uv.getX(vertex)*repeats,position.getY(vertex)/tileLength)
      continue
    }
    const ax = position.getX(index+1)-position.getX(index), ay = position.getY(index+1)-position.getY(index)
    const az = position.getZ(index+1)-position.getZ(index), bx = position.getX(index+2)-position.getX(index)
    const by = position.getY(index+2)-position.getY(index), bz = position.getZ(index+2)-position.getZ(index)
    const normal = [ay*bz-az*by,az*bx-ax*bz,ax*by-ay*bx]
    const face = normal.reduce((best,value,axis)=>Math.abs(value)>Math.abs(normal[best]) ? axis : best,0)
    const [first,second] = faceAxes[face]
    const length = grain===first || grain===second ? grain : part.size[first]>=part.size[second] ? first : second
    const width = length===first ? second : first
    const sign = ((width+1)%3===length ? 1 : -1)*(normal[face]<0 ? -1 : 1)
    for (let vertex=index;vertex<index+3;vertex++) {
      uv.setXY(vertex,sign*get(vertex,width)/tileWidth,get(vertex,length)/tileLength)
    }
  }
  return geometry
}

export function applyGeneratedSurface(material:MeshStandardMaterial,id:GeneratedTexture|undefined) {
  if (!id || typeof document==='undefined') return
  let live = true
  const cancel = ()=>{
    live = false
    material.removeEventListener('dispose',cancel)
  }
  material.addEventListener('dispose',cancel)
  return loadLumaSurface(id).then(maps=>{
    if (!live) return
    material.map = maps.color
    material.normalMap = maps.normal
    material.roughnessMap = maps.roughness
    material.normalScale.setScalar(catalog[id].normalStrength)
    material.roughness = 1
    material.userData.generatedTexture = id
    material.needsUpdate = true
  }).catch(()=>{})
}
