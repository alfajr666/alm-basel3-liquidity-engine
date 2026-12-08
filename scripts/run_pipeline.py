"""One command: processed data -> outputs/summary.json + outputs/figures/."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from alm_liquidity import report  # noqa: E402
from alm_liquidity.schemas import BankDataset, StressAssumptions  # noqa: E402


def export_schemas() -> None:
    schemas = ROOT / "data/schemas"
    schemas.mkdir(exist_ok=True)
    for model in (BankDataset, StressAssumptions):
        path = schemas / f"{model.__name__}.schema.json"
        path.write_text(json.dumps(model.model_json_schema(), indent=2) + "\n")


def main() -> None:
    export_schemas()
    summary = report.run_pipeline(ROOT)
    lcr, nsfr = summary["lcr"]["lcr"], summary["nsfr"]["nsfr"]
    print(f"LCR {lcr:.4%}  NSFR {nsfr:.4%}  -> {ROOT / 'outputs/summary.json'}")


if __name__ == "__main__":
    main()
