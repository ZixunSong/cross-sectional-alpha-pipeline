"""Out-of-sample evaluation metrics (not implemented).

Planned role: measure factor or model scores with information coefficient
(IC), quantile portfolio returns, turnover, and transaction costs.

The repository owner should write these calculations and any plots. There
are no evaluation results in this repository yet.
"""

from __future__ import annotations

from typing import Any


def information_coefficient(*args: Any, **kwargs: Any) -> Any:
    """Compute a cross-sectional information coefficient over time.

    TODO: correlate scores with subsequent returns on each date, using
    only out-of-sample scores. Decide whether to use Pearson or rank IC
    (or both) and document the choice.

    Raises:
        NotImplementedError: always, until the owner implements this.
    """
    raise NotImplementedError(
        "IC evaluation is not implemented. Write this in evaluation.py."
    )


def quantile_portfolios(*args: Any, **kwargs: Any) -> Any:
    """Build long/short or long-only quantile portfolios from scores.

    TODO: bucket names by score on each date, compute portfolio returns,
    and record membership. Use a point-in-time universe; do not include
    names that were not actually tradable on that date.

    Raises:
        NotImplementedError: always, until the owner implements this.
    """
    raise NotImplementedError(
        "Quantile portfolio evaluation is not implemented. Write this in evaluation.py."
    )


def turnover_and_costs(*args: Any, **kwargs: Any) -> Any:
    """Estimate portfolio turnover and apply transaction costs.

    TODO: measure period-to-period name and weight turnover and subtract
    a documented cost assumption. Report results with and without costs.

    Raises:
        NotImplementedError: always, until the owner implements this.
    """
    raise NotImplementedError(
        "Turnover and cost evaluation is not implemented. Write this in evaluation.py."
    )
