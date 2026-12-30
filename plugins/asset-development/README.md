# Asset Development Skills

Reusable guidance for authorized visual-asset and environment work. Plan playable levels, test movement and shape the final look in the target engine from the start. Use Blender for the models and kits the scene needs, or for standalone Blender deliverables. The agent checks its own work, corrects defects within scope, and verifies authorized integration in the actual consumer. The user is not the QA step. This plugin has no manifest; skills are discovered from its `skills/` root by the configured skill loader.

## Skills

- `asset-workflow`: routes engine, model and 2D work; coordinates visual checkpoints, autonomous production, evidence, source preservation and handoff.
- [unreal-environment](skills/unreal-environment/SKILL.md): Unreal Engine level blockout, editable scene assembly, visual development and in-play verification. For other engines use the general process in `asset-workflow`.
- `concept-art`: authorized exploratory concept images and verified exact-version references for modeling or delivery.
- `asset-art`: authorized production 2D artwork with technical and visual raster/SVG checks.
- `atmospheric-narrative-illustration`: art-direction overlay for narrative-led cinematic illustration when requested or established for the project; not an execution workflow or authorization.
- `blender-model`: authorized construction and revision of editable models, kits, assemblies and standalone Blender scenes.
- `blender-visualize`: read-only previews and geometry critique of a saved Blender source.
- `asset-production`: requested optimization, baking, exports, incremental reimport and consumer validation, preserving source identity and native edits.

Load skills through the consuming environment's normal skill-discovery route. Skill-relative references and helpers resolve from the loaded skill directory. Project paths resolve from the consuming project root, not this plugin directory.

Both image workflows require image creation or editing to fit the requested result and authorized resource, provider, and privacy limits. Load `generate-image` for provider selection, execution, and failure handling. The asset skills add inspection, provenance, and any reserved visual sign-off.

## Project context contract

For asset work, consult `<project-root>/docs/asset-direction.md` when it exists. It may link to a project-specific production guide; follow relevant project guidance and identify conflicts for the user rather than silently choosing. This context describes direction and does not approve an individual asset or bypass task authorization and approval gates. If the file is absent, use the user's brief and authorized references; ask only for requirements that critically block the next authorized step. Do not require creating a context file.

## Verification and sign-off

A request for a finished result authorizes useful in-scope imagery, including intermediate concepts for modeling. For a new Blender model, select, inspect, and record the exact concept before building; ask the user only if review was reserved or a material choice remains unresolved. Integrate and verify assets when needed for a requested working result, without per-image approval by default. Critique and concept-only requests stay within that scope; standalone delivery does not permit integration.

If sign-off is reserved for an asset intended for integration, exact-version approval releases that work and verification without another permission turn. Document actual user approval separately from agent checks. Recoverable in-scope replacements and necessary project-local dependencies are allowed; protect user work and ask before irreversible changes or global, privileged, or personal-environment installs. Follow `generate-image` for retry and provider limits. Publish or deploy only with explicit or standing authorization.

## Optional art direction

Load [atmospheric-narrative-illustration](skills/atmospheric-narrative-illustration/SKILL.md) when the user requests it or applicable project direction establishes it. Otherwise choose a visual treatment that fits the brief rather than defaulting to this named style. The overlay adds narrative staging, graphic-novel linework, painterly atmosphere, controlled color, and a visual-review rubric without replacing project identity. Combine it with `asset-workflow` and the relevant execution skill: `concept-art` for exploration or `asset-art` for production 2D work. Authorized SVG production generates a trace-friendly raster, then traces editable vector paths; resolve conflicts between painterly direction and vector constraints with the user. For Blender, it may guide a selected reference but does not authorize modeling or alter read-only, neutral/restrained geometry critique.

## Preserved and extracted workflow

The source `asset-workflow` material is preserved across this package as follows:

| Source guidance | Destination |
| --- | --- |
| Brief and branch choice; inspected exact concept before modeling; reserved sign-off; bounded iteration; integration and verification | `skills/asset-workflow/SKILL.md` |
| Modeling/critique ownership, native-source default, optional generator, scope coverage, source preservation, relocatable package, and recoverable consolidation | `skills/asset-workflow/SKILL.md`, `skills/blender-model/SKILL.md`, `skills/blender-visualize/SKILL.md` |
| Authorized raster creation via `generate-image` and raster-first SVG tracing; native image staging; decode, inspect, copy, checksum, and report verification | `skills/concept-art/SKILL.md`, `skills/asset-art/SKILL.md` |
| Production artwork-specific framing, alpha, and projected-size checks | `skills/asset-art/SKILL.md` |
| Blender construction, task-dependent reproducibility, export/consumer caveats, bounded execution and recovery | `skills/blender-model/SKILL.md` |
| Read-only Blender rendering, source-integrity checks, bounded visual critique and evidence | `skills/blender-visualize/SKILL.md` |
| Separate production derivatives, source immutability, reproducible conversion, optimization/baking options, real-consumer validation and handoff | `skills/asset-production/SKILL.md` |

Project-specific Brightvale/Shining Stars direction and modeler agent routing were intentionally not carried over. Route reserved or consequential unresolved visual decisions to the user/designer; use available authorized tools and agents only as scoped. Do not substitute a visual specialist without permission.
