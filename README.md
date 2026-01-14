# SimHash Vault

SimHash Vault fingerprints text lines and clusters near-duplicates using Hamming distance.

## What it does

- Builds 64-bit SimHash signatures from token frequency.
- Clusters documents with distance <= threshold using union-find.
- Prints compact cluster summaries and optional fingerprints.

## Quick start

```bash
python simhash_vault.py --input sample_data.txt --max-distance 3
```

## Options

- `--input`: Text file with one document per line.
- `--max-distance`: Max Hamming distance for clustering (default: 3).
- `--min-tokens`: Skip lines with fewer tokens (default: 3).
- `--show-fp`: Include 64-bit fingerprints in output.

## Output

Clusters are listed by size, with indices and a short preview.

## Notes

SimHash is best for near-duplicate detection and lightweight dedup pipelines.
