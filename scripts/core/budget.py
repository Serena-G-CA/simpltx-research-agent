"""Persistent attempt budgets and reported provider token/cost accounting.

Reserve before invocation: crashes and failed commands consume their reservation.
This is an accounting limit, not an OS sandbox or provider token/cost limit.
"""
import json
from collections import Counter
from decimal import Decimal, InvalidOperation
from pathlib import Path
from scripts.core.project import write_state

class BudgetExceeded(RuntimeError):
    pass

class RunBudget:
    def __init__(self, path, limits, identity, resume=False):
        self.path = Path(path)
        if (not isinstance(limits, dict) or set(limits) != {"model", "experiment", "candidate"}
                or any(type(v) is not int or v < 1 for v in limits.values())):
            raise ValueError("positive integer limits for model, experiment and candidate required")
        self.limits = dict(limits)
        self.identity = identity
        self._counts = Counter()
        if resume:
            self.state = json.loads(self.path.read_text())
            if not isinstance(self.state, dict):
                raise ValueError("invalid budget ledger")
            if self.state.get("identity") != identity or self.state.get("limits") != limits:
                raise ValueError("budget identity changed")
            events = self.state.get("events")
            if not isinstance(events, list) or any(
                not isinstance(e, dict) or not isinstance(e.get("kind"), str) or e["kind"] not in limits
                 or type(e.get("sequence")) is not int or e["sequence"] != i
                or not isinstance(e.get("stage"), str) or not e["stage"].strip()
                for i, e in enumerate(events, 1)
            ):
                raise ValueError("invalid budget ledger")
            self._counts.update(e["kind"] for e in events)
            if any(self.used(k) > v for k, v in limits.items()):
                raise ValueError("budget ledger exceeds limits")
        else:
            if self.path.exists():
                raise ValueError("budget already exists")
            self.state = {"identity": identity, "limits": self.limits, "events": []}
            write_state(self.path, self.state)

    def used(self, kind):
        return self._counts[kind]

    def reserve(self, kind, stage):
        if not isinstance(kind, str) or kind not in self.limits or not isinstance(stage, str) or not stage.strip():
            raise ValueError("invalid budget reservation")
        if self.used(kind) >= self.limits[kind]:
            raise BudgetExceeded("global " + kind + " attempt budget exhausted")
        events = self.state["events"]
        updated = {**self.state, "events": events + [{"sequence": len(events) + 1,
                                                       "kind": kind, "stage": stage}]}
        write_state(self.path, updated)
        self.state = updated
        self._counts[kind] += 1

    def summary(self):
        return {k: {"limit": v, "used": self.used(k), "remaining": v-self.used(k)}
                for k, v in self.limits.items()}


def account(usage, input_rate, output_rate):
    if not isinstance(usage,dict):
        return {"status":"UNKNOWN","cost_usd":None}
    counts=[usage.get("prompt_tokens"),usage.get("completion_tokens")]
    if any(type(x) is not int or x<0 for x in counts):
        return {"status":"UNKNOWN","cost_usd":None}
    result={"status":"REPORTED","input_tokens":counts[0],"output_tokens":counts[1],"cost_usd":None}
    if input_rate is None or output_rate is None:
        return result
    try:
        rates = [Decimal(str(x)) for x in (input_rate, output_rate)]
    except (InvalidOperation, ValueError) as exc:
        raise ValueError("finite nonnegative USD per million rates required") from exc
    if any(not x.is_finite() or x<0 for x in rates):
        raise ValueError("finite nonnegative USD per million rates required")
    result["cost_usd"]=str(sum(r*n for r,n in zip(rates,counts))/Decimal(1000000))
    return result

def record(path, row):
    path=Path(path)
    rows=json.loads(path.read_text()) if path.exists() else []
    if not isinstance(rows,list):
        raise ValueError("invalid usage ledger")
    rows.append(row)
    write_state(path,rows)
