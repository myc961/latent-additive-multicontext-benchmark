from __future__ import annotations
import argparse, json
from pathlib import Path

REQUIRED = ["hardprior_groups.csv", "hardprior_summary.json"]

def main() -> None:
    ap = argparse.ArgumentParser(description="Render HardPrior-Trainable page only from verified experiment outputs.")
    ap.add_argument("--results", type=Path, required=True)
    args = ap.parse_args()
    missing = [name for name in REQUIRED if not (args.results / name).is_file()]
    if missing:
        raise SystemExit("Refusing to render placeholders as results. Missing: " + ", ".join(missing))
    summary = json.loads((args.results / "hardprior_summary.json").read_text(encoding="utf-8"))
    methods = set()
    for subset in summary.get("subsets", {}).values():
        if isinstance(subset, dict):
            methods.update(subset.keys())
    for key in ("Base", "Clean-HardPrior-ExtBio", "HardPrior-Trainable-Reconstruction"):
        if key not in methods:
            raise SystemExit(f"Missing method in verified summary: {key}")
    print("Verified HardPrior results are present. Populate the page from the CSV/JSON without inventing values.")

if __name__ == "__main__":
    main()

