"""Energy totals integrated from power samples. Pure logic, no Home Assistant imports.

The cloud reports no counting energy values for the battery and PV, only power. The totals are
therefore estimates: trapezoidal integration over consecutive samples. The sampling error of the
poll interval remains.
"""

from __future__ import annotations

import math
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from typing import Any

# A longer gap between two samples is not integrated: the power in between is unknown.
MAX_GAP_S = 180
KWH_PER_WS = 1 / 3600000

# The PV energy total is the sum of these four channels, not solarInputPower: summing in a field
# whose meaning is not confirmed would integrate unconfirmed values. Channels 1 and 3 matched the
# app; channels 2 and 4 read 0 W and are not yet compared at a non-zero value.
PV_CHANNEL_KEYS: tuple[str, ...] = (
    "sf_pv1_power_w",
    "sf_pv2_power_w",
    "sf_pv3_power_w",
    "sf_pv4_power_w",
)


@dataclass
class _Channel:
    kwh: float = 0.0
    last_s: float | None = None
    last_w: float = 0.0


class EnergyTotals:
    """Energy sums in kWh per device and channel. A sum never decreases."""

    def __init__(self) -> None:
        self._channels: dict[tuple[str, str], _Channel] = {}

    def total(self, device_key: str, channel: str) -> float:
        state = self._channels.get((device_key, channel))
        return state.kwh if state is not None else 0.0

    def update(
        self,
        device_key: str,
        channel: str,
        power_w: float,
        now_s: float,
        max_gap_s: float = MAX_GAP_S,
    ) -> None:
        power = power_w if math.isfinite(power_w) and power_w > 0 else 0.0
        state = self._channels.setdefault((device_key, channel), _Channel())
        if state.last_s is not None:
            gap_s = now_s - state.last_s
            if 0 < gap_s <= max_gap_s:
                state.kwh += (state.last_w + power) / 2 * gap_s * KWH_PER_WS
        state.last_s = now_s
        state.last_w = power

    def to_dict(self) -> dict[str, dict[str, dict[str, float | None]]]:
        data: dict[str, dict[str, dict[str, float | None]]] = {}
        for (device_key, channel), state in self._channels.items():
            data.setdefault(device_key, {})[channel] = {
                "kwh": state.kwh,
                "last_s": state.last_s,
                "last_w": state.last_w,
            }
        return data

    @classmethod
    def from_dict(cls, data: Any) -> EnergyTotals:
        totals = cls()
        try:
            for device_key, channels in data.items():
                for channel, fields in channels.items():
                    last_s = fields["last_s"]
                    totals._channels[(device_key, channel)] = _Channel(
                        kwh=_amount(fields["kwh"]),
                        last_s=None if last_s is None else _number(last_s),
                        last_w=_amount(fields["last_w"]),
                    )
        except (AttributeError, KeyError, TypeError) as err:
            raise ValueError("malformed energy totals") from err
        return totals


def summed_power_w(readings: Mapping[str, object], keys: Iterable[str]) -> float | None:
    """Sum of the power readings under the given keys, in W.

    A missing reading counts as 0 W. Returns None if none of the keys has a reading, so that
    nothing is integrated and no value is invented. Negative readings count as 0 W, as in update.
    """
    values = [readings.get(key) for key in keys]
    present = [max(value, 0.0) for value in values if isinstance(value, float)]
    return sum(present) if present else None


def _number(value: Any) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError("expected a finite number")
    return float(value)


def _amount(value: Any) -> float:
    number = _number(value)
    if number < 0:
        raise ValueError("expected a non-negative number")
    return number
