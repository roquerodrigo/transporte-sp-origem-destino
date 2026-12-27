"""Writing the trip-endpoint point layers of the flow map out."""

from __future__ import annotations

from transporte_sp_od.config import settings
from transporte_sp_od.export.json_file import write_json
from transporte_sp_od.export.projection import to_wgs84

# The map toggles destinations by broad purpose; every other motive falls under "outros".
DEST_CATEGORY = {
    8: "casa",
    1: "trabalho",
    2: "trabalho",
    3: "trabalho",
    4: "educacao",
    6: "saude",
}


def write_flow_points(arcs: list[dict]) -> None:
    """Point layers for the flow map: the origins, and the destinations split by purpose.

    Points only — the arcs themselves are never drawn. Each layer is a GeoJSON in WGS84 that
    tippecanoe turns into the flow-map PMTiles; a point keeps just the trips it carries and,
    for destinations, the motive name for the hover label.
    """
    import numpy as np

    settings.dist_dir.mkdir(parents=True, exist_ok=True)

    def to_wgs(key_x: str, key_y: str) -> tuple[np.ndarray, np.ndarray]:
        lon, lat = to_wgs84.transform(
            np.fromiter((a[key_x] for a in arcs), dtype=float),
            np.fromiter((a[key_y] for a in arcs), dtype=float),
        )
        return np.round(lon, 5), np.round(lat, 5)

    o_lon, o_lat = to_wgs("ox", "oy")
    _write_points("origens", o_lon, o_lat, [{"weight": a["weight"]} for a in arcs])

    d_lon, d_lat = to_wgs("dx", "dy")
    categories: dict[str, list[int]] = {
        "casa": [],
        "trabalho": [],
        "educacao": [],
        "saude": [],
        "outros": [],
    }
    for i, arc in enumerate(arcs):
        categories[DEST_CATEGORY.get(arc["motive"], "outros")].append(i)
    for name, rows in categories.items():
        props = [{"weight": arcs[i]["weight"], "motive_name": arcs[i]["motive_name"]} for i in rows]
        _write_points(f"dest_{name}", d_lon[rows], d_lat[rows], props)


def _write_points(name: str, lon, lat, properties: list[dict]) -> None:
    features = [
        {
            "type": "Feature",
            "geometry": {"type": "Point", "coordinates": [float(lon[i]), float(lat[i])]},
            "properties": properties[i],
        }
        for i in range(len(properties))
    ]
    write_json(
        settings.dist_dir / f"{name}.geojson",
        {"type": "FeatureCollection", "features": features},
    )
