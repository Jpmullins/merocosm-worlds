import { execFileSync } from 'node:child_process'
import { existsSync } from 'node:fs'
import { copyFile, mkdir, mkdtemp, readdir, rename, rm, writeFile } from 'node:fs/promises'
import { dirname, join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
import { parseArgs } from 'node:util'
import { galleryEntries, galleryGroupLabels } from '../build/src/shared/luma-gallery.js'
import { sitePresets } from '../build/src/shared/luma-site-presets.js'
import { alderWaterCuts, canalWaterCuts, floatingSamplerBase, onCanalWater, sitePropElevation, tideSampler } from '../build/src/ui/luma-site-layout.js'
import { harborDock, harborInlet } from '../build/src/ui/luma-harbor-skiffs.js'
import { isTransferFixture, makeHarborMounts } from '../build/src/ui/luma-harbor-transfer.js'
import { heronShelf } from '../build/src/ui/luma-alder-herons.js'
import { alderShoalPool } from '../build/src/ui/luma-alder-shoal.js'
import { sealLedge } from '../build/src/ui/luma-harbor-seals.js'
import { sweeperCourts, sweeperSurface } from '../build/src/ui/luma-sweeper-court.js'

const root = fileURLToPath(new URL('..', import.meta.url))
const macBlender = '/Applications/Blender.app/Contents/MacOS/Blender'
const { values: options } = parseArgs({ options: { output: { type: 'string' }, blender: { type: 'string' } } })
const blender = options.blender ?? (existsSync(macBlender) ? macBlender : 'blender')
const output = options.output ? resolve(options.output) : join(root, 'release/luma-blender-library')
if (existsSync(output) && (await readdir(output)).length) throw new Error('Choose a new or empty folder for the exported library: ' + output)
await mkdir(dirname(output), { recursive: true })
const stage = await mkdtemp(join(dirname(output), '.luma-assets-'))
const planPath = join(stage, 'build-input.json')
try {
  const entries = galleryEntries.map(entry => {
    const entryWithLabel = { ...entry, groupLabel: galleryGroupLabels[entry.group] }
    if (entry.group !== 'layout') return entryWithLabel
    const { items } = sitePresets[entry.id]
    const layouts = [{ floor: 0, items }]
    const cuts = canalWaterCuts(layouts)
    const alderWater = alderWaterCuts(layouts)
    const harborMount = makeHarborMounts(layouts)
    const docks = new Set(sweeperCourts(layouts).map(route => route.dock))
    return { ...entryWithLabel, items: items.map(item => {
      if (docks.has(item)) return { ...item, elevation: sweeperSurface }
      if (item.asset === sealLedge || item.asset === harborDock || item.asset === harborInlet) return { ...item, elevation: sitePropElevation(item.asset) }
      if (item.asset === heronShelf && onCanalWater(alderWater, 0, item.x, item.z)) return { ...item, elevation: sitePropElevation(item.asset) }
      if (item.asset === alderShoalPool || item.asset === 'luma/tide-ferry-crossing') return { ...item, elevation: sitePropElevation(item.asset) }
      if (isTransferFixture(item.asset)) return { ...item, elevation: harborMount(item, 0) ?? 0 }
      if (item.asset === tideSampler && onCanalWater(cuts, 0, item.x, item.z)) return { ...item, elevation: floatingSamplerBase }
      return item
    }) }
  })
  await writeFile(planPath, JSON.stringify(entries))
  const script = join(root, 'art/luma/build-blender-library.py')
  for (const step of ['build', 'verify']) {
    execFileSync(blender, ['--background', '--python-exit-code', '1', '--python', script, '--', step, planPath],
      { cwd: root, stdio: 'inherit' })
  }
  await rm(planPath)
  await copyFile(join(root, 'LICENSE'), join(stage, 'LICENSE'))
  await rename(stage, output)
  process.stdout.write(`LUMA Blender Asset Browser library saved to ${output}\n`)
} finally {
  await rm(stage, { recursive: true, force: true })
}
