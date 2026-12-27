"""Writing the demand point layers out.

Each layer has two forms: a Parquet with the survey-CRS coordinates, and a GeoJSON in WGS84 for
the map's weighted heatmap.
"""

from __future__ import annotations

import pyarrow as pa
import pyarrow.parquet as pq

from transporte_sp_od.config import settings
from transporte_sp_od.export.json_file import write_json
from transporte_sp_od.export.projection import to_wgs84


def write_all(layers: dict[str, list[dict]], summary: dict) -> None:
    settings.dist_dir.mkdir(parents=True, exist_ok=True)
    for name, points in layers.items():
        _write_parquet(name, points)
        _write_geojson(name, points)
    write_json(settings.dist_dir / "resumo.json", summary)


def _write_parquet(name: str, points: list[dict]) -> None:
    if not points:
        return
    columns = sorted({key for point in points for key in point})
    table = pa.table({col: [point.get(col) for point in points] for col in columns})
    pq.write_table(table, settings.dist_dir / f"{name}.parquet")


def _write_geojson(name: str, points: list[dict]) -> None:
    features = []
    for point in points:
        lon, lat = to_wgs84.transform(point["x"], point["y"])
        properties = {k: v for k, v in point.items() if k not in ("x", "y")}
        features.append(
            {
                "type": "Feature",
                "geometry": {"type": "Point", "coordinates": [round(lon, 6), round(lat, 6)]},
                "properties": properties,
            }
        )
    write_json(
        settings.dist_dir / f"{name}.geojson",
        {"type": "FeatureCollection", "features": features},
    )
