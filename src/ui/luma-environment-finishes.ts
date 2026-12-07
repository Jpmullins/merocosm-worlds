import { MeshStandardMaterial } from 'three'
import type { Material } from 'three'

// These names are authored on glTF primitives in the Blender sources.
const plants = /^(Serviceberry foliage|Apricot foliage|Orchard blossom|Rain garden reed|Meadow stem|Meadow petal)/
const orchard = /^LUMA orchard (foliage|blossom|fruit)/
const meadow = /^LUMA (meadow grass|fern pinnate|birch leaflet|greenbelt crown|woodland leaf|woodland needle)/
const shore = /^LUMA shore grass blade/
const water = /^LUMA flowing water(?:\.\d+)?$/
export const isNurseryWater = (name: string) => /^LUMA nursery rill water(?:\.\d+)?$/.test(name)
const catchBasin = /^LUMA rain basin water(?:\.\d+)?$/
const creek = /^LUMA alder (stream|cascade|shoal)(?:\.\d+)?$/
export const isShoalWater = (name: string) => creek.exec(name)?.[1] === 'shoal'
const shoalBed = /^Scalloped sand in the alder shallows(?:\.\d+)?$/
const pondweed = /^LUMA alder pondweed/
const coast = /^LUMA tidal water(?:\.\d+)?$/
const isCanalWater = (name: string) => /^LUMA canal water(?:\.\d+)?$/.test(name)
export const isChannelWater = (name: string) => isCanalWater(name) || creek.test(name) || coast.test(name)
type MotionClock = { value: number }

export function makeEnvironmentFinishes(clock: MotionClock, wetness?: MotionClock) {
  const materials = new Map<Material, Material>()
  const rain = wetness ?? { value: 0 }
  let windFinishes = 0, waterFinishes = 0, basinFinishes = 0, wetFinishes = 0
  function replace(source: Material) {
    const previous = materials.get(source)
    if (previous) return previous
    const canal = isCanalWater(source.name)
    const alder = creek.exec(source.name)?.[1]
    const tidal = coast.test(source.name)
    const nursery = isNurseryWater(source.name)
    const isWater = nursery || canal || alder || tidal || water.test(source.name)
    const isMeadow = meadow.test(source.name)
    const isShoreGrass = shore.test(source.name)
    const isPondweed = pondweed.test(source.name)
    const sand = shoalBed.test(source.name)
    const isOrchard = orchard.test(source.name)
    const movingPlant = isShoreGrass || isMeadow || isOrchard || plants.test(source.name)
    const basin = catchBasin.test(source.name)
    const canWet = !!wetness && source instanceof MeshStandardMaterial && typeof source.userData.lumaSurface === 'string' && !source.transparent
    if (!isWater && !movingPlant && !basin && !canWet && !sand && !isPondweed) return source
    const animated = source.clone()
    if (nursery) {
      waterFinishes++
      animated.onBeforeCompile = shader => {
        shader.uniforms.lumaFlow = clock
        shader.vertexShader = 'varying vec2 nurseryFlow;\n' + shader.vertexShader.replace('#include <begin_vertex>', `
          #include <begin_vertex>
          nurseryFlow = uv;
        `)
        shader.fragmentShader = 'uniform float lumaFlow; varying vec2 nurseryFlow;\n' + shader.fragmentShader.replace('#include <color_fragment>', `
          #include <color_fragment>
          float across = nurseryFlow.x;
          float drift = nurseryFlow.y - lumaFlow * .38;
          float eddy = sin(drift * 14. + sin(across * 12. - drift * 3.) * .94);
          float gleam = sin(drift * 46. + across * 7.4 + eddy * 1.33);
          float patch = smoothstep(-.1, .93, sin(across * 26. + drift * 21.));
          float glint = smoothstep(.68, 1., gleam) * mix(.26, .80, patch);
          float shallows = pow(abs(across * 2. - 1.), 2.);
          vec3 color = mix(vec3(.027,.242,.250), vec3(.141,.456,.365), shallows * .74 + eddy * .085);
          diffuseColor.rgb = mix(diffuseColor.rgb, color, .81) + glint * vec3(.135,.257,.231);
        `)
      }
      animated.customProgramCacheKey = () => 'luma-nursery-rill-flow'
    } else if (basin) {
      basinFinishes++
      animated.onBeforeCompile = shader => {
        shader.uniforms.lumaFlow = clock
        shader.uniforms.lumaRain = rain
        shader.vertexShader = 'varying vec2 lumaBasin;\n' + shader.vertexShader.replace('#include <begin_vertex>', `
          #include <begin_vertex>
          lumaBasin = position.xz * 4.0;
        `)
        shader.fragmentShader = `
          uniform float lumaFlow;
          uniform float lumaRain;
          varying vec2 lumaBasin;
          float lumaDropRipple(vec2 grid, float offset) {
            vec2 tile = floor(grid);
            float seed = fract(sin(dot(tile, vec2(12.9898, 78.233))) * 43758.5453);
            float phase = fract(lumaFlow * .92 + seed + offset);
            vec2 center = vec2(.28 + seed * .38, .32 + fract(seed * 3.4) * .36);
            float radial = length(fract(grid) - center);
            return (1. - smoothstep(.018, .055, abs(radial - phase * .43))) * (1. - phase);
          }
        ` + shader.fragmentShader.replace('#include <color_fragment>', `
          #include <color_fragment>
          float ripples = lumaDropRipple(lumaBasin * 3.5, .0)
                        + lumaDropRipple(lumaBasin.yx * 4.2 + vec2(.34,.71), .43) * .58;
          diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.049,.22,.23), .38);
          diffuseColor.rgb += vec3(.23,.36,.35) * ripples * lumaRain;
        `)
      }
      animated.customProgramCacheKey = () => 'luma-rain-basin'
    } else if (canal) {
      waterFinishes++
      animated.onBeforeCompile = shader => {
        shader.uniforms.lumaFlow = clock
        shader.vertexShader = 'uniform float lumaFlow; varying vec2 canalXZ; varying float canalBank;\n' + shader.vertexShader.replace('#include <begin_vertex>', `
          #include <begin_vertex>
          vec4 canalPoint = vec4(position, 1.);
          float canalScale = 1.;
          #ifdef USE_INSTANCING
            canalPoint = instanceMatrix * canalPoint;
            canalScale = length(instanceMatrix[1].xyz);
          #endif
          canalXZ = (modelMatrix * canalPoint).xz;
          canalBank = abs(position.x);
          transformed.y += (sin(dot(canalXZ, vec2(1.7, 2.95)) - lumaFlow * 2.1) * 0.009
                          + sin(dot(canalXZ, vec2(-2.1, 1.6)) - lumaFlow * 1.4) * 0.005) / max(canalScale, 0.01);
        `)
        shader.fragmentShader = 'uniform float lumaFlow; varying vec2 canalXZ; varying float canalBank;\n' + shader.fragmentShader.replace('#include <color_fragment>', `
          #include <color_fragment>
          vec2 drift = canalXZ + vec2(0.08, -0.27) * lumaFlow;
          float bend = sin(dot(drift, vec2(0.86, 0.51))) * 1.4 + sin(dot(drift, vec2(-1.66, 0.27))) * 0.38;
          float stream = sin(dot(canalXZ, vec2(1.15, 6.1)) - lumaFlow * 2.1 + bend);
          float crossRipple = sin(dot(drift, vec2(-2.9, 1.8)) + cos(dot(drift, vec2(0.69, 1.43))));
          float swell = sin(dot(drift, vec2(0.38, 1.19))) * 0.59 + cos(dot(drift, vec2(-0.72, 0.53))) * 0.41;
          float glint = smoothstep(0.67, 1., stream) * (0.30 + 0.70 * smoothstep(-0.6, 0.8, crossRipple));
          float shallow = smoothstep(0.24, 0.413, canalBank);
          vec3 color = mix(vec3(0.026, 0.16, 0.185), vec3(0.097, 0.33, 0.32), 0.35 + swell * 0.19 + shallow * 0.45);
          color += vec3(0.053, 0.091, 0.084) * glint;
          diffuseColor.rgb = mix(diffuseColor.rgb, color, 0.82);
        `)
      }
      animated.customProgramCacheKey = () => 'luma-canal-flow'
    } else if (tidal) {
      waterFinishes++
      animated.onBeforeCompile = shader => {
        shader.uniforms.lumaFlow = clock
        shader.vertexShader = 'uniform float lumaFlow; varying vec2 seaXZ;\n' + shader.vertexShader.replace('#include <begin_vertex>', `
          #include <begin_vertex>
          mat4 tidalPlacement = modelMatrix;
          #ifdef USE_INSTANCING
            tidalPlacement = modelMatrix * instanceMatrix;
          #endif
          seaXZ = (tidalPlacement * vec4(position, 1.)).xz;
          float wave = sin(dot(seaXZ, vec2(.74,1.34)) - lumaFlow*1.72) * .025
                     + sin(dot(seaXZ, vec2(-1.68,.37)) - lumaFlow*2.25) * .016;
          transformed.y += wave / length(tidalPlacement[1].xyz);
        `)
        shader.fragmentShader = 'uniform float lumaFlow; varying vec2 seaXZ;\n' + shader.fragmentShader.replace('#include <color_fragment>', `
          #include <color_fragment>
          vec2 waveField = seaXZ + vec2(.11,-.19)*lumaFlow;
          float broad = sin(dot(waveField, vec2(.64,1.21)) + .55*sin(waveField.x*1.33));
          float crest = sin(dot(waveField, vec2(1.62,4.16)) + broad*1.54 - lumaFlow*.91);
          float glint = smoothstep(.64,1.26,crest*.66 + broad*.63);
          vec3 tide = mix(vec3(.019,.12,.17),vec3(.10,.32,.35),.51 + broad*.16);
          diffuseColor.rgb = mix(diffuseColor.rgb,tide,.78) + glint*vec3(.070,.104,.112);
        `)
      }
      animated.customProgramCacheKey = () => 'luma-tidal-water'
    } else if (alder) {
      waterFinishes++
      const cascade = alder === 'cascade'
      const shoal = alder === 'shoal'
      if (shoal) {
        animated.transparent = true
        animated.depthWrite = false
        animated.opacity = 1
      }
      animated.onBeforeCompile = shader => {
        shader.uniforms.lumaFlow = clock
        shader.vertexShader = 'uniform float lumaFlow; varying vec2 alderSurface; varying vec3 alderPosition;\n' + shader.vertexShader.replace('#include <begin_vertex>', `
          #include <begin_vertex>
          vec4 point = vec4(position, 1.);
          mat4 placement = modelMatrix;
          #ifdef USE_INSTANCING
            placement = modelMatrix * instanceMatrix;
          #endif
          vec3 alderWorld = (placement * point).xyz;
          alderPosition = alderWorld;
          vec2 downstream = normalize(placement[2].xz);
          alderSurface = vec2(dot(alderWorld.xz, vec2(downstream.y, -downstream.x)), dot(alderWorld.xz, downstream));
          transformed.y += sin(alderSurface.y * 9.1 + alderSurface.x * 13.2 - lumaFlow * 4.4) * .004 / length(placement[1].xyz);
        `)
        shader.fragmentShader = 'uniform float lumaFlow; varying vec2 alderSurface; varying vec3 alderPosition;\n' + shader.fragmentShader.replace('#include <color_fragment>', `
          #include <color_fragment>
          vec2 flow = alderSurface - vec2(0., lumaFlow * ${cascade ? '1.73' : '.51'});
          float eddies = sin(flow.y * 8.9 + sin(flow.x * 12.2 + flow.y * 2.8) * 1.53);
          float ripple = sin(flow.y * 22.4 + flow.x * 3.6 + sin(flow.x * 17.1) * .61);
          float glint = smoothstep(.91, 1.39, ripple * .66 + eddies * .76);
          vec3 alderColor = mix(vec3(.035,.17,.17), vec3(.157,.44,.40), .39 + eddies * .12);
          alderColor += vec3(.33,.44,.37) * glint * ${cascade ? '.64' : '.23'};
          diffuseColor.rgb = mix(diffuseColor.rgb, alderColor, ${cascade ? '.65' : '.78'});
          ${shoal ? `
            vec3 viewRay = normalize(cameraPosition - alderPosition);
            float angle = smoothstep(.03, .90, abs(viewRay.y));
            diffuseColor.a = mix(.74, .30, angle) + glint * .17;
            diffuseColor.rgb += vec3(.055,.076,.063) * glint;
          ` : ''}
        `)
      }
      animated.customProgramCacheKey = () => 'luma-alder-' + alder
    } else if (sand || isPondweed) {
      if (isPondweed) windFinishes++
      animated.onBeforeCompile = shader => {
        shader.uniforms.lumaFlow = clock
        shader.vertexShader = 'uniform float lumaFlow; varying vec2 shoalGround;\n' + shader.vertexShader.replace('#include <begin_vertex>', `
          #include <begin_vertex>
          vec4 root = vec4(position, 1.);
          #ifdef USE_INSTANCING
            root = instanceMatrix * root;
          #endif
          shoalGround = (modelMatrix * root).xz;
          ${isPondweed ? `
            float exposed = max(0., position.y - .045);
            float flow = sin(lumaFlow * 1.9 + dot(shoalGround, vec2(1.21, 2.03)));
            transformed.xz += vec2(.18, .24) * exposed * flow;
          ` : ''}
        `)
        shader.fragmentShader = 'uniform float lumaFlow; varying vec2 shoalGround;\n' + shader.fragmentShader.replace('#include <color_fragment>', `
          #include <color_fragment>
          vec2 waves = shoalGround * 11.8;
          float a = sin(waves.x + sin(waves.y * .48 + lumaFlow * .79) * 1.69 - lumaFlow * .71);
          float b = cos(waves.y - sin(waves.x * .61 - lumaFlow * .72) * 1.38 + lumaFlow * .49);
          float caustic = smoothstep(.47, .78, abs(a * .53 + b * .47));
          diffuseColor.rgb *= .90 + caustic * .39;
        `)
      }
      animated.customProgramCacheKey = () => isPondweed ? 'luma-alder-pondweed' : 'luma-alder-caustics'
    } else if (isWater) {
      waterFinishes++
      animated.onBeforeCompile = shader => {
        shader.uniforms.lumaFlow = clock
        shader.vertexShader = 'uniform float lumaFlow; varying vec2 lumaSurface;\n' + shader.vertexShader.replace('#include <begin_vertex>', `
          #include <begin_vertex>
          lumaSurface = position.xz * 8.6;
          transformed.y += sin(lumaSurface.y * 6.4 + lumaSurface.x * 4.2 - lumaFlow * 2.1) * .00078;
        `)
        shader.fragmentShader = 'uniform float lumaFlow; varying vec2 lumaSurface;\n' + shader.fragmentShader.replace('#include <color_fragment>', `
          #include <color_fragment>
          float lumaChop = sin(lumaSurface.y * 4.5 + lumaSurface.x * 8.8 - lumaFlow * 1.8);
          float lumaBend = sin(lumaSurface.x * 3.4 + lumaSurface.y * 0.83) * 0.92;
          float lumaWave = sin(lumaSurface.y * 7.8 - lumaFlow * 2.2 + lumaBend);
          float lumaGlint = smoothstep(0.35, 1.25, lumaWave * 0.71 + lumaChop * 0.62);
          float lumaEdge = smoothstep(0.85, 1.05, abs(lumaSurface.x)) * lumaGlint;
          vec3 lumaShade = mix(vec3(0.021, 0.115, 0.149), vec3(0.12, 0.48, 0.49), 0.33 + lumaGlint * 0.56);
          lumaShade += vec3(0.056, 0.11, 0.092) * lumaEdge;
          diffuseColor.rgb = mix(diffuseColor.rgb, lumaShade, 0.71);
        `)
      }
      animated.customProgramCacheKey = () => 'luma-rill-flow'
    } else if (isShoreGrass) {
      windFinishes++
      animated.onBeforeCompile = shader => {
        shader.uniforms.lumaWind = clock
        shader.vertexShader = 'uniform float lumaWind; attribute float _luma_wind;\n' +
          shader.vertexShader.replace('#include <begin_vertex>', `
            #include <begin_vertex>
            #ifdef USE_INSTANCING
              mat4 planted = modelMatrix * instanceMatrix;
              vec2 site = (planted * vec4(position, 1.)).xz;
              float pulse = sin(lumaWind * 1.82 + dot(site, vec2(.46, .24))) * .65
                          + sin(lumaWind * .71 + dot(site, vec2(.21, -.28))) * .35;
              float bend = _luma_wind * _luma_wind * pulse * .19;
              transformed.x += bend / length(planted[0].xyz);
              transformed.z += bend * .42 / length(planted[2].xyz);
            #endif
          `)
      }
      animated.customProgramCacheKey = () => 'luma-rooted-shore-breeze'
    } else if (movingPlant) {
      windFinishes++
      const flex = /^LUMA (birch|greenbelt crown|woodland leaf|woodland needle)/.test(source.name) ? '.016' : isMeadow ? '.152' : isOrchard ? '.023' : '.054'
      animated.onBeforeCompile = shader => {
        shader.uniforms.lumaWind = clock
        shader.vertexShader = 'uniform float lumaWind;\n' + shader.vertexShader.replace('#include <begin_vertex>', `
          #include <begin_vertex>
          #ifdef USE_INSTANCING
            float phase = dot(instanceMatrix[3].xz + position.xz, vec2(0.37, 0.23));
            float gust = sin(lumaWind * 1.4 + phase + position.y * 3.5) * 0.65
                       + sin(lumaWind * 0.64 + phase) * 0.35;
            float flex = position.y * position.y * gust * ${flex};
            transformed.xz += vec2(flex, flex * 0.39);
          #endif
        `)
      }
      animated.customProgramCacheKey = () => 'luma-garden-breeze-' + flex
    } else {
      wetFinishes++
      animated.onBeforeCompile = shader => {
        shader.uniforms.lumaRain = rain
        shader.fragmentShader = 'uniform float lumaRain;\n' + shader.fragmentShader.replace('#include <color_fragment>', `
          #include <color_fragment>
          diffuseColor.rgb *= 1. - lumaRain * .13;
        `).replace('#include <roughnessmap_fragment>', `
          #include <roughnessmap_fragment>
          roughnessFactor *= 1. - lumaRain * .31;
        `)
      }
      animated.customProgramCacheKey = () => 'luma-wet-surface'
    }
    materials.set(source, animated)
    return animated
  }
  return {
    map: (material: Material | Material[]) => Array.isArray(material) ? material.map(replace) : replace(material),
    get windFinishes() { return windFinishes },
    get waterFinishes() { return waterFinishes },
    get basinFinishes() { return basinFinishes },
    get wetFinishes() { return wetFinishes },
    dispose() { for (const material of materials.values()) material.dispose() },
  }
}
