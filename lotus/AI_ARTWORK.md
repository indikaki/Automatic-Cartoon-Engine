# Optional AI environment artwork

The original Lotus Lake renderer remains the animation, character, Sinhala voice and audio pipeline. When `FAL_KEY` is configured, the workflow additionally creates one cinematic 16:9 environment plate per non-Lotus scene using fal's `fal-ai/nano-banana-2` image endpoint. The existing animated actors are composited over those plates; Lotus Lake scenes continue to use the original hand-rendered environment.

## Enable it

1. Create an API key in the [fal dashboard](https://fal.ai/dashboard/keys).
2. In the GitHub repository, open **Settings → Secrets and variables → Actions**.
3. Add a repository secret named `FAL_KEY` with the key value. Never commit the key into source code or story JSON.
4. Push a story JSON file under `lotus/stories/` to run the workflow.

The workflow skips AI image generation when the secret is absent and emits a warning before using the original procedural backgrounds. It never silently claims that AI artwork was generated.

## Cost and limits

The current model page lists image generation at about **US$0.08 per 1K output image** (pricing can change). This implementation requests one 1K 16:9 image for each non-Lotus scene that does not already specify artwork. A nine-scene story with eight non-Lotus scenes is therefore approximately US$0.64 in image generation, before taxes or any provider pricing changes. Check current pricing in fal before rendering.

## Important quality boundary

This first integration upgrades the **background plates**, not the character animation renderer. Character movement, facial acting, mouth animation, Sinhala V4 voices and sound remain in the original Lotus pipeline. It does not yet turn the characters into fully generated 3D animated actors. That requires a separate reference-consistent character/image-to-video stage and should be integrated and quality-tested without replacing the original Lotus Lake path.
