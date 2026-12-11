"""Persistent attempt budgets and reported provider token/cost accounting.

Reserve before invocation: crashes and failed commands consume their reservation.
This is an accounting limit, not an OS sandbox or provider token/cost limit.
"""
import json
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
        if resume:
            self.state = json.loads(self.path.read_text())
            if self.state.get("identity") != identity or self.state.get("limits") != limits:
                raise ValueError("budget identity changed")
            events = self.state["events"]
            if not isinstance(events, list) or any(
                not isinstance(e, dict) or e.get("kind") not in limits or type(e.get("sequence")) is not int or e["sequence"] != i
                or not isinstance(e.get("stage"), str) or not e["stage"].strip()
                for i, e in enumerate(events, 1)
            ):
                raise ValueError("invalid budget ledger")
            if any(self.used(k) > v for k, v in limits.items()):
                raise ValueError("budget ledger exceeds limits")
        else:
            if self.path.exists():
                raise ValueError("budget already exists")
            self.state = {"identity": identity, "limits": self.limits, "events": []}
            write_state(self.path, self.state)

    def used(self, kind):
        return sum(e["kind"] == kind for e in self.state["events"])

    def reserve(self, kind, stage):
        if kind not in self.limits or not isinstance(stage, str) or not stage.strip():
            raise ValueError("invalid budget reservation")
        if self.used(kind) >= self.limits[kind]:
            raise BudgetExceeded("global " + kind + " attempt budget exhausted")
        events = self.state["events"]
        updated = {**self.state, "events": events + [{"sequence": len(events) + 1,
                                                       "kind": kind, "stage": stage}]}
        write_state(self.path, updated)
        self.state = updated

    def summary(self):
        return {k: {"limit": v, "used": used, "remaining": v-used}
                for k, v in self.limits.items() for used in (self.used(k),)}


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
