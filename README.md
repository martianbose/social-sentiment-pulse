# social-sentiment-pulse

## Problem

Social media sentiment shifts across campaigns and public discussions are noisy, making it hard to separate real polarity trends from isolated spikes.

## Architecture

- Ingestion and text-normalization modules in the repository root/packages.
- Scoring and aggregation pipeline mapping sample post batches to polarity summaries.

## Verified Run Command

```bash
git status -sb
# Sample input: small JSONL/CSV batch of social posts (verify fixture path in repo)
# Expected output: exit 0 and aggregated positive/neutral/negative polarity counts
```

## Known Limitations

- Uses local/sample fixtures; live social API credentials, rate-limit handling, and sarcasm calibration are not wired.
- CI status: unverified until a workflow file is added and passing on main.
