# Generate-and-pick loop (for Claude)

Shared by `campaign-chronicle` (portraits) and `encounter-weaver` (battlemaps).
Generation runs through Forge on the DM's GPU; setup and every flag are in
`README.md` here. Claude generates candidates, the DM picks:

1. **Check Forge is up with the API on:** `GET http://127.0.0.1:7860/sdapi/v1/options`
   should return JSON (a 404 means it was launched without `--api`; don't use
   `/sdapi/v1/sd-models`, which errors on SDXL). If it's down, say so and give the
   launch command — on the DM's machine that is `C:\bench\image-gen\run.bat` — rather
   than starting a multi-minute launch silently.
2. **Generate a batch**, never a single image: `--count 4`. Candidates land in the
   gitignored `tools/image-gen/candidates/<slug>/` named by seed; nothing touches
   `assets/` or the note yet. Takes about 1.5-2 minutes.
3. **Show the DM what happened:** the exact prompt the script printed (including any
   style/LoRA text it added) and the four images — open each PNG with the Read tool so
   the DM can see them, with one honest line per image and a recommendation. Say
   plainly when the output misses the prompt; don't oversell.
4. **Only the DM picks.** Run `--pick <seed>` for the image they choose. If none are
   good, run `--count 4` again (new candidates are added alongside the old), adjusting
   one thing at a time — prompt wording, or `--lora-weight` — and say what changed.
5. **Report what landed:** the file in `assets/images/...`, and where it's referenced.
