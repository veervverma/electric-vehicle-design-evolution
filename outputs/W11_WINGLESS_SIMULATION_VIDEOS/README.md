# Wingless W11 — saved 2D flow simulations

## Model and scope
The simulations use **W11_NO_WINGS.glb**, not the baseline car and not any enlarged-wing version. New side and top obstacle masks are rasterized directly from the wingless model's exterior triangles. No previous model's flow field is reused.

These are external, low-Mach, reduced-Reynolds-number **2D projection studies**, not validated full-scale 3D aerodynamic predictions. Projected components overlap and may seal physical passages. They do not resolve real internal cooling ducts or the entire 3D floor underside. No downforce or drag result is asserted. The top-view lower boundary is a numerical domain boundary, not a physical road.

## Videos
- W11_NO_WINGS_SIDE_FLOW.mp4 — wingless side projection, speed field and computed vorticity, with dense velocity-advected tracer overlays.
- W11_NO_WINGS_TOP_FLOW.mp4 — wingless top projection, speed field and computed vorticity, with dense velocity-advected tracer overlays.

Videos are H.264 / YUV420 MP4, 1600×1200, 24fps. Each shows 481 numerical snapshots spanning 19,200 lattice steps. The 20-second playback duration is a visualization choice, **not full-scale physical time**. The numerical flow age is shown in car-length flow times.

There are 30,000 configured tracers for each projection. Tracers are seeded throughout selected fluid regions, not all introduced at the front of the car. They follow a midpoint advection approximation using saved computed velocities. Segment samples reject crossings of solid-adjacent cells. Tracer density is not physical air density and does not refine the fluid mesh. Vortices are not manually injected. Vorticity color limits are clipped at ±12 in omega*L/U to emphasize rotation; the underlying field is not altered.

## Numerical settings
- Same D2Q9 TRT lattice-Boltzmann worker used by the live colored 2D lab.
- Grid:480×144; domain15m×4.5m in source geometry coordinates; spacing0.03125m.
- Re=1000 based on the wingless projected car length; lattice inlet speed0.03.
- nu=U*L_cells/Re; TRT relaxation parameter product3/16.
- No-slip obstacle bounce-back. Domain boundaries follow the unchanged archived worker (inlet/far rows freestream, outlet extrapolation). No moving tyre surface or ground-speed boundary model is added.
- Uniform impulsive startup. Initial compressibility transients are retained and visible in the density-variation statistic. Allow several flow times for wake development. Final flow development is not proof of convergence.
- Numerical stability and finite-value checks are not grid independence, force accuracy, experimental validation, or full-scale Reynolds similarity. Only one fluid resolution was run for these recordings.

## Other deliverables
SIDE_GEOMETRY.json / TOP_GEOMETRY.json identify the exact source GLB SHA-256 and solid cells. SIDE_RUN_STATS.json / TOP_RUN_STATS.json contain every frame's numerical diagnostics. RUN_MANIFEST.json contains final run metadata and video checks. SIDE_PREVIEW.png / TOP_PREVIEW.png are final recorded frames.

Reproducible scripts are stored under work/wingless-video in the repository. Large intermediate velocity/density snapshots are scratch data and are not part of the published download package. Regenerate them by rerunning the solver script with the supplied geometry files.

Original visual model attribution: Kevin Love SketchFab / Tyler_Kevin, CC BY4.0, https://sketchfab.com/3d-models/mercedec-f1-2020-0d97207d829441ba95952598f84e8d63 . Wing removal is documented in outputs/W11_WING_EXTREMES.

Final snapshots are also saved as SIDE_FINAL_FIELD.npz and TOP_FINAL_FIELD.npz (ux/uy/rho in lattice units, solid mask and grid metadata). These are inspectable numerical fields, not calibrated full-scale velocity or force predictions. The worker’s generic wake diagnostic window is side-view oriented; its raw top-view diagnostic values should not be interpreted as a calibrated top-wake measurement.
