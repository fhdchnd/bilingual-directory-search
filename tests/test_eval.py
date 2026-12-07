import importlib.util
from pathlib import Path


def test_retrieval_eval_meets_floor():
    p = Path(__file__).resolve().parents[1] / "eval" / "run_eval.py"
    spec = importlib.util.spec_from_file_location("run_eval", p)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    res = m.evaluate()
    assert res["recall@3"] >= 0.95, res["misses"]
    assert res["mrr"] >= 0.9
