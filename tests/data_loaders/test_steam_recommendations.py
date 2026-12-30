import zipfile
from pathlib import Path

from omnirec.data_loaders.steam_recommendations import SteamRecommendations

CSV = """app_id,helpful,funny,date,is_recommended,hours,user_id,review_id
400,0,0,2022-12-12,true,36.3,51580,0
4000,0,0,2022-12-13,false,11.5,51580,1
400,0,0,2022-12-14,true,3.0,2586,2
"""


def test_load_keeps_positive_reviews_without_rating(tmp_path: Path) -> None:
    with zipfile.ZipFile(tmp_path / "archive.zip", "w") as zipf:
        zipf.writestr("recommendations.csv", CSV)

    df = SteamRecommendations.load(tmp_path, "SteamRecommendations")

    assert sorted(df.columns) == ["item", "timestamp", "user"]
    assert df["user"].tolist() == [51580, 2586]
    assert df["item"].tolist() == [400, 400]
