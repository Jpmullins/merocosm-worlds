# Merocosm Worlds

Merocosm Worlds is the browser-based 3D scene engine and editable LUMA asset library extracted from Merocosm. It includes the original Three.js renderer, generated geometry and motion, scene and object file formats, canvas dashboards, placement tools, and Blender asset sources. It runs as a standalone browser app and exports React components for a desktop or web client.

## Run the standalone viewer

Use Node.js 24.12 or later.

```sh
npm ci
npm run dev
```

Open the URL printed by Vite. Choose a LUMA scene, browse or place assets, switch to eye-level walking, and import or export `.world-scene.json` files. The source library also exports the existing object, furnishing, site, motion, and artifact editor components for a client to mount.

```sh
npm test
npm run build
npm run preview
```

## Embed the renderer

Import `WorldViewport`, its props, scene models, and file codecs from `@merocosm/worlds`. Import `@merocosm/worlds/styles.css` for the viewport and editor styles. Supply scene state and callbacks for navigation, selection, editing, and artifact controls. The renderer can display agents, links, and activity from a host-provided projection of a collective.

Serve the `public/` asset directories alongside the client. If the assets live under a different URL, call `configureWorldAssetBase(url)` before mounting the renderer or loading models. The standalone browser build includes the assets. The npm library contains the renderer and styles, with the full asset tree available in this repository.

Portable scenes retain `merocosm.world-scene.v1`. Loading a scene resolves referenced generated designs and validates place hierarchy. Its scene-only document can be sent to a desktop client for separate enrollment and authority.

## Blender and assets

Editable collections, authoring scripts, and publish manifests are under `art/luma/`. The public asset trees contain exported models, materials, audio, thumbnails, and characters.

```sh
npm run assets:publish -- --manifest art/luma/forum-shade.pack.json
npm run assets:blender -- --output /path/to/LUMA
```

Both commands use Blender. The original world and asset notes describe the source collections and publishing conventions. [Original asset guide](docs/studio-world-assets.md)

## Repository boundary

| Repository | Ownership |
| --- | --- |
| Merocosm Core | Institutional authority, collective execution, reasoning, headless worlds, federation, and SDKs |
| Merocosm Worlds | 3D scene representation, rendering, navigation, visual editors, LUMA runtime assets, and Blender sources |
| Merocosm Studio | Desktop shell, Assistant, connections, app persistence, and the public client integration between Core and Worlds |

Worlds has no dependency on Core or the desktop daemon. Studio can use Core event and state projections as inputs to the renderer. Existing desktop sessions and institution journals remain accessible through their original clients while migration is designed. The separate Studio repository and package integration are follow-on work.

## Provenance

The initial import comes from Merocosm commit `5c78f918e053d3310ae2a2f7789f26c35feb2859` on `codex/generative-world-workbench`. It carries the existing renderer, visual tooling, scene tests, Blender sources, and published assets. This repo keeps the portable scene contract and browser assets independent of desktop storage and governance. See [LICENSE](LICENSE).
