import type { GeneratedJoint } from './generated-design.js'

export const slideFraction = (position:number)=>(1-Math.cos(Math.PI*position))/2

export function slideTranslation(joint:GeneratedJoint,position:number):[number,number,number] {
  const distance = joint.amount*(joint.direction??1)*slideFraction(position)
  return [joint.axis==='x'?distance:0,joint.axis==='y'?distance:0,joint.axis==='z'?distance:0]
}

export function advanceSlide(from:number,to:number,seconds:number,duration:number,rate:number) {
  const step = seconds/duration*rate
  return Math.abs(to-from)<=step+1e-9 ? to : from+Math.sign(to-from)*step
}
