# Lotus Sinhala Episodes

The episodes workflow checks the default branch at 13:15 UTC (18:45 Sri Lanka), when the inbox changes, or on manual dispatch. A run selects one script. The existing generator still accepts direct scripts via lotus/stories.

1. Drop a numbered JSON, TXT or MD script such as lotus/inbox/021.txt into the repository. Use the existing Lotus syntax and supported actors. Use only one file per number.
2. The earliest unrendered numbered story wins. If none is waiting, the director selects one of four original Sinhala plots with eight acting beats each. Once all four finish it waits for new scripts. The director does not crawl websites.
3. Download cartoon.mp4 and episode.json from the run artifact within 14 days. Successful automatic jobs use lightweight lotus-done-* Git tags as receipts. Removing a receipt makes that story eligible again. No social posting.
4. Use Run workflow with a number for a specific inbox entry or built-in episode (1–4, with cast variations available manually as 5–16). Explicit rerenders do not record receipts. Rerun a failed job to retry.
5. Locally run python lotus/queue_episode.py then python lotus/generate.py episode.json cartoon.mp4 with the existing Cairo, FFmpeg and Piper setup. Local selection ignores GitHub receipts. For silent frame checks use a fresh output directory and --frames.

The four built-in plots use custom animated props, contact poses and framing. Custom scripts use the existing planner and speaker camera. Unsupported species and locations require new drawings. GitHub Actions minutes, model downloads and artifact limits apply.
