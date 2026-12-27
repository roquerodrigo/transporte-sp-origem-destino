"""Writing the observed trips out as Parquet and CSV."""

from __future__ import annotations

import logging

import pyarrow as pa
import pyarrow.parquet as pq

from transporte_sp_od.config import settings
from transporte_sp_od.export.projection import to_wgs84

log = logging.getLogger(__name__)


def write_flows(arcs: list[dict], summary: dict, stem: str = "fluxos") -> None:
    """The observed OD trips, as Parquet and CSV.

    Each row is one trip: its real origin and destination in WGS84, the OD zones, the
    destination motive and the daily trips it stands for. Parquet (zstd) is the compact analyst
    form; CSV the universal one. Coordinates come in from the survey CRS, are reprojected once
    in a single batch, and are rounded to five decimals (~1 m).
    """
    settings.dist_dir.mkdir(parents=True, exist_ok=True)

    import numpy as np

    def wgs(key_x: str, key_y: str) -> tuple[list[float], list[float]]:
        lon, lat = to_wgs84.transform(
            np.fromiter((a[key_x] for a in arcs), dtype=float),
            np.fromiter((a[key_y] for a in arcs), dtype=float),
        )
        return np.round(lon, 5).tolist(), np.round(lat, 5).tolist()

    o_lon, o_lat = wgs("ox", "oy")
    d_lon, d_lat = wgs("dx", "dy")

    table = pa.table(
        {
            "origin_zone": [a["origin_zone"] for a in arcs],
            "dest_zone": [a["dest_zone"] for a in arcs],
            "motive": [a["motive"] for a in arcs],
            "motive_name": [a["motive_name"] for a in arcs],
            "trips": [a["weight"] for a in arcs],
            "o_lon": o_lon,
            "o_lat": o_lat,
            "d_lon": d_lon,
            "d_lat": d_lat,
        }
    )
    pq.write_table(table, settings.dist_dir / f"{stem}.parquet", compression="zstd")
    _write_csv(settings.dist_dir / f"{stem}.csv", table)
    log.info(
        "wrote %s.parquet and %s.csv (%d trips, %d trips/day)",
        stem,
        stem,
        len(arcs),
        summary["trips"],
    )


def _write_csv(path, table: pa.Table) -> None:
    import csv

    columns = table.column_names
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(columns)
        writer.writerows(zip(*(table.column(c).to_pylist() for c in columns), strict=True))
