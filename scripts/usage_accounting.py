"""Account for reported provider tokens at operator-supplied rates, not guessed tariffs."""
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path
try:
    from .project import write_state
except ImportError:
    from project import write_state

def account(usage, input_rate, output_rate):
    if not isinstance(usage,dict):
        return {"status":"UNKNOWN","cost_usd":None}
    counts=[usage.get("prompt_tokens"),usage.get("completion_tokens")]
    if any(type(x) is not int or x<0 for x in counts):
        return {"status":"UNKNOWN","cost_usd":None}
    result={"status":"REPORTED","input_tokens":counts[0],"output_tokens":counts[1],"cost_usd":None}
    if input_rate is None or output_rate is None:
        return result
    rates=[Decimal(str(x)) for x in (input_rate,output_rate)]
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
