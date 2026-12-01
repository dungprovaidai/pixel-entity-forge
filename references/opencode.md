# Agent integration / CPU-only studio

## Installation

Copy the complete `pixel-entity-forge` directory (not just SKILL.md) into the project's `.opencode/skills/` or the user's `~/.config/opencode/skills/`. Avoid replacing an existing different version without backing it up and comparing files. Official reference: https://opencode.ai/docs/skills/ (directory discovery and skill tool; verify the installed version's conventions). Keep the skill's ID `pixel-entity-forge`. On versions supporting it, reference `@pixel-entity-forge` in a prompt; otherwise explicitly instruct the agent to load that skill by ID. Verify discovery and permissions in the actual OpenCode session. Do not change global permissions or provider credentials to load this skill.

## Routing

Use the skill for entities, weapons and animations; use a compatible world/environment skill for terrain/maps/vegetation/architecture; use a game-feel/VFX skill for effect layers; use UI skills for inventory layouts. Start with the project style contract. For a large batch, delegate independent scoped tasks and asset paths:

- Art director: style benchmark, size/palette/outline, review acceptance.
- Character artist: humanoid silhouettes, outfit layers, direction/pose design and anchor metadata.
- Creature artist: distinct monster silhouettes, motion and telegraphs.
- Equipment artist: icons, grips, orientations, alignment.
- Integrator: runtime importer, anchors, state transitions, tests.
- Reviewer: actual screenshots/GIFs at native size and in context; review separate from creator when possible.

Use a worktree or exclusive output directories; a reviewer does not modify the worker's source silently. Give each job asset ID, dimensions, style revision, inputs, owned paths, clip requirements, output paths, acceptance and verification commands. Avoid large parallel builds on a small VPS; one or two workers plus one browser test is a practical starting point, measure memory/CPU and adjust. Use models with image viewing for art review only if authorized; otherwise mark visual review pending. Avoid claiming independent subagents when the runtime only supports sequential execution.

## Optional external tools (not bundled or installed)

The included Python/Pillow route is the baseline, not dependent on these repositories. Inspect their actual installed version/API and license before use; pin revisions and run a small test first. These links are reference candidates, not proof of installation or capability in your environment.

- https://github.com/LiberatedPixelCup/Universal-LPC-Spritesheet-Character-Generator : study modular body/outfit/equipment composition and directional animations. Do not shrink upstream sprites or reuse artwork without complying with each asset's license.
- https://github.com/ervareza/agent-skill-pixel-art : inspect code-based art primitives/pipeline where useful.
- https://github.com/skulitom/Pixelbolt : inspect recipe/export workflow if compatible.
- https://github.com/0x0funky/agent-sprite-forge : inspect actual sprite capabilities and media dependencies; do not require a paid model for CPU-only workflow.
- https://github.com/patch-gg/pixelfx : consider separate effects (sparks, fire, magic); verify output dimensions, timing and palette.
- https://github.com/Retro-Diffusion/pixel-art-fixer : only consider for misaligned or damaged upscaled input art. Not a beauty generator; do not process pixel-perfect original code outputs unnecessarily. Verify actual CLI and output sizes before adoption.
- https://github.com/asaeed/sprite-animation : inspect compatible animation tooling.
- https://github.com/obra/superpowers : use relevant debugging, planning, review, verification, worktree workflows if installed and compatible.
- https://github.com/vercel-labs/skills : discover missing capabilities only, not blanket installation.

Prefer the simplest tool that preserves native pixel integrity. External references do not override project specifications. Do not grant unrestricted root, expose secrets, run unreviewed scripts or authorize paid image generation without owner approval.

## Example agent assignment

"Load pixel-entity-forge. Read the project's art bible and inspect its current golden reference. Create three distinct 32x32 original enemy silhouettes using Python/Pillow, select one after visual comparison, animate idle, walk, telegraphed attack and recovery in the required directions. Export native PNGs, sheets, exact metadata, editable code, preview and technical audit. Inspect playback and actual gameplay. Preserve the best revision, report failed/unverified checks and stop at the requested scope."

## V3 routing

Load `references/combat-readability.md` for attack and weapon tasks. Consult `references/external-combat.md` for upstream Pixelbolt/PixelFX workflows. This package remains a CPU-only original implementation and does not bundle or auto-install any third-party repository. Use the current OpenCode capability to invoke the named skill; test discovery on the installed version. Preserve v2 fixed-frame compatibility and explicitly adapt runtime anchors if opting into v3 combat cells.
