# SimHash Deduplicator

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-blue.svg)

**Find near-duplicate text with compact SimHash fingerprints.**

SimHash Deduplicator creates a 64-bit fingerprint for each input line and groups lines that are close in Hamming distance. It is useful for lightweight deduplication and finding repeated text in datasets.

## Quick start

```bash
python simhash_deduplicator.py --input sample_data.txt --max-distance 3
```

Each non-empty line is treated as a document. Use `--min-tokens` to skip short lines and `--show-fp` to include the fingerprint in the report.

## How it works

The tool tokenizes each line, builds its SimHash, and clusters fingerprints within the selected distance. Larger distance values group more dissimilar text; review the results before removing content.

## License

[MIT](LICENSE)
