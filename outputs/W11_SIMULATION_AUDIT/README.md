# W11 video and simulation audit

## Outcome
All **six saved MP4s** decode completely and match their recorded hashes. Their source-model hashes also match their geometry records. The existing videos and numerical fields were **not modified or rerun**: no video corruption or wrong-model recording was found.

This is a software, recording-integrity and limited numerical-consistency audit. **It is not experimental validation, 3D CFD validation, or verification of downforce/drag predictions.**

## Recording checks
- H.264, 1600 × 1200, 24 fps, 481 decoded frames per video (approximately 20.04 seconds).
- All 2,405 unique stored field snapshots checked; one wingless side history is intentionally reused between releases.
- Finite fields and zero recorded velocities inside masked solid cells.
- Per-frame Mach-number and density-deviation diagnostics reconstructed from the fields agree with their stored records within 0.000001.
- Published snapshots remain within the existing numerical guards: lattice Mach number ≤ 0.3 and density deviation ≤ 0.15. These guards are not evidence of physical accuracy.
- Four sampled moments per video (0, 5, 10, 19.9 playback seconds) visually inspected. See CONTACT_1.png through CONTACT_6.png; their order matches VIDEO_AUDIT.json.
- Startup uniform flow is an impulsive-start condition, not a missing-flow error.

Detailed results: [VIDEO_AUDIT.json](VIDEO_AUDIT.json) and [SETUP_AUDIT.json](SETUP_AUDIT.json). The latter independently checks matched-pair parameters and every recorded frame age, final-field hashes, and the unchanged recorded fluid-worker hash.

## Corrections made
| Area | Correction |
|---|---|
| Comparison videos | Added load/error and duration checks, linked seeking and drift correction; playback failures are now visible. Pair playback is approximately aligned, not frame-locked. |
| Live wing controls | Iframe reloads now restore current wing angle and inversion settings, rather than leaving controls out of sync with the generic-wing view. |
| Live geometry switching | While a selected geometry loads, the canvas displays a loading state rather than the previous silhouette under the newly selected label. |
| 3D/live view switching | Model-ready events no longer unexpectedly change the hidden 3D mode while a 2D view is selected. |
| Archived 3D particle paths | Interpolation follows original path segments without cutting corners between resampled points. Depth testing hides paths behind bodywork; this does not repair or validate the underlying archived flow field. |
| Labels and interpretation | Archived external paths are explicitly marked unverified; display speed and particle timing are distinguished from physical flow time. Generic-wing time labels use reference length instead of car length. |
| Decorative particles | Freestream dots are identified as decorative and off by default. Hidden dots no longer incur the 124,000-point update loop; belt and fan motion are preserved. |

The fluid worker (`docs/side-flow-worker.js`), masks, model meshes and saved simulation fields are unchanged by this audit.

## Functional testing
- JavaScript syntax checks on changed scripts.
- Automated isolated tests for linked play/seek/drift correction, pause/reset and media errors.
- Automated original-segment path-interpolation test, including a sharp corner.
- Local browser checks: paired video playback; generic-wing angle/inversion controls; original-model 3D loading, mode switching and visible disclaimers. The inspected local 3D page reported no console errors.
- The media checks decode every frame; visual inspection is sampled, not an assertion that every pixel of every frame is correct.

## Important remaining limitations
1. Recorded side and top views are **2D projected-obstacle studies**, not a 3D solution around the car. They cannot resolve through-chassis cooling, true underfloor passage flow or reliable whole-car downforce.
2. Matched comparison side views use Re = 1,000 on a 480 × 144 grid in a 15 m × 4.5 m model-coordinate domain. The matched top pair uses Re = 400 on a 480 × 192 grid in a 24 m × 9.6 m model-coordinate domain. The original standalone wingless top recording uses a different setup; use the two wingless files supplied on the matched comparison page when comparing against the mega car.
3. Within each matched comparison pair, reference length, viscosity, grid/domain and recorded flow age are held consistent. Side and top results are not the same physical case and should not be combined as independent force measurements.
4. Failed Re = 1,000 top attempts remain excluded; reducing Reynolds number improves numerical stability but changes the physics. The published reduced-Re results do not represent a full-scale W11 at racing speed.
5. Playback seconds, solver iterations and illustrative particle motion are different quantities. They are not interchangeable with elapsed full-scale seconds.
6. Grid/domain independence, turbulence-model validation and wind-tunnel correlation have not been established. A visually plausible wake is not proof of quantitative accuracy.
7. The archived 3D paths remain **unverified**. Better interpolation, occlusion and labeling do not turn them into validated transient CFD. The source asset does not define internal ducts/radiators.

## Where to view
- [Matched mega / wingless comparison](https://veervverma.github.io/electric-vehicle-design-evolution/mega-comparison-videos.html)
- [Live 2D flow journey](https://veervverma.github.io/electric-vehicle-design-evolution/flow-journey.html)
- [W11 aerodynamic lab](https://veervverma.github.io/electric-vehicle-design-evolution/wind-tunnel.html)

Audit helpers are retained under `work/simulation-audit/`. The audit depends on the original retained field archives in `work/`; those archives are not duplicated in this report.
