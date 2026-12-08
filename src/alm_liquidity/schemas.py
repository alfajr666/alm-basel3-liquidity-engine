"""Pydantic v2 models validating the processed inputs (data/processed/*.json)."""

from typing import Dict, List, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator

Provenance = Literal["disclosed", "derived"]
BUCKET_KEYS = {"no_maturity", "lt_6m", "6m_to_1y", "ge_1y"}


class FlowRow(BaseModel):
    """One LCR template line, IDR bn."""

    model_config = ConfigDict(extra="forbid")

    code: str
    label: str
    category: str
    unweighted_idr_bn: float = Field(ge=0)
    weighted_idr_bn: float = Field(ge=0)
    implied_rate_dec: Optional[float] = Field(default=None, ge=0, le=1.0000001)
    provenance: Provenance = "disclosed"

    @model_validator(mode="after")
    def _rate_consistent(self):
        if self.unweighted_idr_bn > 0 and self.weighted_idr_bn > self.unweighted_idr_bn * 1.000001:
            raise ValueError(f"{self.code}: weighted exceeds unweighted")
        return self


class LcrTemplate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    hqla_total_idr_bn: float = Field(gt=0)
    outflows: List[FlowRow]
    inflows: List[FlowRow]
    disclosed_outflows_weighted_idr_bn: float = Field(gt=0)
    disclosed_inflows_weighted_idr_bn: float = Field(ge=0)
    disclosed_net_outflows_idr_bn: float = Field(gt=0)
    disclosed_lcr_dec: float = Field(gt=0)


class NsfrRow(BaseModel):
    model_config = ConfigDict(extra="forbid")

    category: str
    kind: Literal["factor", "passthrough"]
    buckets_idr_bn: Dict[str, float] = Field(default_factory=dict)
    weighted_disclosed_idr_bn: float = Field(ge=0)
    provenance: Provenance = "disclosed"

    @model_validator(mode="after")
    def _buckets(self):
        if not set(self.buckets_idr_bn) <= BUCKET_KEYS:
            raise ValueError(f"{self.category}: unknown bucket keys")
        if any(v < 0 for v in self.buckets_idr_bn.values()):
            raise ValueError(f"{self.category}: negative bucket amount")
        if self.kind == "factor" and not self.buckets_idr_bn:
            raise ValueError(f"{self.category}: factor row needs buckets")
        return self


class NsfrTemplate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    asf_rows: List[NsfrRow]
    rsf_rows: List[NsfrRow]
    disclosed_asf_idr_bn: float = Field(gt=0)
    disclosed_rsf_idr_bn: float = Field(gt=0)
    disclosed_nsfr_dec: float = Field(gt=0)
    derived_fi_cb_funding_lt_6m_idr_bn: float = Field(ge=0)


class HqlaComposition(BaseModel):
    """Consolidated HQLA composition as published (shares of total HQLA)."""

    model_config = ConfigDict(extra="forbid")

    government_securities_share_dec: float = Field(gt=0, lt=1)
    bi_placements_share_dec: float = Field(gt=0, lt=1)
    residual_share_dec: float = Field(gt=0, lt=1)
    note: str

    @model_validator(mode="after")
    def _sum(self):
        total = (
            self.government_securities_share_dec
            + self.bi_placements_share_dec
            + self.residual_share_dec
        )
        if abs(total - 1.0) > 1e-9:
            raise ValueError("composition shares must sum to 1")
        return self


class BalanceSheet(BaseModel):
    model_config = ConfigDict(extra="forbid")

    total_assets_idr_bn: float = Field(gt=0)
    deposits_demand_idr_bn: float = Field(gt=0)
    deposits_savings_idr_bn: float = Field(gt=0)
    deposits_time_idr_bn: float = Field(gt=0)

    @property
    def deposits_total_idr_bn(self) -> float:
        return (
            self.deposits_demand_idr_bn + self.deposits_savings_idr_bn + self.deposits_time_idr_bn
        )


class BankDataset(BaseModel):
    model_config = ConfigDict(extra="forbid")

    bank: str
    basis: Literal["bank_only", "consolidated"]
    as_of: str
    units: str
    lcr: LcrTemplate
    nsfr: NsfrTemplate
    hqla_composition_consolidated: HqlaComposition
    balance_sheet: BalanceSheet
    consolidated_check: Dict[str, float]


class StressScenarioSpec(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str
    large_depositor_share_of_corp_deposits_dec: float = Field(ge=0, le=1)
    large_depositor_withdrawal_dec: float = Field(ge=0, le=1)
    sbn_mtm_haircut_dec: float = Field(ge=0, lt=1)
    retail_runoff_multiplier: float = Field(ge=1)
    facility_runoff_multiplier: float = Field(ge=1)
    daily_decay_rho: float = Field(gt=0, lt=1)


class CfpSpec(BaseModel):
    model_config = ConfigDict(extra="forbid")

    repo_share_of_sbn_holdings_dec: float = Field(ge=0, le=1)
    repo_haircut_dec: float = Field(ge=0, lt=1)
    loan_renewal_cut_share_dec: float = Field(ge=0, le=1)
    td_valas_mobilisation_idr_bn: float = Field(ge=0)
    td_valas_tenor: Literal["6m_to_1y", "ge_1y"]


class StressAssumptions(BaseModel):
    model_config = ConfigDict(extra="forbid")

    banner: str
    horizon_days: int = Field(gt=0)
    survival_cap_days: int = Field(gt=0)
    scenarios: List[StressScenarioSpec]
    cfp: CfpSpec
    provenance: Optional[dict] = None
