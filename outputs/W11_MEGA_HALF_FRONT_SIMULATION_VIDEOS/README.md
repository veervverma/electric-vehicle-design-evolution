# Matched wingless / half-front MEGA recordings

Target model: W11_MEGA_HALF_FRONT.glb (front planform4.5× baseline, rear9×). All exterior wing meshes and added visual mounting extensions are included in the new projections; they are not accidentally omitted by reading only the first body mesh. Geometry files record exact model hashes.

## Four videos
W11_MEGA_SIDE_FLOW.mp4 / W11_MEGA_TOP_FLOW.mp4: requested new-model simulations.
W11_WINGLESS_SIDE_FLOW.mp4 / W11_WINGLESS_TOP_FLOW.mp4: matched controls, with identical color scales and framing within each pair.

Upper panel speed/inlet ratio, palette clipped at1.5; lower panel vorticity omega*Lref/U, clipped at±12. Both display30,000 configured seeded tracers (not all visible, not all front-origin). Same random seed, visual density, advection, 1600×1200 H.264 MP4,24fps,481 snapshots and approximately20.04s playback. Playback seconds do not denote full-scale physical time.

## Matched numerical settings
Same unchanged D2Q9 TRT worker and U=.03 lattice units. Reference Re1000 for the side pair; Re400 for the top pair. A FIXED wingless reference length is used for both geometries in each pair. This prevents changes in model overall length from silently changing viscosity. Re based on the mega model’s own overall length would differ.

Side (Re1000):480×144,15×4.5m domain, dx=.03125m, x[-5,10],19,200 steps,stride40. The earlier wingless-side field is reused because its solver/grid/reference are identical; it is rerendered with the same expanded framing as MEGA. No wingless-side flow is invented or interpolated from another shape.

Top (Re400):480×192,24×9.6m domain, dx=.05m, x[-7,17], lateral-coordinate shift4.8m,12,000 steps,stride25. Both models are newly simulated in this domain. The old4.5m-wide domain would be almost filled by the4.24m-wide front wing; retaining it would introduce severe domain blockage. These new top controls are the appropriate comparison—not the earlier wingless top video. Side and top recordings share equal reference flow age per frame but are independent2D calculations. Grid and physical domain differ between side and top; compare within each pair.

Exterior triangles are projected into2D obstacles. Depth-overlap may seal physical passages; this is not a faithful3D underfloor or internal cooling domain. No moving tyres or calibrated moving-road boundary is added. Top/bottom rows are prescribed freestream boundaries of the unchanged worker; the top-view bottom row is not a physical road. Finite-domain effects, coarse wing-section resolution and startup transients remain. No grid/domain independence, force convergence or experimental validation has been established. No downforce/drag result or proportional performance gain is asserted. Vortices come from the computed field, not manually added vortex objects.

Run statistics, masks, final fields and comparison manifest are retained. The worker’s generic wake diagnostic window is side-oriented; raw top-view wake summaries are not calibrated top-wake measurements. Video decoding and numerical guard checks are functional checks, not physical validation.

Reproduction scripts: work/mega-comparison. Large time-dependent intermediate fields remain scratch data; final fields are published in compressed NPZ with lattice velocities/density and geometry metadata.

Source model attribution: Kevin Love SketchFab / Tyler_Kevin ·CC BY4.0. https://sketchfab.com/3d-models/mercedec-f1-2020-0d97207d829441ba95952598f84e8d63 .

The first widened-domain top runs at Re1000 exceeded numerical guards and were rejected, not used for videos. Both top geometries were restarted at Re400; see REJECTED_ATTEMPTS.json. This change is not hidden or presented as a full-scale Reynolds match.
