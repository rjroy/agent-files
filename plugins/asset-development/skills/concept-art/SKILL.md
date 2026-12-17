---
name: concept-art
description: Generate and verify in-scope exploratory concept images for standalone delivery or as useful intermediate references for a requested result, including modeling.
---

# Concept art

Follow [asset-workflow](../asset-workflow/SKILL.md). This is for exploratory concepts, either delivered on their own or used as useful intermediate references for a requested result. Require a sufficient brief and authorization through the requested result and applicable provider, resource, and privacy limits, not a separate brief-approval turn. This skill does not do production artwork, modeling, derivatives, or runtime integration. Production SVG follows the raster-first tracing route in [asset-art](../asset-art/SKILL.md).

Load `generate-image` for authorized image creation or editing. It owns provider and tool selection, invocation, and failure handling. The agent owns the brief, technical and visual checks, and in-scope corrections. Concept review is for visual direction, not a request for the user to check those things.

1. Capture the brief and why concept imagery is in scope; include intended view, silhouette/material cues, constraints and authorized references. Choose routine missing views or paths without blocking; ask about consequential visual decisions. Keep one stable asset directory; record revisions in its README/history instead of permanent numbered folders.
2. Give `generate-image` the brief, authorized references or edit source, and a separate candidate path, never an approved image as the destination. Follow its completion and verification instructions for the selected route.
3. Use the actual saved path. If output was written to native staging, copy the completed output to an authorized candidate path. Do not guess paths. For a failed attempt or unusable output, follow `generate-image` to check status and possible charges before any bounded recovery within authorized resource, provider, and privacy limits.
4. Once completed, verify the actual output contains nonempty image data and decodes, then read and visually inspect it against the brief and references. Recheck the corrected candidate against all requirements, including real alpha if required. If copying, verify decoding and source/copy checksums and inspect the durable candidate. Record native/durable paths, dimensions/format, checksum, tool/version when available, date, and status. Do not overwrite an approved image. Keep the native original until durable copy and provenance are verified.
5. If bounded recovery is unavailable or unsuccessful, report the remaining defect or failure at its stage (tool availability/access, generation, missing/unusable output, copy, or decode/view) with exact paths/diagnostics. Ask only when recovery needs further authorization or a material decision. Do not bypass controls, use a placeholder, or claim success without inspection.
6. Present the verified image for standalone concept delivery or when the user reserves direction review. For a requested new model, select and record the exact inspected version as the construction reference, asking only for reserved review or a materially unresolved choice. Record approval only if given and preserve prior approved evidence in an authorized archive/history. A concept-only request does not authorize modeling, and concept selection or approval is not final model or runtime acceptance.

No verified image means no handoff or use of that image as a construction reference.
