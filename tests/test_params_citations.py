from alm_liquidity import params


def test_every_parameter_has_citation_and_url():
    cited = params.all_cited_parameters()
    assert len(cited) > 30
    for name, (_, cite, url) in cited.items():
        assert cite.strip(), name
        assert url.startswith("https://"), name


def test_headline_regulatory_values():
    assert params.L2_CAP_SHARE.value == 0.40
    assert params.L2B_CAP_SHARE.value == 0.15
    assert params.INFLOW_CAP_SHARE.value == 0.75
    assert params.HAIRCUT["L2A"].value == 0.15
    assert params.HAIRCUT["L2B_RMBS"].value == 0.25
    assert params.HAIRCUT["L2B_OTHER"].value == 0.50
    assert params.LCR_MINIMUM.value == 1.0 and params.NSFR_MINIMUM.value == 1.0


def test_runoff_ranges_are_ordered():
    for table in (params.RUNOFF, params.INFLOW):
        for k, (lo, hi, cite) in table.items():
            assert 0.0 <= lo <= hi <= 1.0, k
            assert cite.startswith("POJK"), k
