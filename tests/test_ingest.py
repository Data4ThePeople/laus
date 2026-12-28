import pandas as pd

from lfd.ingest import drop_partial_latest


def _panel(counts, n=20):
    rows = [(f"{i:05d}", d, 100.0 if i < k else None)
            for d, k in counts.items() for i in range(n)]
    return pd.DataFrame(rows, columns=["fips", "date", "labor_force"]).assign(
        date=lambda x: pd.to_datetime(x.date))


def test_newest_month_with_few_counties_is_dropped():
    out = drop_partial_latest(_panel({"2026-09": 20, "2026-10": 20, "2026-11": 2}))
    assert out.date.max() == pd.Timestamp("2026-10-01")


def test_full_newest_month_and_older_gaps_are_kept():
    p = _panel({"2026-08": 20, "2026-09": 1, "2026-10": 19})
    assert len(drop_partial_latest(p)) == len(p)
