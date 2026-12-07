import { BufferGeometry, Color, Float32BufferAttribute, Vector2 } from 'three'
import type { MeshStandardMaterial } from 'three'
import type { GeneratedTerrain } from '../shared/generated-design.js'
import { terrainSurface } from '../shared/generated-terrain.js'

export function generatedTerrainGeometry(part:GeneratedTerrain) {
  const { columns,rows,vertices } = terrainSurface(part.heights)
  const [width,height,depth] = part.size
  const positions:number[] = [],uvs:number[] = [],indices:number[] = []
  for (const [z,row] of vertices.entries()) for (const [x,amount] of row.entries()) {
    const u=x/(columns-1), v=z/(rows-1)
    positions.push((u-.5)*width,(amount-.5)*height,(v-.5)*depth)
    uvs.push(u,v)
    if (x<columns-1 && z<rows-1) {
      const index = z*columns+x
      indices.push(index,index+columns,index+1,index+1,index+columns,index+columns+1)
    }
  }
  const perimeter = [
    ...Array.from({length:columns-1},(_,x)=>x),
    ...Array.from({length:rows-1},(_,z)=>z*columns+columns-1),
    ...Array.from({length:columns-1},(_,x)=>(rows-1)*columns+columns-1-x),
    ...Array.from({length:rows-1},(_,z)=>(rows-1-z)*columns),
  ]
  // Duplicate the rim so the grass top and the exposed sides keep their own normals.
  for (const [i,a] of perimeter.entries()) {
    const b = perimeter[(i+1)%perimeter.length]
    if (positions[a*3+1]<=-height/2 && positions[b*3+1]<=-height/2) continue
    const index=positions.length/3
    for (const [vertex,base] of [[a,false],[b,false],[a,true],[b,true]] as const) {
      const [x,y,z] = positions.slice(vertex*3,vertex*3+3)
      positions.push(x,base ? -height/2 : y,z)
      uvs.push(x/width+.5,base ? 0 : y/height+.5)
    }
    indices.push(index,index+1,index+2,index+1,index+3,index+2)
  }
  const geometry = new BufferGeometry()
  geometry.setAttribute('position',new Float32BufferAttribute(positions,3))
  geometry.setAttribute('uv',new Float32BufferAttribute(uvs,2))
  geometry.setIndex(indices)
  geometry.computeVertexNormals()
  return geometry
}

export function paintGeneratedTerrain(material:MeshStandardMaterial,part:GeneratedTerrain) {
  const earth = part.material==='earth'
  const trail = part.trail
  if (!earth && !trail) return
  const points = Array.from({ length:10 },(_,index)=>{
    const [x,z] = trail?.points[index]??[0,0]
    return new Vector2(x*part.size[0],z*part.size[2])
  })
  material.customProgramCacheKey=()=>`generated-terrain-${earth}-${!!trail}`
  material.onBeforeCompile=shader=>{
    shader.uniforms.terrainOrigin={value:new Vector2(part.at[0],part.at[2])}
    if (trail) {
      shader.uniforms.terrainTrailPoints={value:points}
      shader.uniforms.terrainTrailCount={value:trail.points.length}
      shader.uniforms.terrainTrailWidth={value:trail.width}
      shader.uniforms.terrainTrailTint={value:new Color(trail.tint??'#d5bd96')}
    }
    shader.vertexShader=shader.vertexShader.replace('#include <common>',`
      #include <common>
      uniform vec2 terrainOrigin;
      varying vec2 terrainLocal;
      varying vec2 terrainWorld;
      varying float terrainFacing;
    `).replace('#include <begin_vertex>',`
      #include <begin_vertex>
      vec4 terrainPoint = vec4(position, 1.);
      #ifdef USE_INSTANCING
        terrainPoint = instanceMatrix * terrainPoint;
      #endif
      terrainWorld = (modelMatrix * terrainPoint).xz;
      terrainLocal = position.xz - terrainOrigin;
      terrainFacing = normal.y;
    `)
    shader.fragmentShader=shader.fragmentShader.replace('#include <common>',`
      #include <common>
      varying vec2 terrainLocal;
      varying vec2 terrainWorld;
      varying float terrainFacing;
      ${trail ? `
        uniform vec2 terrainTrailPoints[10];
        uniform int terrainTrailCount;
        uniform float terrainTrailWidth;
        uniform vec3 terrainTrailTint;
      ` : ''}
      float terrainSeed(vec2 p) {
        return fract(sin(dot(p, vec2(127.1, 326.7))) * 43758.5453);
      }
      float terrainNoise(vec2 point) {
        vec2 cell = floor(point), blend = smoothstep(0., 1., fract(point));
        return mix(mix(terrainSeed(cell), terrainSeed(cell + vec2(1., 0.)), blend.x),
                   mix(terrainSeed(cell + vec2(0., 1.)), terrainSeed(cell + vec2(1., 1.)), blend.x), blend.y);
      }
    `).replace('#include <color_fragment>',`
      #include <color_fragment>
      float mineral = terrainNoise(terrainWorld * 27.4);
      float clumps = terrainNoise(terrainWorld * 1.26);
      float green = smoothstep(.33, .84, terrainFacing);
      ${earth ? `
        float broad = terrainNoise(terrainWorld * .33);
        vec3 grass = diffuseColor.rgb * (.74 + broad * .27 + clumps * .23 + mineral * .11);
        vec3 exposed = vec3(.31, .215, .126) * (.68 + mineral * .38 + clumps * .36);
        diffuseColor.rgb = mix(exposed, grass, green);
      ` : ''}
      ${trail ? `
        float nearest = 1.e6;
        for (int i = 0; i < 9; i++) {
          if (i+1 >= terrainTrailCount) break;
          vec2 start = terrainTrailPoints[i];
          vec2 segment = terrainTrailPoints[i+1] - start;
          vec2 relative = terrainLocal - start;
          float along = clamp(dot(relative, segment) / max(dot(segment, segment), 1.e-7), 0., 1.);
          nearest = min(nearest, length(relative - along * segment));
        }
        float edge = nearest + (clumps - .5) * .15 + (mineral - .5) * .055;
        float cover = (1. - smoothstep(terrainTrailWidth * .44, terrainTrailWidth * .54, edge)) * smoothstep(.16, .54, terrainFacing);
        vec3 gravel = terrainTrailTint * (.72 + mineral * .27 + clumps * .14);
        diffuseColor.rgb = mix(diffuseColor.rgb, gravel, cover);
      ` : ''}
    `)
  }
}
