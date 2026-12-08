"""Regenerate data/processed/mandiri_2026q3_bank_only.json from data/raw (IDR mn -> IDR bn)."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from alm_liquidity import data  # noqa: E402
from alm_liquidity.schemas import BankDataset  # noqa: E402


def main() -> None:
    ds = data.build_dataset(ROOT / "data/raw")
    BankDataset.model_validate(ds)  # fail loudly if the transform breaks the schema
    out = ROOT / "data/processed/mandiri_2026q3_bank_only.json"
    out.write_text(json.dumps(ds, indent=2) + "\n")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
