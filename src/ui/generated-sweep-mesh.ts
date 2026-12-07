import { BufferGeometry,Float32BufferAttribute,Quaternion,Vector3 } from 'three'
import type { GeneratedPart } from '../shared/generated-design.js'
import { sampleSweep } from '../shared/generated-sweep.js'
import type { MaterialTile } from './generated-surface-textures.js'

type SweepPart = Extract<GeneratedPart,{shape:'sweep'}>
const sides = 16
const circle = Array.from({length:sides+1},(_,side)=>{
  const angle = (side%sides)/sides*2*Math.PI
  return { x:Math.cos(angle),y:Math.sin(angle) }
})

export function generatedSweepGeometry(part:SweepPart,tile?:MaterialTile) {
  const samples = sampleSweep(part.path,part.size,!!part.closed)
  const centers = samples.map(([x,y,z])=>new Vector3(x,y,z))
  const last = samples.length-1
  const arc = [0]
  for (let i=1;i<=last;i++) arc.push(arc[i-1]+centers[i].distanceTo(centers[i-1]))
  const length = arc[last]
  const averageRadius = samples.reduce((sum,point)=>sum+point[3],0)/samples.length
  const repeatsAcross = tile ? Math.max(1,Math.round(2*Math.PI*averageRadius/tile[0])) : 1
  const repeatsAlong = tile ? part.closed ? Math.max(1,Math.round(length/tile[1])) : length/tile[1] : 1
  const up = new Vector3(0,1,0), right = new Vector3(1,0,0)
  const rotation = new Quaternion()
  const frames:{ normal:Vector3;tangent:Vector3;slope:number }[] = []
  for (let i=0;i<=last;i++) {
    const before = i===0 ? (part.closed ? last-1 : 0) : i-1
    const after = i===last ? (part.closed ? 1 : last) : i+1
    const delta = new Vector3().subVectors(centers[after],centers[before])
    const span = delta.length()
    const tangent = delta.normalize()
    const previous = frames[i-1]
    const normal = previous ? previous.normal.clone().applyQuaternion(rotation.setFromUnitVectors(previous.tangent,tangent)) :
      new Vector3().crossVectors(tangent,Math.abs(tangent.y)<.9 ? up : right).normalize()
    frames.push({ normal,tangent,slope:(samples[after][3]-samples[before][3])/span })
  }
  // Close a 3D loop without a visible twist at the seam.
  if (part.closed) {
    const head = frames[0], tail = frames[last]
    const sine = head.tangent.dot(new Vector3().crossVectors(tail.normal,head.normal))
    const twist = Math.atan2(sine,tail.normal.dot(head.normal))
    for (const [i,frame] of frames.entries()) frame.normal.applyAxisAngle(frame.tangent,twist*arc[i]/length)
  }

  const positions:number[] = [], normals:number[] = [], uv:number[] = [], indices:number[] = []
  const radial = new Vector3(), across = new Vector3(), vertex = new Vector3(), normal = new Vector3()
  const row = circle.length
  for (const [i,frame] of frames.entries()) {
    across.crossVectors(frame.tangent,frame.normal)
    for (const [j,unit] of circle.entries()) {
      radial.copy(frame.normal).multiplyScalar(unit.x).addScaledVector(across,unit.y)
      vertex.copy(centers[i]).addScaledVector(radial,samples[i][3])
      normal.copy(radial).addScaledVector(frame.tangent,-frame.slope).normalize()
      positions.push(vertex.x,vertex.y,vertex.z)
      normals.push(normal.x,normal.y,normal.z)
      if (tile) uv.push(j/sides*repeatsAcross,arc[i]/length*repeatsAlong)
      else uv.push(arc[i]/length,j/sides)
      if (i===last || j===sides) continue
      const a = i*row+j
      indices.push(a,a+1,a+row,a+1,a+row+1,a+row)
    }
  }
  if (!part.closed) for (const i of [0,last]) {
    const centerIndex = positions.length/3, rim = centerIndex+1
    const center = centers[i]
    normal.copy(frames[i].tangent).multiplyScalar(i===0 ? -1 : 1)
    positions.push(center.x,center.y,center.z)
    normals.push(normal.x,normal.y,normal.z)
    uv.push(.5,.5)
    for (let j=0;j<sides;j++) {
      const at = (i*row+j)*3
      positions.push(positions[at],positions[at+1],positions[at+2])
      normals.push(normal.x,normal.y,normal.z)
      if (tile) uv.push(.5+circle[j].x*samples[i][3]/tile[0],.5+circle[j].y*samples[i][3]/tile[1])
      else uv.push(.5+circle[j].x*.5,.5+circle[j].y*.5)
      const current = rim+j, next = rim+(j+1)%sides
      if (i===0) indices.push(centerIndex,next,current)
      else indices.push(centerIndex,current,next)
    }
  }
  const geometry = new BufferGeometry()
  geometry.setAttribute('position',new Float32BufferAttribute(positions,3))
  geometry.setAttribute('normal',new Float32BufferAttribute(normals,3))
  geometry.setAttribute('uv',new Float32BufferAttribute(uv,2))
  geometry.setIndex(indices)
  return geometry
}
