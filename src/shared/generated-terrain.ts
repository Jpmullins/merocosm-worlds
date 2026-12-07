export const terrainGridLimit = 10
const subdivisions = 3

function interpolate(before:number,from:number,to:number,after:number,t:number) {
  const a = (to-before)/2, b = (after-from)/2
  const t2=t*t, t3=t2*t
  const value = (2*t3-3*t2+1)*from+(t3-2*t2+t)*a+(-2*t3+3*t2)*to+(t3-t2)*b
  return Math.max(Math.min(from,to),Math.min(Math.max(from,to),value))
}

function axisCurve(count:number,at:number,value:(index:number)=>number) {
  const start = Math.min(count-2,Math.floor(at))
  const from = value(start), to = value(start+1)
  return interpolate(start>0 ? value(start-1) : 2*from-to,from,to,
    start+2<count ? value(start+2) : 2*to-from,at-start)
}

export function resizeTerrainGrid(source:readonly (readonly number[])[],columns:number,rows:number) {
  return Array.from({length:rows},(_,z)=>Array.from({length:columns},(_,x)=>axisCurve(
    source.length,z/(rows-1)*(source.length-1),row=>axisCurve(source[row].length,x/(columns-1)*(source[row].length-1),column=>source[row][column]),
  )))
}

export function terrainSurface(heights:readonly (readonly number[])[]) {
  const columns = (heights[0].length-1)*subdivisions+1
  const rows = (heights.length-1)*subdivisions+1
  const vertices = resizeTerrainGrid(heights,columns,rows)

  // Sample the exact triangle used for this point in the rendered mesh.
  function at(u:number,v:number) {
    const x = Math.max(0,Math.min(1,u))*(columns-1), z = Math.max(0,Math.min(1,v))*(rows-1)
    const column = Math.min(columns-2,Math.floor(x)), row = Math.min(rows-2,Math.floor(z))
    const dx=x-column,dz=z-row
    const a=vertices[row][column],b=vertices[row][column+1],c=vertices[row+1][column],d=vertices[row+1][column+1]
    const du = dx+dz<=1 ? b-a : d-c
    const dv = dx+dz<=1 ? c-a : d-b
    const height = dx+dz<=1 ? a+dx*du+dz*dv : d-(1-dx)*du-(1-dz)*dv
    return { height,du:du*(columns-1),dv:dv*(rows-1) }
  }
  return { columns,rows,vertices,at }
}
