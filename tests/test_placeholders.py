"""Placeholder tests for work that is not implemented yet.

These tests are marked skipped on purpose so that a test run on the
scaffold stays honest: there are no factor, model, or backtest results
to assert.
"""

import pytest

from alpha_pipeline.backtest import run_walk_forward
from alpha_pipeline.evaluation import information_coefficient
from alpha_pipeline.factors import build_factor_panel
from alpha_pipeline.models import fit_regularised_regression


@pytest.mark.skip(reason="Factor construction is not implemented yet.")
def test_factor_construction_placeholder() -> None:
    panel = build_factor_panel()
    assert panel is not None


@pytest.mark.skip(reason="Predictive models are not implemented yet.")
def test_model_fit_placeholder() -> None:
    model = fit_regularised_regression()
    assert model is not None


@pytest.mark.skip(reason="Walk-forward evaluation is not implemented yet.")
def test_walk_forward_and_ic_placeholder() -> None:
    scores = run_walk_forward()
    ic = information_coefficient(scores)
    assert ic is not None
