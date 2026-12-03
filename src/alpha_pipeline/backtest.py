"""Walk-forward backtest loop (not implemented).

Planned role: roll a training window forward through time, produce
out-of-sample scores, and hand them to the evaluation layer.

The repository owner should write the fold schedule and the rule that
keeps training data strictly before each test date.
"""

from __future__ import annotations

from typing import Any


def run_walk_forward(*args: Any, **kwargs: Any) -> Any:
    """Run a walk-forward out-of-sample loop over dates.

    TODO: define training and test windows; fit models only on the
    training window; emit scores for the next test period; do not refit
    using test-period returns before those returns would have been known.

    Raises:
        NotImplementedError: always, until the owner implements this.
    """
    raise NotImplementedError(
        "Walk-forward backtesting is not implemented. Write this in backtest.py."
    )
