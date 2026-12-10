import { Shape, ShapeGeometry, Vector2 } from 'three'
import type { MeshStandardMaterial } from 'three'
import { defaultWaterFlow } from '../shared/generated-design.js'
import type { GeneratedWater } from '../shared/generated-design.js'

export function generatedWaterGeometry(part:GeneratedWater) {
  const [width,height,depth] = part.size
  const outline = new Shape(part.outline.map(([x,z])=>new Vector2(x*width,-z*depth)))
  return new ShapeGeometry(outline).rotateX(-Math.PI/2).translate(0,height/2,0)
}

export const makeWaterEnvironment = ()=>({
  time:{ value:0 },wind:{ value:.24 },rain:{ value:0 },dusk:{ value:0 },
})
type WaterEnvironment = ReturnType<typeof makeWaterEnvironment>

export function animateWaterMaterial(material:MeshStandardMaterial,flow:GeneratedWater['flow'],environment:WaterEnvironment) {
  const direction = (flow?.direction??defaultWaterFlow.direction)*Math.PI/180
  const axis = new Vector2(Math.cos(direction),Math.sin(direction))
  const speed = flow?.speed??defaultWaterFlow.speed
  const strength = flow?.ripple??defaultWaterFlow.ripple
  material.userData.generatedWater=true
  material.customProgramCacheKey=()=>'merocosm-generated-water'
  material.onBeforeCompile=shader=>{
    shader.uniforms.worldWaterTime=environment.time
    shader.uniforms.worldWaterWind=environment.wind
    shader.uniforms.worldWaterRain=environment.rain
    shader.uniforms.worldWaterDusk=environment.dusk
    shader.uniforms.worldWaterAxis={ value:axis }
    shader.uniforms.worldWaterSpeed={ value:speed }
    shader.uniforms.worldWaterStrength={ value:strength }
    shader.vertexShader=shader.vertexShader.replace('#include <common>',`
      #include <common>
      uniform vec2 worldWaterAxis;
      varying vec3 worldWaterPosition;
      varying vec2 worldWaterDirection;
    `).replace('#include <begin_vertex>',`
      #include <begin_vertex>
      mat4 worldWaterMatrix = modelMatrix;
      #ifdef USE_INSTANCING
        worldWaterMatrix *= instanceMatrix;
      #endif
      worldWaterPosition = (worldWaterMatrix * vec4(position, 1.)).xyz;
      worldWaterDirection = normalize((worldWaterMatrix * vec4(worldWaterAxis.x, 0., worldWaterAxis.y, 0.)).xz);
    `)
    shader.fragmentShader=shader.fragmentShader.replace('#include <common>',`
      #include <common>
      uniform float worldWaterTime;
      uniform float worldWaterWind;
      uniform float worldWaterRain;
      uniform float worldWaterDusk;
      uniform float worldWaterSpeed;
      uniform float worldWaterStrength;
      varying vec3 worldWaterPosition;
      varying vec2 worldWaterDirection;

      float waterDropRing(vec2 point, float offset) {
        vec2 cell = floor(point);
        float seed = fract(sin(dot(cell, vec2(12.9898, 78.233))) * 43758.5453);
        float age = fract(worldWaterTime * 1.45 + seed + offset);
        vec2 center = vec2(.29 + seed * .42, .27 + fract(seed * 3.79) * .46);
        float radius = length(fract(point) - center);
        float ring = 1. - smoothstep(.012, .044, abs(radius - age * .33));
        return ring * smoothstep(.0, .12, age) * (1. - age);
      }
    `).replace('#include <color_fragment>',`
      #include <color_fragment>
      vec2 waterPoint = worldWaterPosition.xz;
      vec2 crossFlow = vec2(-worldWaterDirection.y, worldWaterDirection.x);
      vec2 chordA = worldWaterDirection * 6.8 + crossFlow * 1.4;
      vec2 chordB = crossFlow * 9.2 - worldWaterDirection * 3.8;
      float phaseA = dot(waterPoint, chordA) - worldWaterTime * worldWaterSpeed * 6.8;
      float phaseB = dot(waterPoint, chordB) - worldWaterTime * (worldWaterSpeed * 2.7 + worldWaterWind * 1.1 * worldWaterStrength);
      float phaseC = dot(waterPoint, chordB * .63 + chordA) + worldWaterTime * worldWaterSpeed * 4.1;
      float rippleScale = worldWaterStrength * (.55 + worldWaterWind * .9);
      vec2 gradient = (chordA * cos(phaseA) * .014 + chordB * cos(phaseB) * .009
                      + (chordB * .63 + chordA) * cos(phaseC) * .004) * rippleScale;
      vec3 waterNormal = normalize(vec3(-gradient.x, 1., -gradient.y));
      vec3 waterView = normalize(cameraPosition - worldWaterPosition);
      float reflection = pow(1. - clamp(dot(waterNormal, waterView), 0., 1.), 3.);
      float ripples = (waterDropRing(waterPoint * 2.3, 0.) + waterDropRing(waterPoint.yx * 3.1 + vec2(.27,.68), .41) * .75) * worldWaterRain;
      float crests = pow(max(0., sin(phaseA) * .48 + sin(phaseB) * .33 + sin(phaseC) * .19), 3.) * rippleScale;
      diffuseColor.rgb *= .90 + sin(phaseA) * rippleScale * .11 + sin(phaseB) * rippleScale * .06;
      diffuseColor.a = clamp(.63 + reflection * .31 + ripples * .11, 0., .98);
    `).replace('#include <normal_fragment_maps>',`
      #include <normal_fragment_maps>
      normal = normalize(mat3(viewMatrix) * waterNormal);
    `).replace('#include <emissivemap_fragment>',`
      #include <emissivemap_fragment>
      vec3 waterSky = mix(vec3(.24,.42,.53), vec3(.065,.107,.25), worldWaterDusk);
      totalEmissiveRadiance += waterSky * (.10 + reflection * .82)
        + vec3(.12,.26,.27) * crests + vec3(.25,.42,.47) * ripples * .81;
    `)
  }
}
