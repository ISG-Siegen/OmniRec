import gzip
from pathlib import Path

from omnirec.data_loaders.gowalla import Gowalla


def test_load_returns_check_ins_without_ratings(tmp_path: Path) -> None:
    rows = [
        "0\t2010-10-19T23:55:27Z\t30.23\t-97.79\t22847",
        "1\t2010-10-18T22:17:43Z\t30.26\t-97.76\t420315",
    ]
    with gzip.open(tmp_path / "loc-gowalla_totalCheckins.txt.gz", "wt") as gz:
        gz.write("\n".join(rows) + "\n")

    df = Gowalla.load(tmp_path, "Gowalla")

    assert list(df.columns) == ["user", "item", "timestamp"]
    assert df["item"].tolist() == [22847, 420315]
