import { copyFileSync, readdirSync } from 'node:fs'

const source = new URL('../src/shared/', import.meta.url)
const output = new URL('../build/src/shared/', import.meta.url)
for (const file of readdirSync(source)) {
  if (file.endsWith('.json')) copyFileSync(new URL(file, source), new URL(file, output))
}
