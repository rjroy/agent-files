---
name: unreal-environment
description: Plan, build, dress, light, and review environments in Unreal Engine (UE, UE5). Use for level planning, world building, scene composition, and in-engine look development that holds up from the player camera. Not for standalone Blender modeling or rendering.
---

# Unreal environment

Make the place work and look right in Unreal. Start with the world the player will see and move through, not a Blender scene to import. Use [asset-workflow](../asset-workflow/SKILL.md) for project direction, protected work, and any reviews the user has reserved. This skill does not grant permission to edit.

## Start in the actual project

- **Planning only:** inspect available project evidence and propose routes, sightlines, a look direction, and what to test in Unreal. Do not edit the map. **Critique:** inspect the existing world and report where the experience works or breaks without changing it. **Playable environment:** when authorized, author and verify the editable Unreal world. A standalone prop request does not authorize level edits; use the asset workflow for the prop.
- Confirm the actual engine version, target map or world, how it is saved or generated, and how the project runs it. Inspect the existing scene, player pawn and camera, relevant build or play states, and the available editor access. Work in the editor or use project-compatible native automation when it makes a repeatable edit or check easier. Do not assume a plugin, renderer, or editor API is available. Lack of authorized editor or runtime access is not permission to install or reconfigure Unreal or bypass access limits. If access is blocked, use the authorized checks still available, say what could not be authored, and label unchecked work as unverified. Do not recreate the world in Blender.

## Block, play, and find the look

1. **Shape the whole route before detailing.** Read the existing layout or block it out in Unreal with existing assets and simple proxies. Walk it at gameplay scale with the intended camera and movement. Check clearances, traversal, reveals, landmarks, and critical sightlines from entrances, exits, and reverse approaches. Judge the playable view, not just the top-down plan or a flattering editor camera.
2. **Make one representative stretch look convincing early.** Pick the focal point and decide what should recede. Stage a meaningful transition, such as a low, quiet approach that opens on a bright landmark. Adjust framing, silhouette, light and shadow, color, and material response together. Check key motion at gameplay speed: a door opening, a reveal as the player rounds a corner, or moving effects that might hide the route. Check exposure through the transition and reflections from the actual camera before carrying the look across the map.

   - If a signature effect shapes the composition, prototype it on simple forms in Unreal before committing to the final mesh. Try a material instance for a surface response or animated pattern. Use geometry where the actual outline or collision matters, Niagara for free particles if supported, and the project's Blueprint or gameplay state for motion that responds to the player.
   - Test reflections on the project's actual render path before building scenery to compensate. If the shot depends on an off-screen subject, check that it stays visible in the reflection as the player moves; a screen-space method cannot reliably show it. Adjust the staging or use a supported local option rather than changing project-wide settings by default.

3. **Iterate where the problem lives.** An unreadable entrance might need a clearer approach, less competing light, or quieter dressing, not a remodeled doorway. Fix a bad pivot, broken silhouette, or genuinely missing form at the asset source. Reuse the kit first; when a new model is needed, follow the asset workflow to select, inspect, and record the exact concept and honor any reserved review before building it. Use Blender for asset construction or repair when needed, not for composing or lighting the Unreal world.

## Keep the world editable

Keep layout and look editable in Unreal, independently of mesh reimports. Use the project's existing conventions: for example, a Level Instance for a repeated authored assembly, material instances for finish and color, and separate actors for light, atmosphere, or keyed motion. Expose routine art controls such as intensity or speed as material instance parameters or editable actor properties so they can be tuned in-editor without regenerating the level or recompiling logic. Choose only what serves the scene. Preserve legacy maps and generated-world workflows: locate the maintained source and the intended place for overrides. Do not flatten the scene into an import, put lasting edits in disposable generated output, or destructively rebake a world to apply a local art change.

When reimport is in scope, target the intended asset and check a representative placed instance before and after. Confirm relevant transforms, material overrides, and attachments survive, and that changed scale, pivots, slots, or collision do not break the scene.

## Verify where it plays

Reopen the saved world and inspect the edited area. For authorized runtime verification, play the relevant routes and states with the intended camera and capture actual runtime views or motion, including any angle or transition likely to fail. Inspect the captures and correct in-scope defects; a saved map, a source preview, or an attractive editor shot is not proof of the playable result. Report what was checked and what was blocked. Use real budgets when known, and distinguish measured performance from work not measured or without a defined target.
