export type SweepPoint = [x:number,y:number,z:number,radius:number]
type Size = readonly [number,number,number]
export const sweepPointLimit = 12
export const sweepRadiusMin = .004

export function blendSweepPoint(a:SweepPoint,b:SweepPoint,t:number):SweepPoint {
  return [
    a[0]+(b[0]-a[0])*t,
    a[1]+(b[1]-a[1])*t,
    a[2]+(b[2]-a[2])*t,
    a[3]+(b[3]-a[3])*t,
  ]
}

const physicalPoint = ([x,y,z,radius]:SweepPoint,[w,h,d]:Size):SweepPoint=>[x*w,y*h,z*d,radius]

export function sweepIssue(path:readonly SweepPoint[],size:Size,closed:boolean) {
  if (path.length<(closed ? 3 : 2)) return 'Use at least 3 path points for a closed sweep.'
  const knots = path.map(point=>physicalPoint(point,size))
  const directions:number[][] = []
  for (const [index,point] of knots.entries()) {
    if (size.some((extent,axis)=>Math.abs(point[axis])+point[3]>extent/2+.000001)) {
      return 'Keep the curve and each radius inside the part dimensions.'
    }
    const next = knots[index+1] ?? (closed ? knots[0] : undefined)
    if (!next) continue
    const direction = size.map((_,axis)=>next[axis]-point[axis])
    const length = Math.hypot(...direction)
    if (length<.001) return 'Separate adjacent sweep points by at least 1 mm.'
    directions.push(direction.map(value=>value/length))
  }
  for (const [index,incoming] of directions.entries()) {
    const outgoing = directions[index+1] ?? (closed ? directions[0] : undefined)
    if (outgoing && incoming.reduce((dot,value,axis)=>dot+value*outgoing[axis],0)<-.995) {
      return 'Give the sweep a bend instead of doubling back at a point.'
    }
  }
}

// Quadratic spans share midpoints, keeping both the centre and radius inside the authored bounds.
export function sampleSweep(path:readonly SweepPoint[],size:Size,closed:boolean):SweepPoint[] {
  const knots = path.map(point=>physicalPoint(point,size))
  const first = knots[0], last = knots.at(-1)!
  const center = (a:SweepPoint,b:SweepPoint)=>blendSweepPoint(a,b,.5)
  const samples = [closed ? center(last,first) : first]
  for (const [index,knot] of knots.entries()) {
    const previous = knots[index-1] ?? (closed ? last : undefined)
    const next = knots[index+1] ?? (closed ? first : undefined)
    const start = previous ? center(previous,knot) : knot
    const end = next ? center(knot,next) : knot
    if (!previous || !next) {
      samples.push(end)
      continue
    }
    for (let step=1;step<=8;step++) {
      const t = step/8
      samples.push(blendSweepPoint(blendSweepPoint(start,knot,t),blendSweepPoint(knot,end,t),t))
    }
  }
  return samples
}
