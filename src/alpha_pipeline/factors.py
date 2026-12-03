"""Factor construction (not implemented).

Planned role: turn SQL-managed market data into a cross-sectional factor
matrix, with explicit lags so that features at date t do not use future
information.

The repository owner should write the factor definitions and any
neutralisation, winsorisation, or standardisation here.
"""

from __future__ import annotations

from typing import Any


def build_factor_panel(*args: Any, **kwargs: Any) -> Any:
    """Build a date-by-ticker panel of factor values.

    TODO: load prices (and any other inputs) from the database; compute
    factors; apply a lag so that the factor for trading date t is known
    before the return it is used to forecast; return a structured panel.

    Raises:
        NotImplementedError: always, until the owner implements this.
    """
    raise NotImplementedError(
        "Factor construction is not implemented. Write this in factors.py."
    )


def lag_to_avoid_lookahead(*args: Any, **kwargs: Any) -> Any:
    """Shift features so they are only used after they would have been known.

    TODO: define the information timestamp of each factor and lag
    accordingly. Check this carefully; it is a common source of look-ahead
    bias.

    Raises:
        NotImplementedError: always, until the owner implements this.
    """
    raise NotImplementedError(
        "Feature lagging is not implemented. Write this in factors.py."
    )
