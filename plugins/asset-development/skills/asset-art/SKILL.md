---
name: asset-art
description: Produce and verify in-scope SVG or raster 2D artwork for delivery, integration, or requested sign-off.
---

# 2D asset art

Follow the production 2D branch in [asset-workflow](../asset-workflow/SKILL.md); it governs integration and sign-off. This skill covers artwork, not exploratory concepts ([concept-art](../concept-art/SKILL.md)), Blender work, or runtime implementation. Require a sufficient brief and that image creation fit the requested result, whether standalone artwork or artwork that helps complete a working deliverable. Establish raster-first SVG or raster-only mode from the brief and consumer. Do not require a separate brief-approval turn.

## Before generation

- Capture the brief, authorized references, intended consumer/role and exclusions. Resolve consequential missing visual decisions with the user/designer rather than inventing direction.
- Establish expected consumer, framing, silhouette, safe padding, consistent set scale, transparent pixels vs intended background, projected display sizes, dimensions/ratio, and file-size budget where relevant. Choose routine unspecified details; mark unknown budgets unknown.
- Keep lettering out of reusable art unless approved. Put accessible labels and hit controls in DOM/UI; runtime glow, overlays and animation are not reusable source art.
- Consult current project direction/references; flag conflicts instead of choosing silently.

## Choose SVG or raster

- Offer **SVG** as a first-class option. Recommend it for scalable icons, marks, diagrams, and vector-style illustrations when it fits the approved direction and intended consumer. Produce artwork by generating a trace-friendly raster and tracing its regions into editable vector paths; the image tool does not itself generate editable SVG. Do not hand-author artwork shapes as the creation route.
- Keep **PNG** available for raster illustrations, textures, sprites, and other bitmap artwork, including transparent output when verified. Do not substitute simplified SVG for an approved raster target or rasterize an approved vector master without authorization.
- Establish the format from the request and brief; ask if a consequential format choice remains unresolved. For SVG, specify the `viewBox`, aspect ratio, projected display sizes, and raster source dimensions; for raster-only work, specify pixel dimensions. Preserve both the raster source and editable SVG for vector work, or the high-quality raster original for raster-only work. WebP remains an option where suitable, not a required replacement for PNG.

## Authorized generation and verification

For in-scope raster creation or editing, including the raster source for SVG production, load `generate-image` for provider and tool selection, invocation, and failure handling. Supply the brief, authorized references or edit source, and a separate candidate path, never an approved image as the destination. For a vector target, request a limited palette, flat colors, clean silhouettes, and no gradients or textures.

Use the route's actual completed output path. If output was written to native staging, copy the completed output only to an authorized candidate path. Do not guess paths. Follow `generate-image` for status checks, possible charges, and bounded recovery within authorized resource, provider, and privacy limits. If recovery is unavailable or unsuccessful, report the stage and exact diagnostics; do not substitute an unapproved route or a placeholder.

For SVG production, inspect the completed raster against the brief before tracing. Use a suitable vector tracer, such as VTracer for color or Potrace for monochrome, to create a separate, non-overwriting SVG candidate. ImageMagick may prepare the bitmap but does not trace vector paths. Tracing and ordinary SVG cleanup/validation are part of in-scope creation. Check availability first; follow `asset-workflow` for necessary project-local dependencies and ask before global, privileged, or personal-environment changes. Do not work around permissions; report staging or destination access failures.

1. After raster completion, verify the actual saved output is nonempty and decodes; for SVG, verify it parses and renders. Read and visually inspect the raster and actual SVG candidate against the brief and references. For SVG, inspect the actual editable vector paths and source for a valid `viewBox`, clipping, missing dependencies, scripts/event handlers, and external resource references; require self-contained artwork without active content. Do not embed a bitmap and claim it is vector artwork. Record the renderer/version used for inspection.
2. If transparency is required, inspect decoded alpha pixels for raster or a transparent-background render for SVG, verifying transparent and opaque pixels. A checkerboard in RGB is not transparency. Composite over dark and light backgrounds; inspect halos, matte color and premultiplication. If required alpha is missing or defective, use an available, already-authorized background-removal route on a separate candidate when it fits `generate-image` limits. Preserve the original and intended foreground; do not silently key the image or destructively edit the source. Recheck alpha and both composites on the recovered output. If no authorized route fits or bounded recovery fails, report the blocker and ask only for missing authorization or a material decision. Do not waive the transparency requirement or deliver an opaque substitute.
3. Review projected display size and relevant crops/selected states. For sets, compare framing, silhouette, scale and style together. Review reusable art without runtime effects masking defects. Make routine in-scope corrections and recheck them yourself. Follow `generate-image` for retry limits and recovery.
4. Place the verified original in a stable candidate package following the consuming project's existing conventions; if copying, verify source/copy hashes and inspect the durable candidate. Keep native staging until durable copy and provenance are verified. Keep approved source/master distinct from production derivatives; never overwrite approved files. Preserve the generated raster source and traced SVG vector master together, or the high-quality raster original for raster-only work. PNG remains an allowed raster format; choose reproducible PNG or WebP derivatives where suitable and requested (WebP only when required alpha is verified); do not blanket-convert lossily. Record source/copy hashes when applicable, provenance/native and durable paths, generation, preprocessing and tracing tools/versions when available, date, status, format, pixel dimensions or SVG `viewBox`/dimensions, color space and runtime sRGB handling, and any requested derivative dimensions/ratio/size. Include minimal reproduction/conversion commands and relevant versions where applicable, not historic scratch cruft. Inspection renders are evidence, not approved production derivatives.
5. Follow `asset-workflow` through recoverable promotion and authorized handoff. For a requested working result, integrate the verified art and inspect the actual consumer; no per-image approval is required by default. For standalone work, deliver the verified artwork. Present the exact inspected candidate when sign-off is required, and do not cross that gate. Requested derivatives may be prepared and inspected without another permission turn unless scope says otherwise. Protect approved sources and record user acceptance only if given.

If a required check, decision, or consumer verification is incomplete, label the pending result and report what remains. Do not claim production handoff without real inspected art and provenance.

## Prompt template

```text
Asset and role: [what this art represents and where it appears]
Direction: [description from the brief; cite authorized references]
Framing and consistency: [view/crop, silhouette, safe padding, scale]
Delivery: [agreed projected sizes, ratio/dimensions, file-size budget; mark unknowns]
Format/mode: [raster-first traced SVG with source dimensions, viewBox and authorized candidate paths, or raster-only generation such as PNG with pixel dimensions]
Background/alpha: [real transparent pixels required, or intended background]
Constraints: [palette/material cues, exclusions; for SVG, limited palette, flat colors, clean silhouettes, no gradients or textures; no baked text, labels, controls, glow, or animation unless approved]
Output: create actual artwork using the approved mode and authorized candidate path; record the actual source/native path. Do not modify unrelated files.
```

## Handoff checklist

- [ ] Sufficient brief, chosen SVG/raster mode, and why image creation is in scope recorded.
- [ ] Native raster decodes and is inspected; traced SVG parses/renders with editable path and source checks; artwork visually inspected against brief.
- [ ] Required transparency verified at pixel level (raster or SVG inspection render) and on dark/light composites, or blocker/approved alternative recorded.
- [ ] Projected-size/crop and set-consistency review completed.
- [ ] Raster source and traced SVG preserved together for vector work; candidate paths, hashes, provenance, versions/date, dimensions/format, color space and status recorded.
- [ ] Applicable consumer checks and corrections documented; any required sign-off pending or actual approval recorded separately from agent verification.
