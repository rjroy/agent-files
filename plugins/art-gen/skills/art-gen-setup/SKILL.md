---
name: art-gen-setup
description: Set up or repair art-gen's Bun dependencies when authorized, without changing the user's working directory or running a generation task.
---

# Set up art-gen

Use this workflow when setup or repair is requested, or when these dependencies are necessary for an authorized task and the art-gen collection is project-local inside the authorized workspace. Ask before changing a shared installation, installing system software, using elevated privileges, or modifying the user's personal environment. This installs JavaScript dependencies; it does not generate an image or video.

These dependencies are for the bundled Replicate scripts, not the normal OpenAI image route in `generate-image`.

## Locate the installation

Use the absolute directory supplied by the OpenCode skill loader as the canonical skill base, then resolve the art-gen collection root two directories above it. Do not infer the root from the process working directory, repository layout, or a provider-specific environment variable. Run the install from the resolved collection root so Bun uses its `package.json` and `bun.lock`.

## Requirements and install

1. Check that `bun` is available. If it is not, explain that Bun is required and ask the user to install it before continuing; do not substitute another package manager.
2. From the resolved collection root, run `bun install`.
3. Report whether installation succeeded. On failure, preserve the error and explain the next actionable step; do not claim setup succeeded.

Do not run a generation script as a setup check: the scripts call Replicate and may incur costs. A requested runtime check requires a `REPLICATE_API_TOKEN` and separate authorization for Replicate and any charges under `generate-image`; setup alone grants neither.
