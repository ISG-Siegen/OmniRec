import importlib
import sys
from types import ModuleType, SimpleNamespace
from unittest.mock import MagicMock

import numpy as np
import pandas as pd
import pytest

STUBBED = [
    "torch",
    "recbole",
    "recbole.config",
    "recbole.data",
    "recbole.data.interaction",
    "recbole.quick_start",
    "recbole.trainer",
    "recbole.trainer.trainer",
    "recbole.utils",
    "recbole.utils.case_study",
]


class Tensor:
    def __init__(self, values):
        self.values = values

    def cpu(self):
        return self

    def numpy(self):
        return np.array(self.values)


@pytest.fixture
def runner_module(monkeypatch: pytest.MonkeyPatch) -> ModuleType:
    for name in STUBBED:
        monkeypatch.setitem(sys.modules, name, MagicMock())
    monkeypatch.delitem(sys.modules, "omnirec_runner.recbole_runner", raising=False)
    module = importlib.import_module("omnirec_runner.recbole_runner")
    yield module
    sys.modules.pop("omnirec_runner.recbole_runner", None)


def test_predict_skips_masked_items(runner_module: ModuleType) -> None:
    # A user with two unseen items: the rest of the top k is padding (id 0)
    # and already seen items, all scored -inf.
    top_scores = Tensor([[0.9, 0.4, -np.inf, -np.inf]])
    top_ids = Tensor([[2, 3, 0, 1]])
    runner_module.full_sort_topk = lambda *args, **kwargs: (top_scores, top_ids)
    tokens = np.array(["[PAD]", "10", "20", "30"])
    runner = SimpleNamespace(
        train=pd.DataFrame(columns=["user", "item"]),
        uid_series=[1],
        model=None,
        test_data=None,
        recommendation_n=4,
        config={"device": "cpu"},
        dataset=SimpleNamespace(
            id2token=lambda field, ids: (
                tokens[np.array(ids)] if field == "item_id" else np.array(["7"] * len(ids))
            )
        ),
    )

    result = runner_module.RecBole.predict(runner)

    assert result["item"] == [20, 30]
    assert result["rank"] == [1, 2]
