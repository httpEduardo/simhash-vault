import argparse
import re
import sys
from collections import Counter

TOKEN_RE = re.compile(r"[a-zA-Z0-9']+")

FNV_OFFSET = 1469598103934665603
FNV_PRIME = 1099511628211
MASK_64 = 0xFFFFFFFFFFFFFFFF


def tokenize(text: str) -> list[str]:
    return TOKEN_RE.findall(text.lower())


def fnv1a_64(data: bytes) -> int:
    h = FNV_OFFSET
    for b in data:
        h ^= b
        h = (h * FNV_PRIME) & MASK_64
    return h


def simhash(tokens: list[str]) -> int:
    if not tokens:
        return 0
    counts = Counter(tokens)
    weights = [0] * 64
    for token, count in counts.items():
        h = fnv1a_64(token.encode("utf-8"))
        for i in range(64):
            if (h >> i) & 1:
                weights[i] += count
            else:
                weights[i] -= count
    fp = 0
    for i, weight in enumerate(weights):
        if weight >= 0:
            fp |= 1 << i
    return fp


def hamming(a: int, b: int) -> int:
    return (a ^ b).bit_count()


class UnionFind:
    def __init__(self, size: int) -> None:
        self.parent = list(range(size))
        self.rank = [0] * size

    def find(self, x: int) -> int:
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a: int, b: int) -> None:
        ra = self.find(a)
        rb = self.find(b)
        if ra == rb:
            return
        if self.rank[ra] < self.rank[rb]:
            self.parent[ra] = rb
        elif self.rank[ra] > self.rank[rb]:
            self.parent[rb] = ra
        else:
            self.parent[rb] = ra
            self.rank[ra] += 1


def format_preview(text: str, limit: int = 72) -> str:
    trimmed = text.strip().replace("\n", " ")
    if len(trimmed) <= limit:
        return trimmed
    return trimmed[: limit - 3] + "..."


def main() -> int:
    parser = argparse.ArgumentParser(description="Cluster near-duplicate lines with SimHash.")
    parser.add_argument("--input", required=True, help="Path to input text file")
    parser.add_argument("--max-distance", type=int, default=3, help="Max Hamming distance")
    parser.add_argument("--min-tokens", type=int, default=3, help="Minimum tokens per line")
    parser.add_argument("--show-fp", action="store_true", help="Show fingerprint hex")
    args = parser.parse_args()

    try:
        with open(args.input, "r", encoding="utf-8") as handle:
            lines = [line.rstrip("\n") for line in handle]
    except OSError as exc:
        print(f"Failed to read {args.input}: {exc}", file=sys.stderr)
        return 1

    records = []
    skipped = 0
    for idx, line in enumerate(lines, start=1):
        tokens = tokenize(line)
        if len(tokens) < args.min_tokens:
            skipped += 1
            continue
        records.append({
            "line": idx,
            "text": line,
            "tokens": tokens,
        })

    if not records:
        print("No lines met the minimum token count.")
        return 0

    fingerprints = [simhash(item["tokens"]) for item in records]
    uf = UnionFind(len(records))

    for i in range(len(records)):
        for j in range(i + 1, len(records)):
            if hamming(fingerprints[i], fingerprints[j]) <= args.max_distance:
                uf.union(i, j)

    clusters = {}
    for idx in range(len(records)):
        root = uf.find(idx)
        clusters.setdefault(root, []).append(idx)

    sorted_clusters = sorted(clusters.values(), key=len, reverse=True)

    print(f"Processed {len(records)} lines (skipped {skipped}).")
    print(f"Max distance: {args.max_distance}")
    print(f"Clusters: {len(sorted_clusters)}\n")

    for cluster_idx, members in enumerate(sorted_clusters, start=1):
        print(f"Cluster {cluster_idx} (size {len(members)}):")
        for member in members:
            record = records[member]
            preview = format_preview(record["text"])
            if args.show_fp:
                fp_hex = f"{fingerprints[member]:016x}"
                print(f"  #{record['line']:>3} [{fp_hex}] {preview}")
            else:
                print(f"  #{record['line']:>3} {preview}")
        print()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
