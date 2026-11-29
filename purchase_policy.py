"""Hysteresis for optional operator purchases; no UI or game input dependencies."""
from dataclasses import dataclass
import math

LOW_BALANCE = 20
RESUME_BALANCE = 40
BALANCE_CONFIDENCE = .90


@dataclass
class PurchasePolicy:
    restricted: bool = False
    valid: bool = False
    balance: int | None = None

    def observe(self, value, confidence=0.):
        try:
            reliable = type(value) is int and value >= 0 and math.isfinite(confidence) and confidence >= BALANCE_CONFIDENCE
        except TypeError:
            reliable = False
        self.valid = reliable
        if not reliable:
            return
        self.balance = value
        if value < LOW_BALANCE:
            self.restricted = True
        elif value >= RESUME_BALANCE:
            self.restricted = False

    def allows(self, target):
        return target.is_wuyou or (self.valid and not self.restricted)

    @property
    def mode(self):
        return 'unknown' if not self.valid else 'restricted' if self.restricted else 'normal'

    @property
    def caption(self):
        first = {'unknown': '余额未确认：暂只购买乌有',
                 'restricted': '资金保护中：仅购买乌有',
                 'normal': '正常购买已启用目标'}[self.mode]
        return first+'\n低于20限制其他干员，达到40恢复。'
