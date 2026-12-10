# Spatial assets and conversational workspace

An explicit architectural build request in the general assistant creates or opens a world and starts construction automatically. The same conversation is linked to it, preserving project membership, memories, repository context and prior messages. Stable user-turn IDs prevent duplicate workspace creation on repeated sends. General chat history retains linked conversations and can reopen their world without resending the build request. The Assistant stays visible beside the World panel. **Create → New world** opens the selected LUMA starter and a linked conversation. **Create → New project** defaults to the open world and focuses the new project’s place on the map. In the World, select **Use in conversation** to bring a person or place into the current conversation. Manual administration, advanced formal models and execution forms are behind **Advanced controls**. Accessible search and the **Places and people here** menu remain available without opening administration. Recent saved construction is collapsed unless it needs attention. The compact composer keeps Send/Stop, source attachment and the selected AI accessible; assistant settings own model configuration.

## Browsing and authoring

Use the World picker to switch worlds. When you enter a place, its path shows the current place and lets you return to its parent or the world. Search works across places and agents. A building with more than one floor offers a level picker while you’re inside.

For manual asset placement or to run a starter demonstration, open **World options → Scene authoring and demos**. This reveals **Edit scene**, **Scene preview**, and any demonstrations supported by that place. A district with multiple levels can also be filtered while working with scene tools.

## Bundled architecture

Worlds uses the original LUMA asset catalog and Blender sources from the LUMA asset worktree. The app ships its facades, overview models, interiors, furnishings, grounds, and crew locally. Older Kenney city and furniture IDs still open from saved worlds. The renderer resolves them to LUMA equivalents while keeping their original IDs in durable history.

A place may save `appearance.asset`, `rotation` in quarter turns, `layout` (district, building or room), and `roomStyle` (studio, library, meeting, office or lounge). Asset IDs are restricted to bundled facades, so an assistant cannot insert an arbitrary remote model URL. Automatic facade selection is stable by place ID; renaming a place does not randomly replace its building. Explicit choices survive subsequent edits. The builder receives the asset catalog and these fields in its validated edit schema.

District/campus overview representations contain up to 16 actual child places, preserving their relative arrangement at a compressed scale. Their labels disclose the total and when only 16 are previewed; entering opens all saved children. Empty districts do not invent houses or agents. Companies default to interior views, while a holding company or campus can use district layout. An explicitly selected company facade takes precedence over its automatic campus overview; the saved inside layout still determines what appears upon entry. Building interiors show floor plates at the actual saved levels and furnished room representations. Agent rooms show actual agent stations. Furnishings are decorative; they do not create workers, seats in a decision body, permissions or resource allocations. Facades are visual skins resized to the organizational envelope; their decorative window rows are not an authoritative floor count.

## Generated districts and world artifacts

Ask the Assistant to create a new visual 3D world and describe its layout, materials, motion, and any panels you want. The connected model writes a validated scene which opens in the World panel of the same conversation. New shapes can use turned profiles, upright or flat extruded outlines, and colors on individual parts. Repeated pieces use one design with multiple placements. Geometry, animation, lighting, and panels render locally. Ask a follow-up to add to the saved world.

In the Assistant workbench, choose **Create → New world → Generated district** and enter a brief such as “a violet seed market promenade.” The district opens in the World panel. The app calculates the layout, meshes, colors, and mechanical motions locally. The generator recognizes courtyard and promenade arrangements, four finish palettes, and different arrangements for garden, market, and observatory briefs. To add another object, reveal scene authoring and choose **Edit scene → Outdoor kit → Generate object**. Add an optional note and place the result on the map before saving.

The Worlds assistant can propose original assemblies through `designOutdoorObject`. The operation accepts a versioned design with part dimensions, material choices, and motion joints. The renderer builds the meshes from the committed design. Identical assemblies share geometry across placements. The generator runs in the app and requires no Blender installation, local subprocess, or asset service. The conversational assistant uses the user's configured model.

The world owns artifacts as data. A generated object can display its artifact title and status in 3D. Open **Artifacts** beneath the map and choose its title, or double-click its display in the scene, to open the accessible A2UI panel. Artifacts can organize text, metrics, checklists, numeric fields, choices, notes, and bar charts into labeled sections with one or two columns. Chart bars can reference numeric inputs on the same artifact. Checkboxes save when changed. Use **Save inputs** to commit other form changes together and **Download JSON** to export the saved state.

Choose **Edit artifact** from a saved panel to change its blocks, sections, and motion bindings alongside a preview. **Outdoor kit → New artifact** prepares a fresh panel on an information stand. In the Outdoor kit you can also attach a panel to a selected generated object.

Use **Download 3D object** to export the mesh recipe, rotation, elevation, saved panel, and motion bindings together. In another world, choose **Outdoor kit → Import world file**, choose either JSON export, place it, and save the layout. A panel export opens on a local information stand. An object export reconstructs the design and any attached panel at the new placement. Each placed copy saves its own form values.

Use **World options → Download scene** to save the world’s spatial layout as a versioned JSON file. The file carries the places, furnishings, outdoor layouts on all floors, lighting, motion definitions, and saved artifact values. Repeated designs are stored once. To create a separate world from that file, choose **Create → New world → Import scene**. The new world starts its own conversation and history. Agent assignments, governance rules, and execution records belong to the original world.

Use **Outdoor kit → New 3D object** to build an object from parts. Select a generated prop and choose **Edit 3D design** to refine it, or edit it while preparing to place it. Select a part in the preview or from the list, then adjust its size, position, material, and color. Drag control points on turned profiles and extruded outlines or edit their coordinates. The Motion tab assigns parts to joints for turns, swings, and glides. **Play motion** previews the joints. Apply the design and save the outdoor layout to commit it. **Download 3D object** also works directly from the editor.

The generated district's **District field notes** include a working station controller. **Run the station mechanism** pauses and resumes the object's joints in place. **Motion rate** applies a multiplier to that object's authored animation and updates the chart. The station display reflects the saved controls. The checking state, form values, and motion settings survive reopening the world. The builder can bind a generated object's motion to its own checkbox and numeric inputs, and use `setWorldArtifactInputs` to change values independently of the object's geometry or the artifact's layout.

## LUMA habitat

The **LUMA habitat** room style furnishes a place with two workstations, task chairs, a service cart, a planted trough, a panoramic wall and a modular deck. Select it under **Building appearance → Room character** or ask the world assistant to apply the LUMA habitat style. It uses the same placement, rotation and instancing as the other room styles. Distant room views use only the floor plate, and dense maps cap furnished habitats at 12, prioritizing selection and proximity to the center of the view.

The six self-contained GLBs in `public/luma-assets` are original Blender models. `art/luma/workstation.blend` holds the detailed workstation and its docking animation. The workstation in the room kit uses its docked pose for static instancing. `art/luma/habitat-props.blend` has one editable collection per supporting asset. The catalog keeps positions in floating point because the renderer bakes transforms into shared geometry before instancing.

The campus adds a research hall, game studio and review commons, each with a simplified overview model. Their exterior facades can be selected independently of the interiors. The LUMA research lab uses an instrument bench, and the LUMA review room arranges up to eight seats around an evidence console. New game commissions select the matching halls and interiors for the research and studio projects while honoring saved overrides. Agent-only LUMA places use the authored room when entered. The chairs and display furnishings do not change membership or permissions.

To rebuild the room kit or campus, run Blender in background mode with `--python art/luma/build-kit.py` or `--python art/luma/build-campus.py`. The scripts use Node and the version-pinned glTF Transform CLI to prepare the exports. The campus source is in `art/luma/campus.blend`. The local Vite preview at `/art/luma/preview.html` uses Merocosm’s organization renderer.

### Conservatory lounge

Enter **Cedar commons** in a new **LUMA Living Campus** to see the conservatory lounge. It combines a curved banquette, woven rug, limestone reading table, ash reed screen, tea service bar, and hanging leaf mobile. Choose **LUMA conservatory lounge** under **Building appearance → Room character** to apply the layout to another room. The existing **lounge** setting uses the same preset.

Each piece is available in **Asset library → Furnishings** and can be placed independently through **Furnish room**. The canopy mobile plays the authored Blender loop in the room, including when the room is empty. Reduce Motion holds its current pose. The room and its independent furnishing masters are in `art/luma/conservatory.blend`. Re-export the furnishings with `blender --background --python art/luma/build-conservatory.py`.

## Arcade architecture kit

Choose **LUMA Arcade District** in **Worlds → New world** to explore four modular buildings connected by garden paths. The sunroom has a conservatory lounge, the Switchback workshop has airframe equipment, the garden terraces have a propagation lab, and the Skybridge studios have the LUMA workstation kit. Choose any facade from **Asset library → Buildings** for an existing place.

The kit has eight original Blender modules with detailed and overview meshes. Building recipes in `src/shared/luma-architecture-kit.json` stack bays on a shared foundation and add a roof or gallery link. Worlds uses the same mesh batches wherever a module is repeated. A new recipe reuses those meshes and supplies its entrance, footprint, and room style for placement. Previously saved facade IDs retain their existing assets.

Open `art/luma/architecture-kit.blend` to view all four buildings or switch to **Editable arcade modules** to work on the source pieces. The exported Blender library includes the standalone modules and assembled facades. Rebuild the models and building previews with `blender --background --python art/luma/build-architecture-kit.py -- --thumbnails`.

## Forum architecture kit

Choose **LUMA Forum** in **Worlds → New world**. Its assembly hall, canopy conservatory, Meridian observatory and Lantern exchange combine seven new modules with the arcade foundation and glazed link. The colonnade has an open arched threshold, the atrium shows its planting beds through the glazing, and the observatory uses a ribbed dome. Follow the covered promenade in **Guided walk** or enter the conservatory to see its furnished lounge.

Use the four facades in **Asset library → Buildings**. The standalone modules are under **Equipment → Building modules**. Each module has detailed and simplified meshes. Buildings reference the same geometry at either level, and individual bay columns can turn to face a street or court.

Edit the modules and assembled examples in `art/luma/forum-kit.blend`. Building recipes are in `src/shared/luma-forum-kit.json`. Rebuild the kit with `blender --background --python art/luma/build-forum-kit.py -- --thumbnails`. The Forum and Arcade modules share the 3.6-metre foundation grid.

## Market architecture kit

Choose **LUMA Market Quarter** in **Worlds → New world**. Three furnished buildings face a public court with a turning petal sculpture. **Walk at eye level** follows the courtyard path from the south landing toward the market hall. The sculpture's three crowns play their Blender cycle outdoors and pause with Reduce Motion.

The four Market modules share the 3.6-metre Arcade and Forum grid. A ribbon arch frames the entrance. The glazed display bay has pottery and recessed ash shelves, and the reading balcony has a sheltered bench and planted alcoves. The curved skylight fits the standard roof slot. Use **Customize facade** to combine the new pieces with compatible Arcade and Forum modules. The four pieces and the three assembled buildings are available in **Asset library**, and **Ribbon market court** is a placeable outdoor layout.

The editable modules, building assemblies, and petal sculpture share `art/luma/market-kit.blend`. Rebuild the modules and previews with `blender --background --python art/luma/build-market-kit.py -- --thumbnails`. Re-export the sculpture's motion with `npm run assets:publish -- --manifest art/luma/market-court.pack.json`.

## Facade finishes

In **Customize facade**, use **Facade finish** to preview Canal, Kiln, Iris, or the original materials on any Arcade, Forum, or Market building. A saved finish applies to that building's compatible modules, including replacement bays and roofs. New Market Quarter worlds open with Kiln on the market hall, Canal on the exchange, and Iris on the reading gallery.

Both detail levels use the same finishes and batch geometry across buildings with different palettes. The paint changes porcelain, ceramic, enamel, and opaque facade glass. Surface maps, lighting, planting, and the placement footprint follow the selected building modules.

Build the editable Blender finish samples with `blender --background --python art/luma/build-facade-finishes.py -- /path/to/output`. Blender and Worlds read the palettes from `src/shared/luma-facade-finishes.json`.

### Customize a facade in Worlds

Select an Arcade, Forum or Market building on any outdoor map and choose **Customize facade**. Pick walls, entries, and roofs by bay while orbiting the live 3D preview. **Save facade** applies those choices to the selected building. Use **Reset to preset** to restore the architect’s original combination, or **Cancel** to discard the draft. Choosing a different building from the asset library starts from that building’s preset.

All three kits share compatible wall and roof slots. Door bays and glass links retain their openings, so the place keeps its current floor plan and path connections. Survey flight clearance follows the assembled roof height. The Breeze canopy is available across the kits and has its own editable Blender geometry, ceramic louvers, and simplified mesh for distant views.

## Outdoor kit

In a district, open **Edit scene → Outdoor kit**. **Edit scene** also contains manual room furnishing, facade, placement, and move controls. Choose **Layouts** to place a complete layout, or **Individual props** for single models. Set the orientation and click the map. The outline shows how much ground the layout occupies. Select any placed prop to move, rotate, or remove it. **Save outdoor layout** saves the selected floor with the district. The rainwater garden combines a flowing recirculation channel, a timber footbridge, and planted banks.

The pollinator garden combines coneflower, foxglove, and golden yarrow beds with an ash-and-ceramic nesting tower. Butterflies move between the flower positions authored in Blender, including blossoms on nearby beds on the same floor. Worlds shows up to twelve butterflies per view. Reduced Motion holds the flowers, butterflies, water, and reeds steady. The butterfly has a separate editable rig and wingbeat in `art/luma/meadow-butterfly.blend`.

**Meadow brush** in the Outdoor Kit scatters birches, grass, ferns, daisies, limestone, and grassy banks in 12-, 24-, or 40-metre patches. The brush leaves clear space for saved props, buildings, paths, tram tracks, and flight aprons. Every piece can be moved or removed after planting. **Birch glade** is a hand-arranged layout using the same assets. Wind moves the leaves and grass, and butterflies visit the daisies. The six models share an editable `art/luma/meadow-kit.blend` and can be exported with `blender --background --python art/luma/build-meadow-kit.py`.

**Woodland brush** plants pine and copperleaf groves, limestone, berrying juniper, violet lupines, and fallen alder logs in 24-, 40-, or 64-metre patches. Props beside paths and buildings remain individually editable. Butterflies visit the three forage points authored on each lupine patch. Place **Woodland rest stop** for a composed sample with a short pedestrian path, or use the individual woodland models in another layout.

Worlds batches distant woodland props with the simplified models and retains up to 28 detailed specimens as you move closer. Selecting a woodland prop in the Outdoor Kit prioritizes its detailed mesh. The two meshes share the same saved position, rotation, and dimensions. The three new Blender collections and their overview models are in `art/luma/woodland.blend`. Rebuild the distance meshes with `blender --background --python art/luma/build-woodland.py` and publish the editable assets with `npm run assets:publish -- --manifest art/luma/woodland.pack.json`.

The **Renewables courtyard** combines a helical wind rotor, a tracking solar canopy, water equipment, a flywheel store, and an analog power console. The rotor follows campus wind, and the canopy tilts toward the light. The console shows solar output, wind output, and draw from campus services and actively charging survey docks on the same floor. Its roller indicates whether the microgrid is storing or supplying power. The flywheel and reserve dial respond to the stored energy level. The display uses a simplified energy budget and an accelerated storage clock. Reduce Motion holds the mechanism poses. Place the courtyard or its individual pieces from the Outdoor Kit, then use **Focus microgrid** to see the console and store up close.

The editable Blender assemblies and their gallery actions are in `art/luma/renewables.blend` and `art/luma/microgrid.blend`. Rebuild the sources with `build-renewables.py` and `build-microgrid.py` in the same directory.

The walkway kit includes a straight span, curved turn, sheltered canopy, three-way junction, and sloped landing. In **Outdoor kit**, choose **Individual props** and search for **Walkways**. Move the piece near an open end on the same floor. A mint ring shows where the two sections will meet. The **Walkway orientation** menu can match the adjacent section or hold the angle you pick. Switch off **Snap walkway ends** to place at the exact pointer position or written coordinates. **Canopied promenade** is a complete branching layout in the same catalog.

Walkway deck heights and port locations are shared between the runtime and the Blender exports. The Blender source is `art/luma/site-kit.blend`. The `src/shared/luma-walkways.json` file defines the ports, and `art/luma/walkway_kit.py` builds each piece.

After saving a walkway, open **Guided walk** and pick a start, destination, and character. **Preview walk** plays the Blender walking clip along the connected decks, curves, and ramps. **Follow character** keeps the walker in view. You can pause, resume, or close the preview, and Reduce Motion holds the pose. Walkway previews use temporary characters and leave the saved layout and world roster intact.

The outdoor catalog lives in `src/shared/luma-site-kit.json`, and the editable Blender scene is `art/luma/site-kit.blend`. The editor and Blender renderer share the layout coordinates in `src/shared/luma-site-layouts.json`. The export accepts asset names after `--` to rebuild individual models.

```sh
blender --background --python art/luma/build-site-kit.py
blender --background --python art/luma/render-furnishing-thumbnails.py -- --site-kit
blender --background --python art/luma/render-furnishing-thumbnails.py -- --site-layouts
npm test
```

The tests compare each catalog size against its exported mesh and check that its thumbnail is bundled. Copies of the same asset share a rendering batch per mesh primitive.

The outdoor kit shares ash timber, limestone, and glazed ceramic between its models. The Blender file packs the color, normal, and roughness maps and marks the finishes for reuse in Blender's Asset Browser. The packaged app loads one copy of each map from `public/luma-materials` as needed. The GLBs carry the palette and UV layout. The material-to-surface assignments and tile sizes live in `src/shared/luma-surface-materials.json`.

To edit or regenerate these finishes, run `blender --background --python art/luma/build-surface-maps.py`, then rebuild the site kit and its previews. The surfaces are generated locally from the recipe in the repository.

### Moving promenade

Choose **LUMA Transit Garden** in **Worlds → New world**. Start **Guided walk** or **Walk at eye level** to cross two moving walkways, the sheltered transfer deck, and their sloped landings. The belt carries the pedestrian at 0.6 metres per second in its direction of travel. Crossing against the belt slows the walk. Reduce Motion holds the treads and the preview position.

Place the **Moving promenade** layout in any outdoor district, or snap the belt, shelter, and landing into existing routes from **Outdoor kit → Individual props → Walkways**. Rotate a belt to choose its travel direction. Celadon, Apricot, Iris, and Porcelain share the same meshes and can be changed per prop. The ribbed tread and its Blender action are editable in `art/luma/moving-promenade.blend`. Publish the kit with `npm run assets:publish -- --manifest art/luma/moving-promenade.pack.json`.

### Garden finch birdbath

Choose **Focus birdbath** in a new **LUMA Transit Garden**. The copper-capped finch hops from the coping, splashes in the pool, and flies a short circuit before landing back on the rim. Wing, tail, head, foot, and splash animations share one Blender timeline. Reduce Motion holds the cycle.

Place **Garden finch birdbath** from **Outdoor kit → Individual props**. The visitor follows the prop's rotation and floor, and up to ten nearby baths show finches at once. The glazed bath and layered-feather bird share the editable `art/luma/garden-finch.blend`. Publish the two assets with `npm run assets:publish -- --manifest art/luma/garden-finch.pack.json`.

### Sky Garden lift

Choose **LUMA Sky Garden** in **Worlds → New world** and leave **All floors** selected. **Walk at eye level** enters the glazed cabin from the public path and steps out onto the planted terrace seven metres higher. The cabin and counterweight travel in opposite directions. The boarding gates close for the ride and open when the cabin reaches the destination. Reverse the route to ride back down, or choose **Preview walk** to follow a LUMA character. Reduce Motion holds the passenger and cabin together.

Place the **Sky Garden glazed lift** or **Sky Garden terrace** from **Outdoor kit → Walkways**. Both are placed at the floor that supports their columns. The lift's upper socket and the terrace's entrance join ordinary walkway pieces on the floor above. The reusable Blender collections and their original motion are in `art/luma/sky-garden.blend`. Publish them with `npm run assets:publish -- --manifest art/luma/sky-garden.pack.json`.

### Tide Ferry

Choose **LUMA Tide Ferry** in **Worlds → New world**. **Walk at eye level** takes you onto the solar catamaran, across the basin, and ashore in the other garden. The ramp retracts and the gates close before departure. When the boat is at the far dock, it crosses empty while the walker waits safely behind the boarding threshold. Switch **Start** to the other landing for the return trip. **Preview walk** follows a LUMA character. Reduce Motion holds the passenger and vessel together.

Place **Tide Ferry crossing** from **Outdoor kit → Individual props → Walkways** or stamp the full **Tide Ferry gardens** layout. Both dock sockets join standard walkway pieces on the same floor. The crossing includes the boat, its two docks and the basin, so rotating the kit keeps their alignment. Edit the catamaran, gates, boarding plates, and original crossing animation in `art/luma/tide-ferry.blend`. Republish with `npm run assets:publish -- --manifest art/luma/tide-ferry.pack.json`.

### Pebble maintenance court

In **Worlds → New world**, choose **LUMA Pebble Court** and select **Focus sweep court**. Pebble leaves the charging dock, follows the marked lane around the beds, and parks at the end of each lap. Start **Preview walk** or **Walk at eye level** to see the sweeper stop and lift its brushes when a pedestrian is in the crossing. It resumes when the crossing clears. Reduce Motion holds its movement and brush pose.

Place **Pebble maintenance court** from the Outdoor kit to bring the lane, dock, and connected walk into another district. The court uses the standard walkway sockets and can be rotated as a unit. The sweeper runs when its dock is aligned to the court. The vehicle, dock, and court are editable in `art/luma/sweeper-court.blend`. Publish with `npm run assets:publish -- --manifest art/luma/sweeper-court.pack.json`.

### Greenbelt

Compact ground-floor garden districts open onto rolling terrain with layered limestone, pine copses, and copperleaf groves. The surrounding land starts outside the playable district and joins the existing lawn at the same height. Shorelines stay open and paths and aprons sit on level ground. Distant trees use lighter Blender meshes and share renderer batches. The sky follows the camera and the campus lighting. Reduce Motion holds cloud drift and wind in the trees.

Place **Greenbelt clearing** from the outdoor layouts, or use its trees and limestone bluff individually. The manually placed models gain detailed meshes near the camera or when selected in the Outdoor Kit. The three editable collections and their distance meshes are in `art/luma/greenbelt.blend`. Rebuild the distance meshes with `blender --background --python art/luma/build-greenbelt.py` and publish the placeable pieces with `npm run assets:publish -- --manifest art/luma/greenbelt.pack.json`.

### Waterfront

Choose **LUMA Waterfront** in **Worlds → New world** for a connected quay with an arched bridge, two ash piers, planted limestone banks, and three floating optical samplers. Use **Guided walk → Preview walk** to cross the bridge with a field technician. **Follow character** keeps the camera with the walk. Reduce Motion pauses the water and samplers along with the walkthrough.

Place **Quay crossing** as a complete outdoor layout or use the five pieces separately. Join **Limestone canal reach** sections end to end in eight-metre steps, with a **Canal headwater** at either end. Joined reaches open a continuous space in the terrain on their own floor. Campus ground routes and flight aprons reserve that space, and the footbridge joins ordinary walkway pieces at both ends. Tide samplers float when placed on the canal.

The editable dock, bridge, canal and sampler are in `art/luma/waterfront.blend`. The **Editable waterfront modules** scene contains the individual models. Re-export them with `blender --background --python art/luma/build-waterfront.py -- --thumbnail`.

### Alder minnow shoal

The creek in **LUMA Alder Run** and **LUMA Alder Canopy** includes a clear-water reach with a planted gravel bed. Nine minnows swim together, bend their tails as they turn, and scatter after a nearby heron strikes the water. Reduce Motion holds the minnows, heron, and current still.

Place **Alder minnow shoal** from **Outdoor kit → Layouts**, or join an individual **Alder clear-water shoal** to a creek in five-metre steps. The minnow and the reach share the editable `art/luma/alder-shoal.blend`. Publish changes with `npm run assets:publish -- --manifest art/luma/alder-shoal.pack.json`.

## Asset library

Open **Worlds → Asset library** to search the bundled LUMA collection. Orbit or zoom the original 3D model and select **Play motion** where a preview is available. Use a building or crew model on the selected place or agent. A furnishing opens the room draft, and an outdoor prop or layout opens the placement editor for the current district.

The gallery builds on the placement catalogs. `src/shared/luma-gallery.json` supplies names for architecture, campus equipment, vehicles, and crew alongside the room and site catalogs. Regenerate their Blender thumbnails with `blender --background --python art/luma/render-furnishing-thumbnails.py -- --gallery`.

### Publish a Blender asset pack to Worlds

Put each model in a named collection inside an editable `.blend` file under `art/luma`. Keep the assembly and its parent objects together, make linked objects local, pack textures, and model at one Blender unit per meter. Keep the lights and camera for your studio render in a separate collection.

Copy `art/luma/field-service.pack.json` and give each model a stable `luma/…` ID, display name, category, Blender collection, and placement target. Choose `furnishing` for rooms or `outdoor` for district props. Set `batchStatic` to join the geometry of a stationary model by material for instanced placement. For a moving assembly, `timeline` exports a named clip over an explicit range. Set `ambientClip` on a furnishing with rigid animated parts to run that clip in the room and honor reduced motion.

```sh
npm run assets:publish -- --manifest art/luma/field-service.pack.json
```

The publisher exports a bundled GLB and a studio thumbnail, measures the model in meters, and centers it on its base. It writes the resulting catalog entries after every asset in the pack verifies. Repeating the same command skips unchanged assets. Rebuild Merocosm to include the new pack in the desktop app. Assets appear in the gallery and the placement editors, and `npm run assets:blender` adds their editable collections to the Blender library.

The Field Service pack ships a six-second lens calibration carousel, a shelf with six sample cases, and an outdoor terminal with an embedded readout texture. The authoring file is `art/luma/field-service.blend`. Use it to edit the parts, materials, and keyframes, then run the publisher again. The terminal is scenery for survey sites. Flight, charging, and survey results are driven by the existing survey simulation.

### Reuse the kit in Blender

Run `npm run assets:blender -- --output /path/to/LUMA` with Blender installed. The command uses the macOS app when installed in Applications and otherwise finds `blender` on your path. Pass `--blender /path/to/blender` to use another executable. The output contains the Blender library, its Asset Browser catalogs, an index of sources and actions, and a rendered example scene. The exporter checks that the saved file can append the assets into an empty project.

Open **Merocosm LUMA.blend** and choose the **LUMA Assets** workspace to see the catalog in Blender. To reuse the kit in another project, add the exported folder under **Preferences → File Paths → Asset Libraries**. Select that library in the Asset Browser, then drag a model or layout into your viewport. Keep `blender_assets.cats.txt` beside the `.blend` file to retain the categories. **Make Instances Real** exposes the objects from a placed collection for editing.

The export builds its inventory from the same catalog as Worlds. Outdoor props and key mechanical assets use the editable Blender collections. Other entries use the bundled GLBs, including the crew rigs and action clips. Textures are packed, layout pieces reuse the same data, and the index records which source and actions each entry carries. The Merocosm runtime continues to drive simulation state in Worlds.

## Rotor maintenance bay

In a new **LUMA Arcade District**, enter **Switchback workshop** to find the rotor balancing cell, open wash cabinet with loaded drying racks, and ash acoustic screen. The cell lifts the same impeller model used by the survey aircraft, runs it on the balancing spindle, and returns it to its tray. The 11-second loop runs in the room and pauses with reduced motion. It is an equipment demonstration for the room.

Choose **LUMA rotor maintenance bay** under **Building appearance → Room character** to equip another space. The three pieces can also be placed individually from the asset library. The original arm joints, jaw tracks, impeller and cabinet geometry are editable in `art/luma/maintenance.blend`. Republish the kit with `npm run assets:publish -- --manifest art/luma/maintenance.pack.json`.

## Seedling lab

Enter **Meadow garden terraces** in a new **LUMA Arcade District**, or **Meadow growing house** in a new **LUMA Living Campus**. The propagation wheel brings six upright trays through its misting station. On the inspection bench, a sample slides under the lamp, turns, and returns to the front. Both cycles run in the room and pause with Reduce Motion.

Choose **LUMA seedling lab** under **Building appearance → Room character** to use the layout elsewhere. Both machines are also available in **Asset library → Furnishings**. Edit the assemblies in `art/luma/propagation-lab.blend` and publish with `npm run assets:publish -- --manifest art/luma/propagation-lab.pack.json`.

## Windward listening chimes

In a new **LUMA Windward Station**, choose **Focus chimes** or pass the sculpture on the weather walk. Wind moves the bronze sail, the striker, and four suspended pipes. Open **Scene preview** and choose **Chimes off** to enable the audio. The notes fade with distance and shift across the stereo field as you move. Calm wind and Reduce Motion hold the sculpture and its notes.

The sculpture is placeable from **Outdoor kit → Individual props** and the Windward weather walk layout. Edit the five moving assemblies in `art/luma/windward-chimes.blend`. The four reusable WAV samples come from the tuning and strike cues in `src/shared/luma-windward-chimes.json`. Regenerate them with `python3 art/luma/build-windward-chime-audio.py` and publish the model with `npm run assets:publish -- --manifest art/luma/windward-chimes.pack.json`.

## Scout wind tunnel

Enter **Windward field lab** in a new **LUMA Windward Station**. The test bench opens its curved visor for inspection, closes it, and then runs the captive Scout's impellers. The cradle moves through its test angles while an analog dial and airflow ribbons show the scripted test cycle. Reduce Motion holds the mechanism poses.

Place **Scout wind tunnel** from **Asset library → Furnishings**, or append the editable collection from `art/luma/scout-wind-tunnel.blend` in Blender. The model reuses the geometry of the Scout aircraft from the survey fleet. Publish it with `npm run assets:publish -- --manifest art/luma/scout-wind-tunnel.pack.json`.

## Survey docks

The flight hangar has twelve docks and the field outpost has four. Each dock's guide lamps and five-segment charge meter follow the aircraft assigned to it in the survey simulation. The two yards can show different states as their teams land and recharge. The **Pad lights** guide in Worlds identifies each state. Reduced-motion mode keeps the lights steady.

The source is `art/luma/flight-yard.blend`. The dock tray and lens export together with `blender --background --python art/luma/build-flight-yard.py -- survey-charge-pad survey-dock-lens`. Blender and Worlds take their lens positions from `src/shared/luma-dock-lights.json`. Worlds uses one instanced mesh for every guide and meter segment in the visible yards.

Choose **Edit scene → Add survey hub** on an outdoor floor to place a three-bay service building and a 24-dock apron. Choose **Two-yard survey** with two hubs on the same floor to fly 48 aircraft in separate sectors. Each sector needs a survey site. The existing hangar and outpost can also partner with a hub.

Edit the hub and apron in `art/luma/survey-hub.blend` or use the individual assets from the Blender library. Rebuild the detailed facade, overview facade and apron with `blender --background --python art/luma/build-survey-hub.py`.

### Survey uplink station

Create **LUMA Windward Station**, then choose **Airborne relay survey** and **Run survey**. **Focus uplink** frames the ceramic antenna and its mechanical status display. The two-axis mount follows the relay aircraft as it climbs and holds its station. Choose **Simulate link loss** once aircraft are using the relay. The display turns to **Recovery**, the dish lowers, and the fleet returns to the apron.

Place a **Survey uplink station** from **Outdoor kit → Flight operations** to equip another hangar. In relay mode, the drone links originate at the nearest station on the hangar's floor within 24 metres of its apron controller. The station uses the survey sandbox's simulated range model. The two gimbal joints and four-sided display are editable in `art/luma/survey-uplink.blend`. Publish changes with `npm run assets:publish -- --manifest art/luma/survey-uplink.pack.json`.

## Survey range starter

Choose **LUMA Survey Range** in **Worlds → New world**. Four 24-dock yards open with their own aerial calibration plots. **Drone survey → Run survey** dispatches all 96 aircraft. Each crew stays inside its sector, sweeps a plot, and returns to its own pads. The instrument lights turn amber during sampling and mint when the reading is recorded. Use **Focus** on a crew to see its yard up close. **Recall fleet** brings all active crews home.

Choose **Watch formation** to follow a crew from takeoff to landing. Switch crews with **Formation** and use **Lead aircraft** to inspect a single aircraft in motion. **Back to map** or Escape restores the previous view. The Flight observation station is available in **Outdoor kit → Flight operations**, with the original optical sweep in `art/luma/flight-observation.blend`.

Choose **Focus formation table** on the Survey Range map to see the live positions of all 96 aircraft in miniature. Each crew keeps its flight color. Vertical guides show the aircraft rising at different heights and disappear on landing. Reduce Motion holds the table still. Place a Formation rehearsal table on another survey floor using **Outdoor kit → Science and survey**.

The table's nine-second Blender rehearsal shows four miniature crews taking off and returning. Play it in the Asset Library or edit the table and its 24 moving aircraft in `art/luma/formation-table.blend`. Publish changes with `npm run assets:publish -- --manifest art/luma/formation-table.pack.json`.

**Four-yard survey** is also available on other outdoor floors with four or more flight yards. It uses the lead yard and the three nearest yards on that floor. Leave enough space between aprons for the four formations, and give each sector a reachable survey site. Aerial survey stations and field sampling stations take precedence over other places as survey targets in this pattern.

Choose **Grid coverage survey** under **Flight pattern** to send each of the 96 aircraft to read a specific tile. Use **Focus field** on a crew to watch its ceramic targets turn from optical checkerboards to green check marks as readings finish. **Recall fleet** preserves tiles that already recorded. A new run clears the field. Reduce Motion shows the recorded face immediately.

Place **Survey coverage field** from **Outdoor kit → Science and survey**. The grid pattern needs four same-floor survey hubs, with one field inside each sector and aligned with its 24-pad apron. Rotate the field to match the hub's orientation and leave room around its perimeter. The editable tile axles, grounds, and rehearsal are in `art/luma/coverage-field.blend`. Publish with `npm run assets:publish -- --manifest art/luma/coverage-field.pack.json`.

Place an **Aerial survey station** or the full **Aerial calibration plot** from the outdoor library. Each uses the same optical sweep in the gallery and Worlds. Edit the original instrument and keyframes in `art/luma/survey-range.blend` and re-export with `blender --background --python art/luma/build-survey-range.py`.

## Lantern Court starter

Choose **LUMA Lantern Court** in **Worlds → New world** for an evening promenade with three tea kiosks, animated awnings, and opal lamps. In **Outdoor kit**, choose an item under **Placed props** and change **Prop finish**. Porcelain, Celadon, Apricot, and Iris share the same meshes and keep their finish when saved or stamped as part of the Lantern promenade.

The kiosk, lamp, and settee are in `art/luma/lantern-court.blend`. `art/luma/lantern-court.pack.json` defines the shared palette and the Blender material it tints. Publish the pack with `npm run assets:publish -- --manifest art/luma/lantern-court.pack.json`. The Blender Asset Browser version of the promenade includes its colorways and shared geometry.

## Rain Garden starter

Choose **LUMA Rain Garden** in **Worlds → New world**. The Rainharp’s petal-shaped canopy drains into a catch collar, and showers bring out surface ripples in the Cascade basin. **Walk at eye level** takes you past both pieces. Open **Scene preview** and switch **Weather effects** between **Clear** and **Light rain** while exploring. The preview keeps the garden’s saved layout in place. Reduce Motion keeps the overcast lighting and holds the rain effects still.

The collector, its authored runoff clip, and the basin are in `art/luma/rainharp.blend`. After editing the Blender collections, publish them with `npm run assets:publish -- --manifest art/luma/rainharp.pack.json`. Both pieces and the full Rainharp courtyard are available in the asset library.

## Orchard starter

Choose **LUMA Orchard** in **Worlds → New world**. The starter has two apricot plots with fruiting and flowering trees, a ceramic irrigation rill, and a canopy scanner in each plot. **Drone survey → Run survey** sends two formations of 24 Skylarks. Their gimbals scan each plot while its ground instrument sweeps. The ground instrument turns amber during observation and mint after recording. The crews return to their respective yards to recharge.

Open the **Asset library** to orbit the orchard plot, place its pieces outdoors, or play the scanner’s authored sweep. The trees and rill move gently in Worlds and respect reduced motion. The terrain, trees, and instrument placements are editable without changing the flight controls.

In **Vehicles**, select **LUMA Skylark canopy drone** and choose **Canopy sweep** to see the moving optics. Any formation assigned an orchard canopy scanner uses Skylarks unless its route also includes a Waterline profiler. The editable airframe, fan actions, and sensor cartridge are in `art/luma/survey-skylark.blend`. After editing that file, publish the model, cartridge, distance mesh, and preview with `blender --background art/luma/survey-skylark.blend --python art/luma/build-survey-skylark.py -- --export-existing`.

Edit the four source collections in `art/luma/orchard.blend`. Publish them with `npm run assets:publish -- --manifest art/luma/orchard.pack.json`. To refresh the plot thumbnail, run `blender --background --python art/luma/render-furnishing-thumbnails.py -- --site-layouts orchard-survey-plot`.

## Estuary starter

Choose **LUMA Estuary** in **Worlds → New world**. **Drone survey → Run survey** launches 24 Kingfishers over the shoreline and 24 standard survey drones over the dry bank. The Waterline profiler and aerial calibration station sweep during their crew’s observation, and the recorded readings light mint. Both crews return to their own charging docks. Use **Focus** on either crew to see its aircraft up close.

The Kingfisher has ceramic fan guards, twin landing sponsons, and a downward-facing optical assembly. The same fleet renderer animates its four impellers and uses a lighter mesh at a distance. A formation whose route includes a Waterline profiler uses Kingfishers. Put **Estuary observation bank** or the individual instruments and reeds on an outdoor floor to use them in another world.

The editable aircraft and rotor actions are in `art/luma/survey-kingfisher.blend`. Rebuild its detailed and distance meshes with `blender --background --python art/luma/build-survey-kingfisher.py`. The profiler head, its four-second Blender sweep, and the reed bank are in `art/luma/estuary.blend`. Publish those props with `npm run assets:publish -- --manifest art/luma/estuary.pack.json`.

## Survey campus starter

In **Worlds → New world**, start with **LUMA survey campus**. The saved campus opens with nine places, six outdoor layouts, and the Field Operations pavilion. Enter the pavilion to edit its furnished room. Use **Drone survey → Two-yard survey** to dispatch sixteen aircraft across the research grounds, and **Run tram** to operate the campus line.

The biodiversity survey plot includes a field sampling station, optical calibration mat, planted banks, and path lights. A sampling station saved in the Outdoor Kit adds a survey stop on its floor. The optics swivel and the halo turns amber when a fleet observes the station. The halo turns mint after the sample is recorded for that flight. Reduce Motion holds the optics steady while the colors still follow the flight. The plot and both new models are available in the asset library.

For an outdoor view, open **Scene preview → Lighting** to choose **Daylight**, **Golden hour**, **Blue hour**, or **Day cycle**. Scene previews do not save a revision of the world. The sun casts shadows from the buildings and outdoor assets on compact maps. Reduce Motion pauses the day cycle and applies manual lighting choices immediately.

World creation saves the starter as revision zero. The world contains regular, editable places and props, so each new campus can be changed independently. The drone and tram simulations use their existing controls.

Edit the pavilion in `art/luma/field-operations.blend`. Regenerate its detailed and overview GLBs with `blender --background --python art/luma/build-field-operations.py`. The Worlds template uses the outdoor presets in `src/shared/luma-site-layouts.json`.

## Living campus starter

Choose **LUMA living campus** in **Worlds → New world** for two 24-dock survey hubs, a two-stop tram, and twelve furnished or service places. The starter places 96 outdoor props, including a 23-metre promenade, the renewables courtyard, birch and meadow plantings, and a field sampling station in each survey sector.

**Start campus preview** launches the survey, runs the tram, starts a technician on the selected walkway route and delivers a field kit between the depots. **Follow character** moves the camera along the walk. **End campus preview** closes the walk and its freight preview, recalls any active survey and parks the tram at its next stop. Equipment and wildlife keep their ambient motion while the campus remains open.

Choose **Deliver field kit** in **Campus freight** to run the delivery independently. The loading lift places an apricot tote onto the rover. The rover yields to a technician at the pedestrian crossing, delivers the tote to the receiving lift, and returns empty. The receiving lift puts the tote on its shelf. **Focus loading bay** and **Focus receiving bay** frame the two lifts. The rover, removable tote, and articulated lift are separate assets in the library, with editable Blender sources in `art/luma/campus-freight.blend`.

### Tram boarding equipment

Choose **Focus tram stop** in **Campus tram** to see the boarding gate and mechanical arrival sign. Connected stations have one set at each platform. The sign turns from **Wait** to **Arriving** as the tram approaches. The glazed gate slides open with the tram doors and closes before the car moves. With Reduce Motion enabled, the sign changes face immediately.

Both pieces have motion previews in **Asset library → Outdoor props**, and their editable Blender collections are in `art/luma/tram-platform.blend`. Publish changes with `npm run assets:publish -- --manifest art/luma/tram-platform.pack.json`.

The reusable promenade gate is available in the outdoor asset library. Edit its geometry in `art/luma/promenade-gate.blend`; export it with `blender --background --python art/luma/build-promenade-gate.py`. The saved starter's placements are in `src/shared/luma-living-campus.json`.

## Rendering ownership and bounds

A map retains its renderer, camera and controller across selection, status and graph revisions. Model templates have a bounded shared CPU cache; reference counting releases geometry, material and texture GPU allocations when the final map stops using them. Instances group by actual geometry/material. For more than 256 visible definitions, distant places use the supplied lower-detail models; up to 48 visible/selected places gain full detail. Agent character detail retains its separate bound of 24 for small views and 12 for dense views. Labels have 64 reusable textures, bounded non-overlapping lanes and connectors to their actual objects. Camera fitting checks every box corner in camera coordinates. Offscreen maps skip rendering.

Structural revisions still rebuild instance batches and scene contents. Instrumentation reports synchronous first-frame scene-build time separately from rolling frame intervals, so an apparently good p95 frame interval does not conceal the rebuild cost. Remaining work includes incremental structural updates, wider sustained density tests, outdoor environment composition, richer characters/interiors and larger mechanism-driven workflows.

## Evidence

The isolated browser verified company → floor → team → Ada navigation, stable renderer identity across those transitions, visible Send controls and selected-person conversation context. A short synthetic 10,000-place overview initially measured about 19ms p95 frame intervals; focusing its last place introduced 25 detailed buildings at the same approximate frame interval. These are short rendering samples on this Mac, not execution throughput or a guarantee across devices. Hierarchy samples at larger viewport sizes ranged roughly 24–33ms p95. The final signed package passed bundled-file loading and direct chat-to-world UI checks; see `release/direct-world-check/evidence.json`, `assistant-entry.png` and `organization.png` (locally generated).

A real Spark/Qwen conversation created Harbor Studio, a Research team, Ada and Grace, saved distinct commercial/house facades and anonymous two-round deliberation. A second conversational request changed Ada's instruction and output cap to 768 tokens. Comparison of saved revisions 1 and 2 confirmed that the other nodes, model bindings, roles and trust families were preserved; no agent execution was launched. The first verification harness missed a hash import after the edits succeeded; verification was completed against the saved revisions. Local evidence: `/tmp/merocosm-live-architecture-d75D4m/conversational-edits.json`.

A second real Spark/Qwen check started from an ordinary unlinked personal chat. Its request created `world-078389e3-d5cc-4627-addd-a68211e5cd47`, linked conversation `1c20679e-c1d2-44b2-9ba9-b5debdfc33de`, and saved five definitions with explicit facades and anonymous two-round deliberation. The model used “Harbor Studio Company” and “Research Team” as labels; verification matched their saved kinds and requested identities rather than assuming exact suffix-free labels. The same conversation then changed Ada to a 768-token output limit, preserving the other nodes, roles, families and model assignments. No agent execution ran. Evidence: `/tmp/merocosm-live-architecture-DuDKLR/conversational-edits.json`. Browser entry verification sent one user message from the general assistant, opened the map automatically, completed four deterministic construction batches, and retained exactly two chat messages—no duplicate builder conversation or extra build click.

## Outdoor composition and neighborhood edits

Outdoor scopes can save `appearance.landscape` as `city`, `garden` or `bare`. The setting inherits through the actual containment tree until a nested place overrides it. The default is city. City views add planted plots and streets; garden views use softer paths and more trees; bare restores the planning grid. Building interiors retain their actual floor/room layout. A `stylePlaces` edit can change one place or a filtered subtree without replacing its agent configurations, policies, budgets, relationships, positions or other appearance choices. The assistant can request this directly. `automaticAsset:true` explicitly clears facade overrides to restore stable per-identity variety; it does not silently replace an explicit facade during ordinary rendering.

Surfaces use three instanced batches. Street corridors occupy empty coordinate bands outside saved building footprints, so custom positions cannot cause a street to cut through a building. Each floor has its own ground and corridor plan, with at most 64 corridors per axis per floor. Dense or overlapping arrangements can have no clear street band; rendering does not move buildings to force a road. Trees use the bundled licensed GLBs, belong to real places for picking, and appear only in detailed representations. They are decorative and do not create agents, resources, transport privileges or communication rights. Agent-only outdoor scopes retain ground without creating fake buildings.

Labels use a viewport-area budget of at most 16; ordinary labels show just the name and stay close to their anchor. Selected labels retain role/status detail. This avoids filling a city with large repeated kind badges. The original 64-texture ceiling remains a hard upper bound. Canvas labels use sRGB textures without scene tone mapping; buildings use daylight and filmic tone mapping.

A short synthetic 10,000-place city sample on this Mac measured about 17 ms p95 frame intervals, with 22 draw calls in overview and 43 after focusing the last place (25 detailed buildings). Moving that place retained renderer generation and bounded graphics resources, while rebuilding the scene in about 34 ms. These are short rendering samples, not sustained inference throughput or a cross-device performance guarantee. Structural scene updates still rebuild batches.

## Local assistant grammar compatibility

Structured assistant requests project their JSON Schema into modern tuple syntax before transport. This avoids an observed XGrammar crash on draft-7 array-valued `items`. The transport projection also omits `propertyNames`, which the observed guidance backend rejects. Original Zod parsing, record-key restrictions, graph validation, model eligibility and kernel admission still run after generation; the projection is never used as an admission validator. Literal data under `const`, `default` and examples is preserved. Servers without structured-output support receive a fallback request with the same explicit output-token cap and truncated replies are rejected.

The initial adaptation exposed the tuple compiler crash during an isolated model check. The server restarted automatically and reloaded the model; no organizational mutation was committed by the failed request. Both complete assistant and construction grammars then compiled successfully in an isolated process using the server's installed XGrammar library. Live recovery and conversational edit evidence are recorded in the experience audit. This is compatibility work for a demonstrated server limitation, not a relaxation of institutional validation.

## Distinct people and furnished workplaces

The **Field courier** and **Garden guide** are selectable in the crew gallery, agent appearance, and **Guided walk**. The courier walks with a specimen case held in both hands and keeps holding it on arrival. The garden guide walks the same route and gives one wayfinding gesture at the destination. Automatic crew assignments still use the original three roles.

The two new costumes and actions are editable in `art/luma/route-crew.blend`. Rebuild their GLBs with `blender --background --python art/luma/build-route-crew.py`. The crew gallery uses the embedded actions for its previews.


`public/character-assets` bundles the LUMA field technician, studio operator, review facilitator, field courier, and garden guide. Their shared authored rig supports idle, work, review, acknowledge, walk, and operate motions. Automatic selection is stable by agent identity. Saved Quaternius character IDs resolve to LUMA equivalents at render time. The retired GLBs are out of the package. Historical snapshots retain their original appearance settings.

Worlds shares LUMA geometry and materials across bounded visible detail and retains independent skeletons and motion state per character. Its workstations use the same kit as the indoor room catalog. Authoring sources and export scripts are under `art/luma/`. Tests verify bundled dependencies, backward-compatible IDs, rig motion, independent poses, and observed scene changes.
