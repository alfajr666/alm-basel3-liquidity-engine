import json
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from alm_liquidity import data as data_mod  # noqa: E402
from alm_liquidity.schemas import StressAssumptions  # noqa: E402


@pytest.fixture(scope="session")
def root() -> Path:
    return ROOT


@pytest.fixture(scope="session")
def dataset(root):
    return data_mod.load_dataset(root / "data/processed/mandiri_2026q3_bank_only.json")


@pytest.fixture(scope="session")
def assumptions(root):
    raw = yaml.safe_load((root / "data/processed/stress_assumptions_illustrative.yaml").read_text())
    return StressAssumptions.model_validate(raw)


@pytest.fixture(scope="session")
def raw_lcr(root):
    return json.loads((root / "data/raw/mandiri_lcr_2026q3_bank_only_idr_mn.json").read_text())


@pytest.fixture(scope="session")
def raw_lcr_cons(root):
    return json.loads((root / "data/raw/mandiri_lcr_2026q3_consolidated_idr_mn.json").read_text())


@pytest.fixture(scope="session")
def raw_nsfr(root):
    return json.loads((root / "data/raw/mandiri_nsfr_2026q3_bank_only_idr_mn.json").read_text())
