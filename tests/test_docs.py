"""The feature dictionary must stay complete and current."""

import importlib.util
from pathlib import Path

import pandas as pd

from hammerlane.engineering import BASICS, SPECS
from hammerlane.features import BASE_SPECS, assemble

ROOT = Path(__file__).resolve().parents[1]


def test_every_base_feature_is_described_once():
    names = [s.name for s in BASE_SPECS]
    safety = [f"{b}_{part}" for b in BASICS for part in ("insp_w_viol", "measure", "ac")]
    assert len(names) == len(set(names)) == 29
    assert set(safety) <= set(names)
    assert not set(names) & {s.name for s in SPECS}
    assert all(s.meaning and s.formula for s in (*BASE_SPECS, *SPECS))


def test_assembled_columns_are_all_described(census, scores, as_of):
    none = pd.DataFrame({"dot_number": [], "crashes": []})
    X, _ = assemble(census, scores, none, none, as_of, digit=7)
    assert set(X.columns) <= {s.name for s in BASE_SPECS}


def test_feature_dictionary_is_up_to_date():
    path = ROOT / "scripts" / "make_feature_docs.py"
    spec = importlib.util.spec_from_file_location("make_feature_docs", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    saved = (ROOT / "docs" / "features.md").read_text(encoding="utf-8")
    assert saved == module.render(), "run python scripts/make_feature_docs.py"
