"""The eval scores each document under ITS product schema (schema/products.json), never under a
single default. Regression for the harness/scoring paths that used to construct termsheet_v1."""
import inspect
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from coherence_gate import normalize
from coherence_gate.config import load_config
from coherence_gate.eval import scoring
from coherence_gate.pipeline import DocumentResult, RunContext
from coherence_gate.schema_loader import all_schemas, schema_for
from coherence_gate.types import Family, FindingType
from tests.test_fixtures_reproduce_manifest import GOLDEN, as_written, run_doc


def _ctx():
    return SimpleNamespace(run_id="t", out_dir=Path("/nonexistent"), config=load_config(), schemas=all_schemas(),
                           source="txt", tracer=SimpleNamespace(lines=[]))


def _result(entry) -> DocumentResult:
    sc = schema_for(entry["product_type"])
    truth = json.loads((GOLDEN / entry["truth"]).read_text())
    findings, lane, merged = run_doc(entry)
    exts = {fam: as_written(truth, Family(fam), sc) for fam in ("gemini", "claude")}
    return DocumentResult(doc_id=entry["id"], sha256="", trade_id=entry["trade_id"], extractions=exts,
                          normalized={fam: normalize.normalize_extraction(e, sc) for fam, e in exts.items()},
                          merged={k: {"agree": m.agree} for k, m in merged.items()}, booking={},
                          findings=list(findings.values()), document_lane=lane, product_type=entry["product_type"])


def test_option_document_scores_under_option_schema():
    manifest = json.loads((GOLDEN / "manifest.json").read_text())
    entry = next(d for d in manifest["documents"] if d.get("product_type") == "otc_option" and d.get("clean_control"))
    ev = scoring.score({"documents": [entry]}, {entry["id"]: _result(entry)}, _ctx(), GOLDEN)
    n = len(schema_for("otc_option").comparison_keys)
    assert n == 28, "option schema drives the denominator, not the 26-key note schema"
    for fam, rate in ev.extraction_accuracy.items():
        assert (rate.hit, rate.n) == (n, n), f"{fam}: {rate.hit}/{rate.n}"
    # clean-field denominator = every performed check under the option schema: its 28 fields, its
    # rel:premium_arithmetic relation and the evaluated ref:* claims (NOT_EVALUABLE checks are excluded)
    findings = _result(entry).findings
    performed = sum(1 for f in findings if f.type is not FindingType.NOT_EVALUABLE)
    assert performed > n + 1
    assert ev.by_product == {"otc_option": {"docs": 1, "planted": 0, "catch": 0, "clean_fields": performed, "false_flags": 0}}


def test_truth_canonicalization_has_no_default_schema():
    # premium_pct exists only in option_v1; under the note schema it is a KeyError, which is why
    # the scorer must be handed the document's schema rather than defaulting to termsheet_v1.
    with pytest.raises(KeyError):
        scoring._canon_truth("premium_pct", 4.15, schema_for("note"))
    assert scoring._canon_truth("premium_pct", 4.15, schema_for("otc_option")) == normalize.norm_decimal("4.15")
    assert inspect.signature(scoring._canon_truth).parameters["schema"].default is inspect.Parameter.empty
    assert inspect.signature(scoring._truth_equal).parameters["schema"].default is inspect.Parameter.empty


def test_run_context_carries_only_the_product_registry():
    assert "schema" not in RunContext.__dataclass_fields__
    assert set(RunContext.__dataclass_fields__["schemas"].default_factory()) == {"note", "otc_option"}
