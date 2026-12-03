"""Predictive models (not implemented).

Planned role: fit regularised regression and/or gradient boosting models
that map lagged factors to subsequent cross-sectional returns, trained
only on data available at each walk-forward step.

The repository owner should write fitting, prediction, and any
hyper-parameter rules here. Do not train on the evaluation period.
"""

from __future__ import annotations

from typing import Any


def fit_regularised_regression(*args: Any, **kwargs: Any) -> Any:
    """Fit a regularised linear model on a training window.

    TODO: choose the regularisation (for example ridge or lasso), fit only
    on the training dates of the current walk-forward fold, and return a
    fitted model object.

    Raises:
        NotImplementedError: always, until the owner implements this.
    """
    raise NotImplementedError(
        "Regularised regression is not implemented. Write this in models.py."
    )


def fit_gradient_boosting(*args: Any, **kwargs: Any) -> Any:
    """Fit a gradient boosting model on a training window.

    TODO: fit only on the training dates of the current walk-forward fold.
    Record the training cut-off date with the model.

    Raises:
        NotImplementedError: always, until the owner implements this.
    """
    raise NotImplementedError(
        "Gradient boosting is not implemented. Write this in models.py."
    )


def predict_scores(*args: Any, **kwargs: Any) -> Any:
    """Predict cross-sectional scores for dates after the training cut-off.

    TODO: apply a fitted model to lagged features for the out-of-sample
    dates of the current fold. Features must not include those dates'
    realised forward returns.

    Raises:
        NotImplementedError: always, until the owner implements this.
    """
    raise NotImplementedError(
        "Model prediction is not implemented. Write this in models.py."
    )
