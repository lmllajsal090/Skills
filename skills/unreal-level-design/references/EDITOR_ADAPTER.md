# Editor adapter and observed API patterns

This is not a new MCP transport. First use the user's connected capabilities. The examples below summarize patterns that were used successfully in one UE 5.8.4 repair; discover available equivalents rather than depending on tool names or paths. The script snippets are illustrative, not a cross-version executable integration.

## Capability discovery

1. Search the active tools for project/engine status, world and actor queries, asset/material inspection, editor mutation, screenshot, collision and save.
2. A bridge with read-only status plus a game-thread Editor Python executor is enough for much of the workflow. Other bridges may expose direct actor queries/placements: prefer the narrowest adequate existing operation.
3. Verify exact world, actor count, dirty packages and call schemas. If the bridge is offline, do not claim live inspection. Read user-provided exports, prepare a plan or restore a permitted connection when appropriate; never mutate a guessed project via a different connection.
4. Editor-only actions must run on the appropriate editor thread. Discover methods through the tool schema, official UE Python API documentation, or read-only introspection/version checks. Do not infer support from another author's README.

## Previously observed read-only patterns (UE 5.8.4)

Examples are shown as Python in Unreal; output destination must be user-authorized. The original repair used the following core pattern:

~~~python
import unreal

editor = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = editor.get_editor_world()
print(world.get_path_name(), len(actors.get_all_level_actors()))
print([p.get_path_name()
       for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()])

for actor in actors.get_all_level_actors():
    center, extent = actor.get_actor_bounds(False)
    loc = actor.get_actor_location()
    rotation = actor.get_actor_rotation()   # read roll/pitch/yaw by name
    scale = actor.get_actor_scale3d()
    # Export actor ID/path, label, folder, class, transform and bounds.
    # Query each relevant component, not just the actor class.
    component = actor.get_component_by_class(unreal.StaticMeshComponent)
    if component:
        mesh = component.get_editor_property("static_mesh")
        # mesh.get_path_name() if mesh is present
~~~

The previous inventory exported one StaticMeshComponent per actor, not all components or instanced transforms. For V0.1, that limitation must stay visible; extend to all relevant components only after validating the corresponding API.

The actual repair also read `intensity` and `mobility` on a light component. Full material slot/effective parameter extraction, asset dependency graph and comprehensive light property export were **not exercised in that case**. For those operations, discover material/component and light API support; use the existing Unreal UI as a fallback and mark unreadable values. Do not assume material parameter APIs are uniform between base materials, instances, layers, or engine versions.

## Safe mutation patterns

- For repeating identical modules, the previous repair used the editor actor subsystem's `duplicate_actor(source, world, offset)`, then explicit human-readable actor labels and folder placement. This retained the donor's configuration. Discover the current signature and return value first. Check new ID, expected position, scale, asset and effective properties.
- For a copied group's rotation analysis, source and destination positions were compared against the intended rigid translation/yaw transform. The orientation was compared using quaternions, not Euler string equality. The fix used named parameters (`unreal.Rotator(roll=..., pitch=..., yaw=...)`) and `set_actor_rotation(..., False)`; it preserved translation and signed scale.
- The original run used scoped editor transactions and an independent saved-map backup. Use a project-appropriate transaction and package-aware backup. Transactions alone do not establish rollback of an entire multi-package operation.

A large count of errors is not authorization to rotate all actors. Match uniquely by IDs or verified correspondence, classify expected orientation, include only identified defects, and validate changes.

## Collision and visualization

A simplified/complex UE line trace through editor world provided independent collision evidence in the original repair. Introspect the live API first. In that version, the helper initially attempted `SystemLibrary.break_hit_result`; that was unavailable. It instead inspected `HitResult.to_tuple()` and its returned fields. Do not blindly copy tuple indices across versions. Confirm sample result semantics (blocking hit, start penetration, hit location, actor) via doc/help and a known hit.

A screenshot request is asynchronous. The prior run set the editor viewport camera with an explicit named-axis rotation and used `AutomationLibrary.take_high_res_screenshot`. The result file appeared after the editor rendered; immediate file checks could fail. Wait for a fresh, nonempty file or use an authorized visible-editor screenshot, then inspect the image. A request object is not an image. Do not rely on process names or assume a screenshot was captured at the intended camera.

## Save

When the target is an already-saved ordinary current level, the previous editor returned True from `LevelEditorSubsystem.save_current_level()` and both dirty-map and dirty-content lists became empty. Other level types can involve external actor or additional packages. Query the current map and dirty package scope before/after; never use Save All to hide uncertainty. A reload, PIE or network test is separate.

## Snapshot format for the offline helper

The helper accepts a JSON actor list or an object containing an "actors" list:

~~~json
{
  "world": "/Game/Example/Map.Map",
  "actors": [
    {
      "id": "actor-stable-id",
      "label": "Floor_A",
      "class": "StaticMeshActor",
      "loc": [100, 0, 0],
      "rot": [0, 0, 90],
      "scale": [1, 1, 1],
      "mesh": "/Game/Example/Floor.Floor",
      "folder": "Environment"
    }
  ]
}
~~~

The angle convention is **[roll, pitch, yaw] in degrees**. ID/object path is preferred; label can be used only if unique and clearly acknowledged. See the helper README for comparison limitations. Unknown fields are not evidence of equality; when a richer snapshot includes material/light fields, validate them separately. The original case inventories used unique labels; new exports should include stable actor IDs.
