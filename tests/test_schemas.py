import copy
import json

import pytest
from pydantic import ValidationError

from alm_liquidity.schemas import (
    BankDataset,
    FlowRow,
    HqlaComposition,
    NsfrRow,
    StressAssumptions,
)


def test_processed_dataset_validates(root):
    raw = json.loads((root / "data/processed/mandiri_2026q3_bank_only.json").read_text())
    BankDataset.model_validate(raw)


def test_negative_amount_rejected():
    with pytest.raises(ValidationError):
        FlowRow(code="x", label="x", category="c", unweighted_idr_bn=-1, weighted_idr_bn=0)


def test_weighted_cannot_exceed_unweighted():
    with pytest.raises(ValidationError):
        FlowRow(code="x", label="x", category="c", unweighted_idr_bn=10, weighted_idr_bn=11)


def test_unknown_bucket_rejected():
    with pytest.raises(ValidationError):
        NsfrRow(
            category="c", kind="factor", buckets_idr_bn={"2y": 1.0}, weighted_disclosed_idr_bn=0
        )


def test_factor_row_requires_buckets():
    with pytest.raises(ValidationError):
        NsfrRow(category="c", kind="factor", buckets_idr_bn={}, weighted_disclosed_idr_bn=0)


def test_composition_shares_must_sum_to_one():
    with pytest.raises(ValidationError):
        HqlaComposition(
            government_securities_share_dec=0.5,
            bi_placements_share_dec=0.4,
            residual_share_dec=0.2,
            note="x",
        )


def test_extra_fields_forbidden(root):
    raw = json.loads((root / "data/processed/mandiri_2026q3_bank_only.json").read_text())
    bad = copy.deepcopy(raw)
    bad["unexpected"] = 1
    with pytest.raises(ValidationError):
        BankDataset.model_validate(bad)


def test_stress_assumptions_validate_and_are_labelled(assumptions, root):
    assert len(assumptions.scenarios) == 4
    assert "Illustrative" in assumptions.banner
    assert "illustrative" in "stress_assumptions_illustrative.yaml"
    assert (root / "data/processed/stress_assumptions_illustrative.yaml").exists()


def test_invalid_stress_assumption_rejected(assumptions):
    raw = assumptions.model_dump()
    raw["scenarios"][0]["retail_runoff_multiplier"] = 0.5
    with pytest.raises(ValidationError):
        StressAssumptions.model_validate(raw)
