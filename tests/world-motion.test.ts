import assert from 'node:assert/strict'
import { test } from 'node:test'
import { Matrix4 } from 'three'
import { generatedDistrictObjects } from '../src/shared/generated-design.js'
import { realizeGeneratedScene } from '../src/shared/generated-scene.js'
import type { SiteLayout } from '../src/shared/society.js'
import { societyNode } from '../src/shared/society.js'
import { applyArtifactInputs } from '../src/shared/world-artifact.js'
import { linkedWorldMotion, motionLinkIssues } from '../src/shared/world-motion.js'
import type { WorldMotionLink } from '../src/shared/world-motion.js'
import { instantiateWorldScene, readWorldScene, writeWorldScene } from '../src/shared/world-scene-file.js'
import { generatedSiteGeometryKey, makeGeneratedWorldModels } from '../src/ui/generated-world-models.js'

const [paving, station, mechanism] = generatedDistrictObjects('Garden promenade')
const receiver = { ...mechanism, id: 'receiver' }
const lower: SiteLayout = { floor: 0, items: [], generated: [station, receiver] }
const upper: SiteLayout = { floor: 2, items: [], generated: [receiver] }
const source = { floor: 0, objectId: station.id }
const links: WorldMotionLink[] = [
  { source, inputId: 'drive', target: { floor: 0, objectId: receiver.id, channel: 'enabled' } },
  { source, inputId: 'drive', target: { floor: 2, objectId: receiver.id, channel: 'enabled' } },
  { source, inputId: 'rate', target: { floor: 2, objectId: receiver.id, channel: 'rate' } },
]

test('a saved station drives meshes on two floors and preserves animation phase on an input edit', () => {
  const sites = [lower, upper]
  const meshes = makeGeneratedWorldModels([upper], undefined, linkedWorldMotion(sites, links))!
  try {
    meshes.update(.1, true)
    const before = meshes.status.controlled[0].elapsed
    const pose = meshes.objects.map(mesh => mesh.getMatrixAt(0, new Matrix4()).toArray())
    const artifact = applyArtifactInputs(station.artifact!, [{ id: 'drive', value: false }, { id: 'rate', value: 1.75 }])
    const saved = [{ ...lower, generated: [{ ...station, artifact }, receiver] }, upper]
    const values = linkedWorldMotion(saved, links)
    assert.deepEqual(values.get('0/receiver'), { enabled: false })
    assert.deepEqual(values.get('2/receiver'), { enabled: false, rate: 1.75 })
    assert.equal(generatedSiteGeometryKey(sites), generatedSiteGeometryKey(saved))
    meshes.updateArtifacts([upper], values)
    meshes.update(.1, true)
    assert.equal(meshes.status.controlled[0].elapsed, before)
    assert.deepEqual(meshes.objects.map(mesh => mesh.getMatrixAt(0, new Matrix4()).toArray()), pose)
    const resumed = applyArtifactInputs(artifact, [{ id: 'drive', value: true }])
    meshes.updateArtifacts([upper], linkedWorldMotion([{ ...lower, generated: [{ ...station, artifact: resumed }, receiver] }, upper], links))
    meshes.update(.1, true)
    assert.ok(Math.abs(meshes.status.controlled[0].elapsed - before - .175) < 1e-9)
    assert.notDeepEqual(meshes.objects.map(mesh => mesh.getMatrixAt(0, new Matrix4()).toArray()), pose)
    meshes.updateArtifacts([upper])
    assert.deepEqual(meshes.status.controlled, [])
  } finally { meshes.dispose() }
})

test('a portable scene retains generated objects and motion links', () => {
  const root = societyNode.parse({ id: 'courtyard', kind: 'community', name: 'Courtyard',
    appearance: { sites: [lower, upper], motionLinks: links } })
  const world = { name: 'Courtyard', nodes: [root] }
  const copy = instantiateWorldScene(readWorldScene(writeWorldScene(world)), 'Courtyard', 'copy')
  assert.deepEqual(copy.nodes, world.nodes)
  const [one] = links
  assert.match(motionLinkIssues([lower, upper], [{ ...one, inputId: 'note' }])[0].message, /existing artifact checkbox/)
  assert.match(motionLinkIssues([lower, upper], [one, one])[0].message, /one linked input/)
  assert.throws(() => instantiateWorldScene(
    { ...readWorldScene(writeWorldScene(world)), places: [{ id: 'orphan', parentId: 'missing', name: 'Orphan', kind: 'office', purpose: '' },
      { id: 'root', name: 'Root', kind: 'community', purpose: '' }] },
    'Broken', 'broken'), /Unknown scene parent/)
})

test('scene generation validates links after resolving the placed objects', () => {
  const plan = { version: 1, objects: [paving, station, receiver], motionLinks: [links[0]] }
  assert.deepEqual(realizeGeneratedScene(plan).motionLinks, plan.motionLinks)
  assert.throws(() => realizeGeneratedScene({ ...plan, objects: [paving, station] }), /existing animated object/)
})
