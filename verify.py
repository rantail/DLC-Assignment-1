"""Offline consistency checks. No dataset, network, model fitting or test rescoring."""
import json
from pathlib import Path
import numpy as np
import pandas as pd

root = Path(__file__).resolve().parent
def table(name):
    return pd.read_csv(root / "results" / (name + ".csv"), index_col=0)

notebook = json.loads((root / "Detection.ipynb").read_text(encoding="utf8"))
code = [c for c in notebook["cells"] if c["cell_type"] == "code"]
assert all(c["execution_count"] and c["outputs"] for c in code)
assert all(o["output_type"] != "error" for c in code for o in c["outputs"])
assert all(a["execution_count"] < b["execution_count"] for a,b in zip(code,code[1:]))
print(len(code), "executed code cells, ordered and free of errors")

sizes = table("finalsizes")
raw_total = table("labels").Total.sum()
with np.load(root / "splits.npz") as parts:
    assert set(parts.files) == set(sizes.columns)
    indices = np.concatenate(list(parts.values()))
    assert 0 <= indices.min() and indices.max() < raw_total
    assert len(np.unique(indices)) == len(indices)
    for key, ids in parts.items():
        assert len(ids) == sizes.loc["Total", key] == sizes[key].iloc[:-1].sum()
print(len(indices), "unique manifest indices across all splits")

test, val = table("test"), table("validation")
winner = val.val_AP.idxmax()
families = table("recall")
assert families.total.sum() == sizes.loc["Total","test"] - sizes.loc["BENIGN","test"]
assert (families.hits + families.missed == families.total).all()
assert np.isclose(families.hits.sum()/families.total.sum(),test.loc[winner,"recall"])
assert np.allclose(2*test.precision*test.recall/(test.precision+test.recall),test.F1)
assert np.allclose(test.loc["HGB"],table("comparison").clean.reindex(test.columns))
assert np.allclose(test.loc[test.index.str.startswith("MLP")].agg(["mean","std"]),
                   table("seed_summary"))
print("Metrics reconcile. Validation winner:",winner)
print("Expected daily false alarms at test mix:",
      round(test.loc[winner,"FPR"]*sizes.loc["BENIGN","test"]/sizes.loc["Total","test"]*1e6))

