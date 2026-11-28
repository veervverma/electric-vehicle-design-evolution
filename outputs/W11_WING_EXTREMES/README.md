# W11 wing extremes — geometry only

No aerodynamic simulations were run for this work. No downforce, drag, coefficient, lap-time, or performance result is assigned to these variants.

## Files
- W11_BASELINE.glb — original supplied W11, regrouped into named body/front-wing/rear-wing meshes; unchanged geometry and textures.
- W11_NO_WINGS.glb — front and rear wing assemblies removed, including endplates and selected dedicated mounting/DRS hardware. The original nose/body, tyres, suspension, floor, diffuser, cockpit and steering assembly remain unchanged.
- W11_DOUBLE_AREA.glb — front/rear wing assemblies stretched 2× in the longitudinal direction, with span and height unchanged. Thus horizontal projected area doubles; this is NOT 2× all linear dimensions (which would imply 4× planform area). Front wing grows forward from its trailing envelope; rear wing grows aft from its leading envelope. Textures move with the edited geometry. Longitudinal stretching also changes section proportions and apparent incidence; this is deliberately an extreme geometry concept, not a profile-preserving or optimized wing redesign.
- GEOMETRY_AUDIT.json — exact source hash, selected component bounds/materials, retained/removed triangle counts, unchanged-body vertex check and wing dimension checks.

Editable groups: body, front wing, rear wing (when present). No aerodynamic measurements or existing simulation fields are attached to these files. Baseline, no-wing and doubled-area variants share their original coordinate system for aligned comparison.

## Viewing/editing
Open GLB in a compatible 3D viewer or import into a 3D editor such as Blender. The browser comparison page supplies orbit, camera presets, wing highlighting, optional original-wing wireframe overlay, and model downloads.

## Not print-ready or engineering CAD
Source is a textured rendering mesh, with metre-scale coordinates. These are not watertight CAD solids, print-certified meshes or an 8-inch print export. Printing would need separate repair, strength/clearance checks and scaling. Enlarged geometry changes overall car length. Wing/body interface clearances have not been certified.

## Provenance
Original model: Kevin Love SketchFab / Tyler_Kevin, https://sketchfab.com/3d-models/mercedec-f1-2020-0d97207d829441ba95952598f84e8d63 . License CC BY 4.0. Changes: position-welded component classification for selection, node regrouping, removal of selected wing geometry or longitudinal wing stretch. Original UVs and embedded textures retained. Body vertices are unchanged.

## MEGA extension — 9× wing planform area
W11_MEGA_9X_AREA.glb: both original wing assemblies now have 3× chord and 3× span, with unchanged height. The same selected wing/endplate/hardware components are transformed. Front assembly grows forward and outboard; rear assembly grows aft and outboard. The earlier no-wing and 2×-area files are retained unchanged. Body/floor/tyre/suspension positions remain unchanged.

This is deliberately an exaggerated comparison shape, not a legal racing design, structurally engineered wing, or guaranteed downforce increase. Wide wings extend well outside the tyres. Clearance, mounting strength and manufacturability are not certified. No simulations have been run, and no existing airflow fields have been attached to this model.

Two visual front-wing mounting extensions bridge the forward-grown mega assembly to the unchanged nose. They are additional geometry, not modifications to the original body. They have not been structurally engineered or certified for manufacture.

## Half-MEGA front wing — rear unchanged
W11_MEGA_HALF_FRONT.glb: front wing horizontal planform area is exactly half the MEGA_9X_AREA version, or 4.5× baseline. Front span and chord are each scaled by1/√2 relative to MEGA (3/√2≈2.1213 times baseline); height is unchanged. Rear wing remains at3× baseline chord and span (9× area). Body/floor/tyre/suspension geometry is unchanged. Front visual mounting extensions are shortened/repositioned to meet the smaller wing. Earlier variants are retained unchanged. No aerodynamic simulations or force calculations have been run.
