import { CanvasTexture,Matrix4,Mesh,MeshBasicMaterial,PlaneGeometry,SRGBColorSpace } from 'three'
import { artifactMount,artifactReadout,artifactReadoutPixels,fieldControls,readoutRows } from '../shared/artifact-readout.js'
import type { ArtifactReadout } from '../shared/artifact-readout.js'
import type { WorldArtifact } from '../shared/world-artifact.js'
import type { ReadWorldSignal } from '../shared/world-readings.js'

const palette = {
  frame:'#42676b',surface:'#132f35',panel:'#1b3d43',line:'#32535a',
  text:'#f4f7f3',muted:'#c8dedc',mint:'#8cd9bb',amber:'#eccc92',
}

function fit(context:CanvasRenderingContext2D,value:string,width:number) {
  if (context.measureText(value).width<=width) return value
  const chars = [...value]
  let lo = 0, hi = chars.length
  while (lo<hi) {
    const mid = Math.ceil((lo+hi)/2)
    if (context.measureText(chars.slice(0,mid).join('')+'…').width<=width) lo=mid
    else hi=mid-1
  }
  return chars.slice(0,lo).join('').trimEnd()+'…'
}

function copyLines(context:CanvasRenderingContext2D,text:string,width:number) {
  const words = text.trim().split(/\s+/)
  let index = 0
  let line = ''
  while (index<words.length) {
    const next = line ? line+' '+words[index] : words[index]
    if (context.measureText(next).width>width && line) break
    line = next
    index++
  }
  return [fit(context,line,width),fit(context,words.slice(index).join(' '),width)]
}

export function paintArtifactReadout(context:CanvasRenderingContext2D,frame:ArtifactReadout) {
  const width = artifactReadoutPixels
  context.fillStyle = palette.frame
  context.fillRect(0,0,width,frame.pixels)
  context.fillStyle = palette.surface
  context.fillRect(5,5,width-10,frame.pixels-10)
  context.fillStyle = palette.mint
  context.fillRect(23,25,5,30)
  context.font = '600 34px sans-serif'
  context.fillStyle = palette.text
  context.fillText(fit(context,frame.title,558),43,52)
  for (const {row,top,height} of readoutRows(frame)) {
    if (row.kind==='field') {
      context.fillStyle = palette.panel
      context.fillRect(23,top,width-46,height-5)
      context.fillStyle = palette.muted
      context.font = '22px sans-serif'
      context.fillText(fit(context,row.label,row.control ? 312 : 335),35,top+30)
      if (row.control?.type!=='toggle') {
        context.fillStyle = palette.text
        context.font = '600 24px sans-serif'
        const value = fit(context,row.value,row.control ? 146 : 221)
        const left = row.control ? 480-context.measureText(value).width/2 : width-35-context.measureText(value).width
        context.fillText(value,left,top+30)
      }
      for (const control of fieldControls(row,top)) {
        context.fillStyle = control.enabled ? palette.line : palette.surface
        context.fillRect(control.x,control.y,control.width,control.height)
        context.strokeStyle = control.enabled ? '#5b8386' : palette.line
        context.strokeRect(control.x+.5,control.y+.5,control.width-1,control.height-1)
        context.font = control.action.kind==='toggle' ? '600 20px sans-serif' : '600 26px sans-serif'
        context.fillStyle = !control.enabled ? '#799394' : row.control?.type==='toggle' && !row.control.checked ? palette.amber : palette.mint
        const glyphWidth = context.measureText(control.glyph).width
        context.fillText(control.glyph,control.x+(control.width-glyphWidth)/2,top+30)
      }
    } else if (row.kind==='text') {
      context.fillStyle = palette.muted
      if (row.label) {
        context.font = '600 20px sans-serif'
        context.fillText(fit(context,row.label,574),30,top+21)
      }
      context.font = '22px sans-serif'
      const lines = copyLines(context,row.text,574)
      const first = top+(row.label ? 48 : 24)
      for (const [i,line] of lines.entries()) context.fillText(line,30,first+i*24)
    } else {
      context.fillStyle = palette.text
      context.font = '600 23px sans-serif'
      context.fillText(fit(context,row.label,574),30,top+25)
      for (const [index,bar] of row.bars.entries()) {
        const y = top+39+index*34
        const start = 174, span = 274
        context.fillStyle = palette.line
        context.fillRect(start,y+5,span,12)
        context.fillStyle = index===0 ? palette.mint : '#77a9b1'
        context.fillRect(start+span*bar.start,y+5,span*bar.length,12)
        context.fillStyle = palette.muted
        context.fillRect(start+span*row.axis,y+2,1,18)
        context.font = '20px sans-serif'
        context.fillText(fit(context,bar.label,134),30,y+19)
        const value = fit(context,bar.value,140)
        context.fillText(value,width-35-context.measureText(value).width,y+19)
      }
    }
  }
}

type Nameplate = { label:string;summary:string }
function paintNameplate(context:CanvasRenderingContext2D,title:string,{label,summary}:Nameplate) {
  context.fillStyle = '#193a3c'
  context.fillRect(0,0,560,210)
  context.fillStyle = '#91dbbd'
  context.fillRect(0,0,12,210)
  context.font = '600 25px sans-serif'
  context.fillText(label,36,49)
  context.fillStyle = '#f3e9d6'
  context.font = '600 36px sans-serif'
  context.fillText(fit(context,title,492),36,112)
  context.fillStyle = '#bcdbcf'
  context.font = '24px sans-serif'
  context.fillText(fit(context,summary,492),36,166)
}

export function makeArtifactDisplay(base:Matrix4,designSize:readonly [number,number,number]) {
  if (typeof document==='undefined') return
  const canvas = document.createElement('canvas')
  const context = canvas.getContext('2d')
  if (!context) return
  const geometry = new PlaneGeometry(1,1)
  const material = new MeshBasicMaterial({ toneMapped:false })
  const screen = new Mesh(geometry,material)
  const local = new Matrix4()
  screen.matrixAutoUpdate = false
  let texture:CanvasTexture|undefined
  let previousPaint = '', previousMount = '', paints = 0
  let live: {width:number;blocks:number}|undefined
  function reposition() {
    screen.matrix.multiplyMatrices(base,local)
    screen.matrixWorldNeedsUpdate = true
  }

  return {
    screen,reposition,
    get status() { return live && { ...live,paints } },
    update(artifact:WorldArtifact,nameplate:Nameplate,read?:ReadWorldSignal) {
      const frame = artifactReadout(artifact,read)
      const mount = artifactMount(artifact,frame,designSize)
      const mountKey = JSON.stringify(mount)
      if (mountKey!==previousMount) {
        const [x,y,z] = mount.at
        local.makeScale(mount.width,mount.height,1).setPosition(x,y,z)
        reposition()
        previousMount = mountKey
      }
      live = frame && { width:mount.width,blocks:frame.rows.length }
      const paintKey = JSON.stringify(frame??[artifact.title,nameplate])
      if (paintKey===previousPaint) return
      const width = frame ? artifactReadoutPixels : 560
      const height = frame?.pixels??210
      if (!texture || canvas.width!==width || canvas.height!==height) {
        canvas.width = width
        canvas.height = height
        texture?.dispose()
        texture = new CanvasTexture(canvas)
        texture.colorSpace = SRGBColorSpace
        material.map = texture
        material.needsUpdate = true
      }
      if (frame) paintArtifactReadout(context,frame)
      else paintNameplate(context,artifact.title,nameplate)
      screen.userData.artifactReadout = frame
      texture.needsUpdate = true
      previousPaint = paintKey
      paints++
    },
    dispose() { geometry.dispose();material.dispose();texture?.dispose() },
  }
}
