import gzip
from pathlib import Path

import pandas as pd
import pytest

from omnirec.data_loaders.beer import Beer
from omnirec.data_variants import RawData
from omnirec.preprocess.feedback_conversion import MakeImplicit
from omnirec.recsys_data_set import DatasetMeta, RecSysDataSet

RATINGS = {
    "BeerAdvocate": (["4.5", "3.0", "2.5"], [4.5, 3.0, 2.5]),
    # Only the numerator of RateBeer ratings is kept, so "13/20" becomes 13.
    "RateBeer": (["4/5", "13/20", "2/5"], [4.0, 13.0, 2.0]),
}


def write_raw(source_dir: Path, name: str, ratings: list[str]) -> None:
    with gzip.open(source_dir / f"{name.lower()}.json.gz", "wt") as gz:
        for i, rating in enumerate(ratings):
            review = {
                "beer/name": f"Beer {i}",
                "beer/beerId": str(100 + i),
                "review/overall": rating,
                "review/time": str(1_200_000_000 + i),
                "review/profileName": f"user{i}",
                "review/text": "Pours a dark amber.",
            }
            gz.write(repr(review) + "\n")


@pytest.mark.parametrize("name", RATINGS)
def test_load_returns_numeric_ratings(tmp_path: Path, name: str) -> None:
    raw, expected = RATINGS[name]
    write_raw(tmp_path, name, raw)

    df = Beer.load(tmp_path, name)

    assert pd.api.types.is_numeric_dtype(df["rating"])
    assert df["rating"].tolist() == expected


@pytest.mark.parametrize("name", RATINGS)
def test_make_implicit_with_int_threshold(tmp_path: Path, name: str) -> None:
    raw, _ = RATINGS[name]
    write_raw(tmp_path, name, raw)
    dataset = RecSysDataSet(RawData(Beer.load(tmp_path, name)), DatasetMeta(name=name))

    result = MakeImplicit(3).process(dataset)

    assert result._data.df["item"].tolist() == ["100", "101"]
