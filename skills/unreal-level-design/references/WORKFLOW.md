# Standard workflow / UE 地编标准工作流 (V0.1)

This document applies to existing fictional Unreal levels and new modular layouts. The agent adapts the stages to the requested scope instead of forcing all tasks to use every operation.

## 0. Brief and decision boundary

Inputs: target project, exact level package, user description/reference, scope, constraints, available asset library, expected result, permission to edit/save. Ask only when a consequential ambiguity cannot be resolved by inspection. Use [the brief template](BRIEF_TEMPLATE.md) if the task warrants it.

Modes:

| Mode | Default behavior | Output |
|---|---|---|
| Diagnose only | Read editor/world and collect evidence; no edits, no save | Suspected causes, evidence, proposed fixes |
| Design/plan | Inspect assets and constraints; produce plan without changing the target | Spatial plan and placement specification |
| Repair existing level | Preserve layout and shared assets; patch measured defects | Changed map, scope diff and validation report |
| Build/dress | Agree blockout and style; reuse authorized assets, iterate preview | Scoped new layout or dressed region |

## 1. Environment and baseline

| Inputs | Actions | Exit criteria |
|---|---|---|
| Target package, user scope, editor access | Discover actual editor connection, engine version, editor world, PIE state, dirty map/content packages, package ownership (including World Partition/OFPA/level instances). Inspect project instructions where available. | Exact target verified; loaded scope stated; no ambiguous unsaved user change. |
| Authorization to write | Select recoverable baseline: version-control revision or independently recorded backup of every package that the operation might affect; for a non-partitioned map a copy of the saved map can be appropriate. If external actors, data layers, level instances or shared assets are involved, include required packages or work on a true isolated duplicate. | Backup exists and can be found; baseline inventory and scope captured. |

Never assume a single map file is a complete rollback for every level type. Avoid loading another map while the currently opened map has unsaved changes. Backups are not authority to modify unrelated assets.

## 2. Asset identification and parameter catalog

Prefer actual editor queries over name heuristics; read only the fields relevant to the job. Limit broad queries by folder, level, selection or asset path. Track partial coverage.

### Per actor / placed instance

- Stable actor object path/ID (label for display only; duplicate labels are common); owning level, folder, attachment parent, class.
- World transform: position in UE units, rotation in explicit roll/pitch/yaw order or quaternion, signed scale. Distinguish component-local transforms from actor-world transforms.
- World bounds center and extents; bounds are conservative estimates, not surface shape.
- Mesh asset path and component path. For grouped/instanced components record instance counts and whether per-instance transforms were inspected; do not treat a whole group as one solid floor.
- Effective material assigned to each relevant slot, slot names/indices, instance overrides, material asset/class and parent where readable.
- Collision enabled/profile and mesh collision behavior if needed; inspect actual traces in addition to configuration.

### Per relevant material/resource

- Use installed asset registry, material editor or version-supported API to identify mesh, material/material instance, parent, texture and parameter dependencies.
- Read scalar/vector/texture parameter names and their effective/overridden values when exposed. Separate inherited defaults from overrides; unknown is not zero. Avoid attempting to reconstruct shader graphs from screenshots.
- Save only a small catalog of actually used candidates. Record asset provenance/licensing only as needed. Do not publish raw licensed assets or private project dumps.

### Per relevant light

- Type, transform, intensity **and unit**, color/temperature, mobility, attenuation radius, shadow settings, spot cone or relevant type-specific parameters, IES if present. Mark fields not exposed.
- Record sky/exposure/post-process context: a light value without the surrounding rendering setup cannot guarantee visual parity.
- When matching an existing area, a direct duplicate of the original light instance is often more faithful than copying a subset of properties. Recheck orientation and overlap after placement.

Outputs: source inventory, candidate kit/room catalog, read/unknown parameter table, initial visual evidence. Acceptance: assets and donor instances resolved by actual IDs; all measurements used by the plan traceable. Do not claim material parameters were read where only mesh names were inspected.

## 3. Reference image analysis / interpret style

Inputs: reference image(s), description, current map views, project intent.
Extract: scene silhouette, architectural vocabulary, room adjacency, openings, floor elevation changes, palette, roughness/emissive cues, key light direction and approximate contrast. Separate explicit user requirements, visible facts, and artistic inferences. One image does not establish absolute sizes, unseen interiors, material parameters, exact lighting values or collisions.

Outputs: compact reference/style brief with a diagram or annotated region list as appropriate; approximate measurements must be marked as assumptions. When a supplied reference depicts an existing proprietary game, use broad style and original layouts rather than copying its exact map/assets. If task is simply a repair, preserve the existing donor style instead of introducing a new mood.

Acceptance: user intent and preserved regions clear, candidates match the reference or existing area, uncertainty is explicit.

## 4. Plan the map

Use a layered representation rather than trusting a top-down screenshot alone:
- **Blockout:** spaces, adjacency, relative heights, connections, clearance and player-scale (fictional game constraints).
- **Kit:** real donor modules, pivots, orientations, signed scales, repeated pitch; mesh local bounds are not proof of the visible surface.
- **Dressing/lighting:** materials, repeated fixtures, decorative geometry, light instances and transitions.
- **Repair overlay:** suspected gaps, actual defects, allowed edits, protected regions.

Distinguish defect class:
1. Missing geometry/instance; actual discontinuity confirmed.
2. Present geometry with bad world transform (axis mixup, upside down, nonuniform/negative scale or wrong pivot).
3. Visibility-only defect (hidden layers, material/transparency, lighting, occlusion, unloaded streaming region).
4. Collision-only defect (no blocking surface, incorrect profile, trigger vs solid).
5. Intentional opening, doorway, seam, window, decal, or gameplay space. Do not patch it merely because the bounds plot is empty.

Plan each operation with the target/donor IDs, operation kind (inspect/duplicate/rotate/place etc.), expected transform or offset, reason, unchanged inputs, preconditions and verification tests. If creating a new layout, establish the scale and a small representative section before committing dense dressing. If a deterministic clone correspondence exists, distinguish the change that was planned (such as translation/yaw) from erroneous roll/pitch. Do not flatten legitimately tilted geometry.

Outputs: a scoped change plan and expected diff (what can change, what must not), background assumptions and validation plan.
Acceptance: each patch has a measured or user-approved reason and a testable output.

## 5. Execution and authority

| Decision/operation | AI judgment | Deterministic tool | User confirmation |
|---|---|---|---|
| Interpret style; choose among equivalent existing modules | Yes, explain relevant assumptions | Can return candidates, not choose taste | If changes intended design significantly |
| Inventory and parameter read | Choose scope | Exact read/query/diff | Unnecessary for normal read |
| Repeated transform math, duplicate donor, additive local repair | Decide plan within authorized scope | Named axes or quaternions; exact IDs; transaction and postcondition | Not for routine reversible changes already authorized |
| Remove, replace or relocate existing geometry; edit shared assets | Explain impact | Run only after authorization | Yes, unless explicitly included in request |
| Change game rules, gameplay code/Blueprint, global lighting/streaming/navigation config | Out of scope by default | Only approved targeted work | Yes |
| Load another level with unsaved changes, rebuild expensive lighting/nav/world data, destructive or external operation | Explain impact and alternatives | Scoped only | Yes when not already authorized |
| Map save | Read current dirty-package delta; confirm target | Scoped save and post-save verification | Follow user's save permission; do not Save All |

Before mutation, check target, donor and actual preconditions. Keep a unique repair folder or clear labels if appropriate, but never resolve an actor by an ambiguous label. Apply in small meaningful batches; check return values and exact modified IDs; save an operation manifest. Prefer duplicating a placed donor rather than spawning a default actor and guessing overrides. Preserve attachment semantics and local/world coordinate conventions.

For a transformation of a whole group, use the intended world-space mapping applied once. Do not transform attached children twice. Explicitly set or convert rotation axes; don't trust positional constructor arguments or compare Euler text alone. Equivalent rotations can have different Euler representations. Quaternion angular difference is an appropriate diagnostic (absolute normalized quaternion dot, clamped before acos). Negative/nonuniform scale and attachments require extra care because composed transforms may not preserve an exact simple rotation/scale decomposition.

If a tool fails mid-batch, **rescan state first**; replay only operations proven not applied. Do not blindly rerun a duplicated name or offset. Avoid editing on-disk binary UE packages directly while loaded in editor.

Outputs: ordered mutation manifest, actual successes/failures, new/changed IDs, no unapproved side effects. Acceptance: state diff conforms to planned change; no lost objects or moved/scaled protected instances.

## 6. Validation and iteration

Use independent layers of evidence.

| Validation layer | Check | Acceptance example |
|---|---|---|
| Structural | Before/after ID comparison; invariants for unrelated actors, transforms, assets, intended counts; dirty packages | Only approved changes; no accidental deletion/duplicate/scale change |
| Spatial | Top-down plan + elevation/section views for affected region; sample floor and roof using relevant trace channels/types; check continuity at seams and multiple lateral offsets | No unexplained geometric void in target region; intentional openings preserved |
| Collision | Separate no hit, start penetration, obstructed surface, expected pass; use simple/complex query as relevant; horizontal sweeps or traces for actual intended paths | Discontinuity eliminated within tested region; report warnings/uncertainty |
| Visual | Actual editor view at multiple viewpoints (player-height, seam, overview); verify geometry, material matching, silhouettes, lighting and collision debug overlays if needed | Reviewed screenshots of relevant regions, no obvious newly visible defects |
| Runtime | When explicitly required/available, separate PIE run, navigation and performance checks in project-appropriate conditions | Report actual run result, not inferred from static evidence |
| Persistence | Save only exact authorized package(s), confirm returns and dirty state; reload if required and safe | Verified save, no other unintended dirty packages |

A ray that hits the sample start is not an automatically confirmed floor; it may start inside a frame or other collider. Log the hit actor and initial penetration flag and move/retest or classify it. A ray that misses can be due to the wrong channel, collision settings or absent geometry. A centerline trace is useful but not a capsule movement test. A visible screenshot cannot prove navmesh or PIE behavior. If an issue persists, use the evidence to revise the smallest candidate and retest; maintain separate validation statuses for every claim.

## 7. Save and handoff

Deliver:
1. What was actually changed, including map/package and counts, reason and assumptions.
2. Before/after images or links when captured and rights permit; a machine-readable diff where useful.
3. Structural, collision, visual and runtime verification statuses separately.
4. Backup location, how to roll back safely (close/unload editor level as appropriate; use the correct package set or revision).
5. Known gaps; what wasn't touched (source code, shared assets etc.); next improvement only if useful.

Do not call completion if an explicitly required acceptance condition failed. If an environment or authorization blocker prevents completion, state the blocker and preserve the verified work.
