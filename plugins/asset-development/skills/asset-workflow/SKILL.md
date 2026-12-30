---
name: asset-workflow
description: Route playable levels and environments to the target engine first, models and assemblies to Blender, and illustrations to 2D workflows. Coordinate authorized production, review and verification.
---

# Asset workflow

These skills require the agent to check its own work, not hand quality assurance to the user. The agent owns the brief, execution, technical and visual inspection, corrections, verification, and handoff. The user sets direction and decides what they reserve for review. Loading a skill alone does not authorize asset creation.

## Direction, visual checkpoints, and execution

Consult `<project-root>/docs/asset-direction.md` when present; it may link to a project-specific guide. Direction is not approval for an individual asset. If absent, rely on the user brief and authorized references. Ask only for missing decisions that block the next authorized step; do not require a context file.

**Default for delegated production:** A request for a finished result authorizes choosing, creating, or editing useful in-scope imagery, including intermediate reference images for a requested model, within authorized resource, provider, and privacy limits. Choose, check, and correct the art, then integrate and verify it when needed for the requested working result. For standalone production, deliver the checked asset without inferring integration. Delegated judgment is not user acceptance of an unseen result.

**When to pause:** Visual sign-off is opt-in. Honor requested reviews and other decisions the user reserves, including decisions they make as a participant in guided Music Engine, Story Engine, and Judgment Engine work. Show the exact inspected version at the requested stage. Ask about material uncertainty the brief and project direction cannot resolve or when you reach a separate permission boundary. Critique or concept-only work does not authorize downstream production or integration, and a request limited to supplied art does not authorize new imagery.

## Choose the workflow by deliverable

Establish purpose, silhouette, style, readability, intended consumer, and constraints from the request and authorized references. Apply a named style overlay when requested or established as applicable project direction; otherwise use visual judgment within the brief. Do not require a separate brief-approval turn when direction is sufficient. Planning and critique alone authorize no edits.

**Playable level or environment.** Start in the target engine. For Unreal Engine, use [unreal-environment](../unreal-environment/SKILL.md). In any engine:

1. Inspect the project conventions, available assets and any existing native world and views before edits. Identify editable and generated content. Honor explicit legacy or generated-scene contracts; do not silently migrate pipelines or regenerate over an editable world. If engine access is blocked, report the gap rather than substituting a Blender scene.
2. For authorized scene work, plan layout and placement in-engine. Use existing assets and native blockout shapes to test scale, player paths, camera sightlines, broad lighting and interactions before detailing. In an existing level, test the affected area without rebuilding it. Blockout, reuse and relighting need neither new models nor concept images.
3. Use the model branch only for requested assets or demonstrated gaps. Derive dimensions, interfaces and intended views from the scene. When integration is authorized, follow [asset-production](../asset-production/SKILL.md) for incremental imports, preserving native instances, placement and overrides.
4. Author and judge composition, materials, lighting, atmosphere and VFX in-engine. Check in play from the intended camera, in motion and during interactions. Fix scene issues there; trace defects through import before sending a confirmed model problem back to Blender. Recheck the affected views and paths after changes.

**Model, kit, assembly or standalone Blender scene.** Before building a new model, select the exact concept version, inspect it against the brief and record it as the construction reference. Use a suitable supplied concept or [concept-art](../concept-art/SKILL.md) for useful in-scope generated concepts. If the user reserved concept selection or material uncertainty remains, present the exact inspected version and wait for direction. Otherwise proceed; if approval releases already-requested modeling, do not ask again. Routine revisions use existing direction. Use [blender-model](../blender-model/SKILL.md) for construction and [blender-visualize](../blender-visualize/SKILL.md) for neutral/restrained inspection of saved geometry. Check the complete assembly blockout and interfaces before detailing.

**2D art.** Use [concept-art](../concept-art/SKILL.md) for exploration and [asset-art](../asset-art/SKILL.md) for production artwork, which needs no separate concept review by default. Check actual format, visual fit, crops, intended size, and consistency across a set. Follow `generate-image` for attempt status, charges, retries, and route changes.

## Check and integrate

Examine actual saved outputs against the brief, not just logs or previews. Use independent critique for complex or consequential work when available within scope, as evidence rather than a gate. Iterate in bounded batches, preserve protected work, and report material limitations rather than pursuing endless refinement.

For an approval required before integration, first show the exact inspected candidate for that decision. For authorized integration, inspect the actual consumer at relevant sizes, placements, and states. Fix in-scope defects and recheck. A source preview or successful export is not proof of integration. Show the verified result and useful evidence at handoff, not another routine approval request. If verification is blocked, say what could not be checked and why.

Use [asset-production](../asset-production/SKILL.md) for requested derivatives, including preview or delivery exports needed to assess the candidate. Exporting, converting, and validating requested formats are part of that delivery scope, not new permission gates. Preserve the editable source and inspect derivatives for visual fidelity before handoff. Do not silently redesign or optimize away approved features.

When the user approves a finished asset intended for integration, even with a simple “yes” in response to the exact candidate, record the approval and proceed with derivatives, integration, and verification without another permission turn. Do not stop at updating records. Respect concept-only, standalone delivery, deferred integration, and any other separate permission boundaries.

Pilot approval plus a request for a defined remainder permits parallel independent work where practical and one combined handoff or requested review. If approval is withheld, revise within the requested direction or clarify the material change, retaining unaffected approvals. Record user approval only when the user gave it. Silence, concept approval, passing checks, and delivery under delegated judgment are not final user acceptance.

Integration and verification for a working result do not authorize publication, deployment, or release. Release only with explicit permission or established standing authorization that covers it.

## Routing and maintained handoff

Use authorized specialists and tools; an unavailable route/model is not permission to substitute a different visual specialist or bypass provider limits. Install necessary project-local dependencies in the authorized workspace using project conventions; ask before global, privileged, or personal-environment changes. Keep the maintained package stable and relocatable. The editable native source (for Blender, the `.blend`) is the default primary model deliverable; a full deterministic generator is required only when the task or consumer specifically requires one. Preserve source identity/provenance, useful checkpoints and operation history, reopen validation, genuinely reusable preview/validation tools, governing brief and concepts, selected final evidence, and a concise README. Distinguish reusable tools and process records from one-off scripts, logs, and scratch. Record permissions, approval states/revision history, tool versions, reproduction steps where applicable, orientation/scale, measured bounds, expected consumer, and limitations. Mark outputs awaiting checks or required decisions as candidates. Stable filenames are preferred; permanent numbered iteration directories are not required.

Do not overwrite the approved/current source during active iteration. Verify a separate candidate first. Promote a checked in-scope replacement to the stable path when the prior version is recoverable and the target is not protected. Preserve user work, including uncommitted edits, and obtain permission before overwriting protected work or making any irreversible replacement or removal. Do not silently reduce scope; track every required family, including secondary elements, and record omissions only when the user authorizes them. Request or use only explicit, localized authority to change protected neighboring work, and record the change and caveat. Keep production exports separate from authoring sources. Limit exports to requested deliverables and those needed for integration.

Consolidate recoverably within scope. Keep the editable master and required dependencies, selected concept references, a small set of final renders, a concise README, reusable tools, and relevant process/approval evidence. Identify superseded files, check dependencies and links, and independently reopen and render the consolidated package before retiring old copies. Clean up only task-owned disposable scratch or recoverably archive in-scope assets; ask before discarding user work or removing anything irreversibly outside task-owned scratch. Never assume an experiment path makes accepted work disposable. Keep native image staging until durable copy and provenance are verified.

Choose Git, LFS, or external storage according to project policy; explain size and backup consequences. Do not categorically exclude binaries, install LFS, or commit without authorization. Claim reproducibility only for a regeneration or conversion process actually verified from packaged inputs. Known consumer/runtime constraints may inform feasibility, but do not silently compromise the approved visual target; resolve tradeoffs explicitly. Do not invent polygon, texture, draw-call, memory, or performance budgets; mark unknowns unknown. Measure performance within requested derivative/consumer work; material visual compromises require user judgment. Record task scope, concept approval where required, agent verification, and any actual user acceptance separately.

When revising these instructions, use [evals/cases.md](evals/cases.md) to check execution continuity, visual judgment, and retained safety boundaries.
