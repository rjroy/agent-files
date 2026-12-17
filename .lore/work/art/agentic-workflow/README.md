# Agentic workflow infographic

**Candidate; exact-version artwork approval pending.** The user delegated the original visual direction and authorized Codex generation. No runtime integration or acceptance is claimed.

- Current candidate: `agentic-workflow-candidate-20261026.webp`
- Approved brief, with historical task tracker wording neutralized: `approved-brief-20261026.txt`
- Consumer: standalone chat/full-size infographic; no runtime consumer.

## Current WebP

On 2026-12-16, the footer label was revised to “TASK TRACKER: Tasks + dependencies” and the old tracker symbol was replaced with a checklist. The edit used the prior tracked WebP, not a new render or a new PNG export. ImageMagick 7.1.2-36 rasterized the type and icon, and Python composited the local edits. `cwebp` 1.6.0 saved the result in lossless mode. The prior WebP is recoverable at the same path in Git commit `a779b88`.

- 1536 × 1024, 3:2, opaque 8-bit sRGB, 1,032,186 bytes.
- SHA-256: `4165166895e711a67a98fbf36dce40f2b1e2f57bea20c88cd76cdc877c98747e`
- Inspected at native size and at 2× in the footer. Tesseract 5.5.5 read the new label in both a full-image scan and a targeted footer crop. Neither scan found the retired name.
- A decoded RGB comparison with the prior WebP found 10,163 changed pixels, all within the footer icon and first text line. All other pixels match exactly.

## Original PNG provenance

- Generated: 2026-10-26, one Codex invocation, no retries.
- Original route: `codex exec --skip-git-repo-check -` with the original brief on stdin, shell timeout 600000 ms. Codex used its native built-in image-output mechanism, not API/CLI fallback.
- Codex: `codex-cli 0.164.0`; session `01a17988-1ae3-7672-9a89-dc3226b74d3a`; reported orchestration model `gpt-6.1-sol`. Image backend/version not exposed in the returned result.
- Native original: `/home/rjroy/.codex/generated_images/01a17988-1ae3-7672-9a89-dc3226b74d3a/exec-ce63cf0e-1490-494d-a9b8-c384ceb922f5.png`
- Original local copy (not the tracked candidate): `/home/rjroy/.agents/.lore/work/art/agentic-workflow/agentic-workflow-candidate-20261026.png`
- Native and copy SHA-256: `bd14566879583af00f6b8b776404edc129f2fbe59f77d141ca72610207ef54e9`
- Decoded PNG: 1536 × 1024, 3:2, 8-bit RGB, 2,479,688 bytes. Native resolution was below the preferred 3072 × 2048; no upscaling or other pixel changes were made.
- ImageMagick reported sRGB, gamma 0.454545. No embedded ICC profile was reported.
- Intentional opaque ivory background; PNG color type 2 / RGB, no alpha channel. Transparency was neither required nor promised.
- File-size budget unknown. Native staging was retained and the original PNG copy was byte-identical at the time of production.

## Original inspection and visual findings

Native image decoded and visually inspected using the image-read tool, then copied without overwriting any existing candidate. Decode/format/color metadata verified with ImageMagick 7.1.2-34; source and copy SHA-256 matched. Durable copy separately opened for inspection. No software installed. Pillow was unavailable, so verification used already-installed ImageMagick instead.

The principal solid human → orchestrator → evidence route is clear, optional skills are dashed, all seven configured roles are present, and visible wording is legible at native full size. At small chat-preview size, the headline and main hierarchy remain clear; dense supporting text requires full-size viewing.

**Known deviations:** The generator added substantial mountain/lake/lighthouse ornament. Several secondary connectors are imprecise: the specialist/orchestrator link is visually interrupted by a landscape, the context-return arrow lands at the specialist panel rather than the human/orchestrator area, and optional `/retro` points toward evidence instead of onward to context. The disposable `.lore/local/` row is correctly labeled, but grouped under the same context heading as durable directories. Therefore this is an inspected presentation candidate, not a fully faithful approved process diagram. The exact-version decision belongs to the user. No automatic rerun was attempted.

## Verify the current candidate

The edited brief conveys the request but is not the exact original input. Original generation is nondeterministic and a rerun requires fresh authorization.

```sh
webpinfo agentic-workflow-candidate-20261026.webp
sha256sum agentic-workflow-candidate-20261026.webp
tesseract agentic-workflow-candidate-20261026.webp stdout --psm 11
```

Original issue ID: `agents-chl`. No source/configuration edits, commits, pushes, installs, or runtime integration were performed during artwork production.
