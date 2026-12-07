import { execFileSync } from 'node:child_process'
import { createHash } from 'node:crypto'
import { existsSync } from 'node:fs'
import { mkdtemp, open, readFile, realpath, rename, rm, writeFile } from 'node:fs/promises'
import { dirname, isAbsolute, join, relative, resolve, sep } from 'node:path'
import { fileURLToPath } from 'node:url'
import { parseArgs } from 'node:util'
import { z } from 'zod'

const root = fileURLToPath(new URL('..', import.meta.url))
const art = join(root, 'art/luma')
const shared = join(root, 'src/shared')
const registry = join(shared, 'luma-published-assets.json')
const modelDir = join(root, 'public/luma-assets')
const thumbnailDir = join(root, 'public/luma-thumbnails')
const exporter = join(art, 'publish-collections.py')
const macBlender = '/Applications/Blender.app/Contents/MacOS/Blender'
const label = z.string().trim().min(1)
const timeline = z.strictObject({
  name: label, first: z.int().min(0).default(1), last: z.int().positive(), fps: z.int().min(1).max(120).default(24),
}).refine(({ first, last }) => first < last, 'Timeline end must be after its start')
const finish = z.strictObject({
  material: label,
  options: z.array(z.strictObject({ id: z.string().regex(/^[a-z][a-z0-9-]{0,39}$/), name: label,
    color: z.string().regex(/^#[\da-f]{6}$/i) })).min(2).max(24),
}).refine(({ options }) => new Set(options.map(option => option.id)).size === options.length, 'Finish IDs must be unique')
const asset = z.strictObject({
  id: z.string().regex(/^luma\/[a-z][a-z0-9]*(?:-[a-z0-9]+)*$/),
  target: z.enum(['furnishing', 'outdoor', 'wildlife', 'vehicle']), name: label, category: label, collection: label,
  ambientClip: label.optional(), timeline: timeline.optional(), batchStatic: z.boolean().optional(),
  ambientWeather: z.enum(['rain', 'dry']).optional(), ambientLighting: z.literal('dusk').optional(), palette: label.optional(), lightSources: z.boolean().optional(),
  overviewCollection: label.optional(),
  rigidParts: z.array(label).min(1).refine(names => new Set(names).size === names.length, 'Rigid part names must be unique').optional(),
}).refine(entry => !entry.batchStatic || !entry.timeline && !entry.ambientClip, 'Static batching is available for motionless assets')
  .refine(entry => !entry.batchStatic || !entry.rigidParts, 'Choose static batching or separate rigid parts')
  .refine(entry => !entry.ambientWeather || entry.target === 'outdoor' && !!entry.ambientClip, 'Weather requires an outdoor ambient motion')
  .refine(entry => !entry.ambientLighting || entry.target === 'outdoor' && !!entry.ambientClip && !entry.ambientWeather,
    'Dusk lighting requires a separate outdoor ambient motion')
  .refine(entry => !entry.palette || entry.target === 'outdoor', 'Finish palettes require an outdoor prop')
  .refine(entry => !entry.lightSources || entry.target === 'outdoor', 'Practical lights require an outdoor prop')
  .refine(entry => !entry.overviewCollection || entry.target === 'outdoor' && entry.collection !== entry.overviewCollection &&
    !entry.timeline && !entry.ambientClip && !entry.lightSources && !entry.palette, 'An overview needs a separate collection and static, unlit outdoor detail')
const pack = z.strictObject({ version: z.literal(1), blend: label, palettes: z.record(label, finish).default({}), entries: z.array(asset).min(1) })
const groups = { outdoor: 'outdoor', furnishing: 'furnishings', overview: 'overviews', wildlife: 'wildlife', vehicle: 'vehicles' }
const groupOf = (entry) => groups[entry.target]
const stemOf = (entry) => entry.id.slice('luma/'.length)
const relativeArt = (path) => {
  const name = relative(art, path)
  if (!name || isAbsolute(name) || name === '..' || name.startsWith('..' + sep)) {
    throw new Error('The manifest and Blender file must live within art/luma')
  }
  return name.split(sep).join('/')
}
const json = async (path) => JSON.parse(await readFile(path, 'utf8'))
const hash = (...parts) => {
  const digest = createHash('sha256')
  for (const part of parts) digest.update(part)
  return digest.digest('hex')
}

function checkClaims(catalog, entries, owner, architecture) {
  for (const entry of entries) {
    const group = groupOf(entry)
    const record = catalog[group]?.[entry.id]
    const opposite = Object.entries(catalog).some(([key, records]) => key !== group && Object.hasOwn(records, entry.id))
    if (opposite || record && record.source.pack !== owner || entry.id in architecture.buildings
        || entry.id in architecture.modules || existsSync(join(modelDir, stemOf(entry) + '.glb'))) {
      throw new Error('Asset ID already belongs to another catalog entry: ' + entry.id)
    }
  }
}

function finalizeModel(blob, entry, offset, framing) {
  const jsonLength = blob.readUInt32LE(12)
  if (blob.toString('ascii', 0, 4) !== 'glTF' || blob.readUInt32LE(4) !== 2 ||
      blob.readUInt32LE(8) !== blob.length || blob.toString('ascii', 16, 20) !== 'JSON') {
    throw new Error('Blender did not produce a valid binary glTF for ' + entry.id)
  }
  const model = JSON.parse(blob.toString('utf8', 20, 20 + jsonLength))
  if (!model.meshes?.length || [...model.buffers ?? [], ...model.images ?? []].some(resource => 'uri' in resource)) {
    throw new Error('Expected a model with embedded assets for ' + entry.id)
  }
  if (entry.finish && !model.meshes.some(mesh => mesh.primitives.some(primitive =>
    model.materials?.[primitive.material]?.name?.replace(/\.\d{3}$/, '') === entry.finish.material))) {
    throw new Error('Finish palette material is missing from ' + entry.id + ': ' + entry.finish.material)
  }
  if (entry.lightSources) {
    const lights = model.extensions?.KHR_lights_punctual?.lights
    if (!lights?.length || lights.some(({ type, intensity, range }) =>
      type !== 'point' || !Number.isFinite(intensity) || intensity <= 0 || !Number.isFinite(range) || range <= 0)) {
      throw new Error('Expected point lights with positive intensity and range in ' + entry.id)
    }
  }
  const clips = (model.animations ?? []).map(clip => ({
    name: clip.name,
    seconds: Math.max(...clip.samplers.map(sampler => model.accessors[sampler.input].max[0])),
  }))
  if (entry.timeline && !clips.some(clip => clip.name === entry.timeline.name && clip.seconds > 0)) {
    throw new Error('Missing exported timeline: ' + entry.timeline.name)
  }
  const ambient = model.animations?.find(clip => clip.name === entry.ambientClip)
  if (entry.ambientClip && (model.skins?.length || ambient?.channels.some(channel => channel.target.path === 'weights') ||
      !clips.some(clip => clip.name === entry.ambientClip && clip.seconds > 0))) {
    throw new Error('Ambient motions require an exported clip and rigid animated parts: ' + entry.ambientClip)
  }
  // Put normalization above the original nodes so animated local transforms and pivots stay intact.
  const scene = model.scenes[model.scene ?? 0]
  scene.nodes = [model.nodes.push({ name: 'World placement origin', children: scene.nodes, translation: offset }) - 1]
  if (framing) scene.extras = { ...scene.extras, lumaPlacementSize: framing }
  const payload = Buffer.from(JSON.stringify(model))
  const aligned = (payload.length + 3) & ~3
  const header = Buffer.from(blob.subarray(0, 20))
  const bin = blob.subarray(20 + jsonLength)
  header.writeUInt32LE(header.length + aligned + bin.length, 8)
  header.writeUInt32LE(aligned, 12)
  return { model: Buffer.concat([header, payload, Buffer.alloc(aligned - payload.length, 32), bin]), clips }
}

async function publish() {
  const { values } = parseArgs({ options: { manifest: { type: 'string' }, blender: { type: 'string' } } })
  if (!values.manifest) throw new Error('Usage: npm run assets:publish -- --manifest art/luma/<file>.pack.json')
  const manifest = await realpath(resolve(values.manifest))
  const owner = relativeArt(manifest)
  const { blend, palettes, entries: specifications } = pack.parse(await json(manifest))
  const entries = specifications.flatMap(({ palette, overviewCollection, ...entry }) => {
    if (palette && !Object.hasOwn(palettes, palette)) throw new Error('Unknown finish palette: ' + palette)
    if (!overviewCollection) return [{ ...entry, ...(palette ? { finish: palettes[palette] } : {}) }]
    const overview = entry.id + '-overview'
    return [{ ...entry, overview }, { id: overview, target: 'overview', name: entry.name + ' overview', category: entry.category,
      collection: overviewCollection, batchStatic: true, detail: entry.id }]
  })
  const source = await realpath(resolve(dirname(manifest), blend))
  const sourceName = relativeArt(source)
  if (!source.endsWith('.blend')) throw new Error('Expected a .blend source file')
  if (new Set(entries.map(entry => entry.id)).size !== entries.length) throw new Error('Pack repeats an asset ID')
  const [catalog, arcade, forum, sourceBytes, ...recipe] = await Promise.all([
    json(registry), json(join(shared, 'luma-architecture-kit.json')), json(join(shared, 'luma-forum-kit.json')), readFile(source), readFile(exporter),
    readFile(join(art, 'render-furnishing-thumbnails.py')), readFile(join(art, 'surface_materials.py')),
    readFile(fileURLToPath(import.meta.url)),
  ])
  const architecture = { buildings: { ...arcade.buildings, ...forum.buildings }, modules: { ...arcade.modules, ...forum.modules } }
  checkClaims(catalog, entries, owner, architecture)
  const sourceHash = hash(sourceBytes, ...recipe)
  const digest = (entry) => hash(sourceHash, JSON.stringify(entry), sourceName)
  const dirty = new Set(entries.filter(entry => {
    const old = catalog[groupOf(entry)]?.[entry.id]
    return old?.digest !== digest(entry) || !existsSync(join(modelDir, old.file))
      || !existsSync(join(thumbnailDir, old.file.replace(/\.glb$/, '.webp')))
  }).map(entry => entry.id))
  const pending = entries.filter(({ id, overview, detail }) => dirty.has(id) || dirty.has(overview) || dirty.has(detail))
  if (!pending.length) {
    console.log('All assets in this pack are up to date.')
    return
  }

  const stage = await mkdtemp(join(root, 'node_modules/.luma-stage-'))
  const lockPath = join(root, 'node_modules/.luma-publish.lock')
  try {
    // Blender reads a snapshot so changes to the source during publishing cannot affect the result.
    const snapshot = join(stage, 'source.blend')
    const request = join(stage, 'request.json')
    await writeFile(snapshot, sourceBytes)
    await writeFile(request, JSON.stringify({ blend: snapshot, entries: pending }))
    const blender = values.blender ?? (existsSync(macBlender) ? macBlender : 'blender')
    execFileSync(blender, ['--background', '--disable-autoexec', '--python-exit-code', '1', '--python', exporter, '--', request],
      { cwd: root, stdio: 'inherit' })
    const measured = await json(join(stage, 'geometry.json'))
    const measurements = new Map(pending.map(({ id }, index) => [id, measured[index]]))
    const records = []
    for (const [index, entry] of pending.entries()) {
      const stem = stemOf(entry)
      const path = join(stage, stem + '.glb')
      const preview = join(stage, stem + '.webp')
      const { width, depth, height, triangles, offset } = measured[index]
      if (![width, depth, height, triangles].every(dimension => Number.isFinite(dimension) && dimension > 0)) {
        throw new Error('Expected measurable 3D geometry for ' + entry.id)
      }
      const detail = entry.detail && measurements.get(entry.detail)
      const dimensions = detail && [detail.width, detail.height, detail.depth]
      if (detail && (triangles >= detail.triangles * .5 || [width, height, depth].some((size, axis) =>
        Math.abs(size / dimensions[axis] - 1) > .23))) {
        throw new Error('The overview must preserve dimensions and use fewer than half the detail triangles: ' + entry.id)
      }
      const { model, clips } = finalizeModel(await readFile(path), entry, detail?.offset ?? offset, dimensions)
      const thumbnail = await readFile(preview)
      if (thumbnail.toString('ascii', 8, 12) !== 'WEBP') throw new Error('Missing WebP thumbnail for ' + entry.id)
      const filename = stem + '-' + hash(model, thumbnail).slice(0, 16)
      await writeFile(path, model)
      records.push({ entry, path, preview, filename, value: {
        name: entry.name, category: entry.category, file: filename + '.glb', width, depth, height, triangles, clips,
        ...(entry.ambientClip ? { ambientClip: entry.ambientClip } : {}),
        ...(entry.ambientWeather ? { ambientWeather: entry.ambientWeather } : {}),
        ...(entry.ambientLighting ? { ambientLighting: entry.ambientLighting } : {}),
        ...(entry.finish ? { finish: entry.finish } : {}),
        ...(entry.overview ? { overview: entry.overview } : {}),
        source: { pack: owner, blend: sourceName, collection: entry.collection }, digest: digest(entry),
      } })
    }

    const lock = await open(lockPath, 'wx')
    try {
      const current = await json(registry)
      checkClaims(current, entries, owner, architecture)
      if (entries.some(entry => catalog[groupOf(entry)]?.[entry.id]?.digest !== current[groupOf(entry)]?.[entry.id]?.digest)) {
        throw new Error('This pack changed while Blender was exporting. Retry with the latest source.')
      }
      for (const { entry, path, preview, filename, value } of records) {
        // Versioned files keep the existing catalog fully usable until the new registry is in place.
        const modelPath = join(modelDir, filename + '.glb')
        const previewPath = join(thumbnailDir, filename + '.webp')
        await rename(path, modelPath)
        await rename(preview, previewPath)
        const group = current[groupOf(entry)] ??= {}
        group[entry.id] = value
      }
      for (const group of Object.keys(current)) current[group] = Object.fromEntries(Object.keys(current[group]).sort().map(id => [id, current[group][id]]))
      const next = join(stage, 'registry.json')
      await writeFile(next, JSON.stringify(current, null, 2) + '\n')
      await rename(next, registry)
    } finally {
      await lock.close()
      await rm(lockPath)
    }
    for (const { entry, value } of records) console.log(`${entry.name} · ${value.triangles.toLocaleString()} triangles · ${value.file}`)
  } finally {
    await rm(stage, { recursive: true, force: true })
  }
}

await publish()
