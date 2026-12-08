import json
import shutil

import pytest

from alm_liquidity import report


@pytest.fixture(scope="module")
def summary(root, tmp_path_factory):
    tmp = tmp_path_factory.mktemp("repo")
    shutil.copytree(root / "data", tmp / "data")
    return report.run_pipeline(tmp), tmp


def test_header_fields(summary):
    s, _ = summary
    assert s["project"] == "alm-basel3-liquidity-engine"
    assert s["as_of"] == "2026-11-30"
    assert s["units"] == {"idr": "IDR bn", "usd": "USD mn", "rates": "decimal"}
    assert isinstance(s["data_gaps"], list) and s["data_gaps"]
    assert "generated_at" in s


def test_p3_contract_keys(summary):
    s, _ = summary
    for k in (
        "hqla_l1",
        "hqla_l2a",
        "hqla_l2b",
        "hqla_total_post_cap",
        "outflows",
        "inflows",
        "inflows_capped",
        "net_outflows",
        "lcr",
    ):
        assert k in s["lcr"], k
    for k in ("asf", "rsf", "nsfr", "asf_by_category", "rsf_by_category"):
        assert k in s["nsfr"], k
    for sc in s["stress_scenarios"]:
        for k in ("name", "lcr", "nsfr", "survival_days", "hqla_used"):
            assert k in sc, k
    assert {"lcr", "nsfr"} <= set(s["reported_vs_model"])


def test_internal_consistency(summary):
    s, _ = summary
    lcr = s["lcr"]
    assert lcr["lcr"] == pytest.approx(lcr["hqla_total_post_cap"] / lcr["net_outflows"])
    assert lcr["inflows_capped"] <= 0.75 * lcr["outflows"] + 1e-9
    assert lcr["net_outflows"] == pytest.approx(lcr["outflows"] - lcr["inflows_capped"])
    n = s["nsfr"]
    assert n["nsfr"] == pytest.approx(n["asf"] / n["rsf"])
    assert sum(n["asf_by_category"].values()) == pytest.approx(n["asf"])
    assert sum(n["rsf_by_category"].values()) == pytest.approx(n["rsf"])


def test_files_written_and_valid_json(summary):
    s, tmp = summary
    on_disk = json.loads((tmp / "outputs/summary.json").read_text())
    assert on_disk["lcr"]["lcr"] == s["lcr"]["lcr"]
    assert not any(k.startswith("_") for k in on_disk)
    for name in (
        "hqla_composition",
        "lcr_waterfall",
        "nsfr_asf_rsf",
        "stress_survival",
        "cfp_ladder",
    ):
        assert (tmp / "outputs/figures" / f"{name}.html").stat().st_size > 1000
