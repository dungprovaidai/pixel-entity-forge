# v3.3 verification record

## Scope
Actual update to the v3.2 archive, retaining earlier source and benchmarks. All new art rendered by Python/Pillow on the native grid; the generated illustration in the conversation was not used as source or test evidence. No third-party runtime, external asset or paid image API used.

## Results
- 30 legacy tests and 7 new tests passed (37 total).
- 2 grounded east-facing clips: 10 sword frames, 11 greatsword frames. Both preserve the 80x72 action canvas and (36,48) anchor; visible body scale remains unchanged. The 21 frames include the ready return pose in each clip.
- New tests cover 16 near/far eight-angle hand stamps, 21 rendered pose/hand/cuff/visor/guard checks, deliberate disconnected-arm, covered-palm, guard-intersection and obscured-visor failures, deterministic greatsword export and exact layer reassembly.
- Both per-clip `audit.json` reports PASS; two expected duplicate-ready warnings (one per clip). Partial occlusion of the crossguard in the greatsword rear windup is intentional: 7/10 gold guard pixels remain visible; all other frames expose the full detected gold guard. All 21 frames preserve both visor pixels. These are project-specific mechanical checks, not proof of aesthetics.
- Review actual 3x full-pose and 6x close-up boards. Compared to v3.2, the warm glove clusters and metal cuff read separately; continuous arm contours reduce the segmented look. The two-handed follow and brace grip/head offsets plus revised head layer order prevent the previous eye occlusion.

## Limits
Visual review is subjective and based on static rendered poses/filmstrips. GIFs are exported but continuous playback was not independently observed. In the heavy follow-through the arm still looks extended and stiff; glove shapes read as stylized fists, not articulated fingers. Discrete hand orientation stamps may visibly switch at sector boundaries. This pass intentionally does not redesign the armor, locomotion, other weapons or all four directions. No browser/game runtime or OpenCode VPS integration verified. The new color ramp is a provisional readability choice, not user-approved art direction.
