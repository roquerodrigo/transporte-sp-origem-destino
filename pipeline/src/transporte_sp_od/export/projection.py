"""The reprojection every export goes through, from the survey CRS to WGS84."""

from __future__ import annotations

from pyproj import Transformer

from transporte_sp_od.config import CRS_SURVEY, CRS_WGS84

to_wgs84 = Transformer.from_crs(CRS_SURVEY, CRS_WGS84, always_xy=True)
