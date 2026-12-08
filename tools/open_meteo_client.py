"""Official Open-Meteo Marine & Weather Forecast API clients.

Marine API: https://marine-api.open-meteo.com/v1/marine
Weather Wind API: https://api.open-meteo.com/v1/forecast

Implements strict HTTP/JSON validation, null/missing value checks,
offshore grid-cell fallback (only when the initial sea grid cell returns nulls),
and full coordinate/unit/attribution tracking.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import Any, Optional

import pandas as pd
import requests

from tools.imd_client import now_ist_iso

OPEN_METEO_MARINE_URL = "https://marine-api.open-meteo.com/v1/marine"
OPEN_METEO_WIND_URL = "https://api.open-meteo.com/v1/forecast"

DEFAULT_LAT = 13.08
DEFAULT_LON = 80.45

# Documented offshore fallback coordinates (progressively farther offshore in Bay of Bengal)
OFFSHORE_FALLBACK_COORDS: list[tuple[float, float, str]] = [
    (13.08, 80.55, "Shifted +0.10 deg east offshore because initial sea cell returned null values."),
    (13.08, 80.65, "Shifted +0.20 deg east offshore because closer sea cell returned null values."),
]


@dataclass
class OpenMeteoResult:
    """Structured result from an Open-Meteo Marine or Wind API request."""

    tool_name: str
    api_url: str
    request_url: str
    status: str  # "ok", "unavailable", "malformed"
    message: str
    retrieved_at: str
    requested_lat: float
    requested_lon: float
    returned_lat: Optional[float] = None
    returned_lon: Optional[float] = None
    fallback_reason: Optional[str] = None
    units: dict[str, str] = field(default_factory=dict)
    valid_row_count: int = 0
    total_row_count: int = 0
    null_counts: dict[str, int] = field(default_factory=dict)
    dataframe: pd.DataFrame = field(default_factory=pd.DataFrame)
    attribution: str = "Open-Meteo Marine/Weather API (modelled forecast; NOT an official IMD safety warning)"
    raw_error: Optional[str] = None


class OpenMeteoMarineClient:
    """Client for the official Open-Meteo Marine API."""

    def __init__(
        self,
        timeout_seconds: Optional[int] = None,
        session: Optional[requests.Session] = None,
    ) -> None:
        if timeout_seconds is not None:
            self.timeout_seconds = timeout_seconds
        else:
            try:
                self.timeout_seconds = int(os.getenv("REQUEST_TIMEOUT_SECONDS", "12"))
            except ValueError:
                self.timeout_seconds = 12
        self.session = session or requests.Session()

    def _fetch_once(self, lat: float, lon: float, forecast_hours: int) -> tuple[Optional[dict[str, Any]], str, Optional[str]]:
        """Execute one Marine API call and validate HTTP/JSON structure."""
        params = {
            "latitude": lat,
            "longitude": lon,
            "hourly": "wave_height,wave_period,sea_surface_temperature",
            "forecast_hours": forecast_hours,
            "timezone": "Asia/Kolkata",
            "cell_selection": "sea",
            "length_unit": "metric",
        }
        try:
            resp = self.session.get(
                OPEN_METEO_MARINE_URL,
                params=params,
                headers={"User-Agent": "SeaSathi-AI/1.0"},
                timeout=self.timeout_seconds,
            )
            request_url = getattr(resp, "url", None) or OPEN_METEO_MARINE_URL
        except requests.RequestException as exc:
            return None, OPEN_METEO_MARINE_URL, f"Network error: {exc}"

        if resp.status_code != 200:
            return None, request_url, f"HTTP {resp.status_code}"

        try:
            payload = resp.json()
        except ValueError as exc:
            return None, request_url, f"Malformed JSON: {exc}"

        if not isinstance(payload, dict) or not isinstance(payload.get("hourly"), dict):
            return None, request_url, "Malformed JSON: missing 'hourly' object"

        hourly = payload["hourly"]
        required_vars = ("time", "wave_height", "wave_period", "sea_surface_temperature")
        for var in required_vars:
            if var not in hourly or not isinstance(hourly[var], list):
                return None, request_url, f"Missing required hourly variable: {var}"

        return payload, request_url, None

    def fetch_marine_forecast(
        self,
        latitude: float = DEFAULT_LAT,
        longitude: float = DEFAULT_LON,
        forecast_hours: int = 48,
    ) -> OpenMeteoResult:
        """Fetch 48-hour marine forecast with null checks and offshore fallback if needed."""
        retrieved_at = now_ist_iso()
        candidates: list[tuple[float, float, Optional[str]]] = [(latitude, longitude, None)]
        for fb_lat, fb_lon, reason in OFFSHORE_FALLBACK_COORDS:
            if (fb_lat, fb_lon) != (latitude, longitude):
                candidates.append((fb_lat, fb_lon, reason))

        last_error: Optional[str] = None
        last_url = OPEN_METEO_MARINE_URL

        for idx, (cand_lat, cand_lon, fb_reason) in enumerate(candidates):
            payload, req_url, err = self._fetch_once(cand_lat, cand_lon, forecast_hours)
            last_url = req_url
            if err is not None:
                last_error = err
                if idx == 0 and ("Network error" in err or "HTTP" in err or "Malformed" in err or "Missing required" in err):
                    status = "malformed" if ("Malformed" in err or "Missing required" in err) else "unavailable"
                    return OpenMeteoResult(
                        tool_name="open_meteo_marine",
                        api_url=OPEN_METEO_MARINE_URL,
                        request_url=req_url,
                        status=status,
                        message=f"Open-Meteo Marine API failed: {err}",
                        retrieved_at=retrieved_at,
                        requested_lat=latitude,
                        requested_lon=longitude,
                        raw_error=err,
                    )
                continue

            assert payload is not None
            hourly = payload["hourly"]
            times = hourly["time"]
            wave_h = hourly["wave_height"]
            wave_p = hourly["wave_period"]
            sst = hourly["sea_surface_temperature"]

            if not (len(times) == len(wave_h) == len(wave_p) == len(sst)):
                return OpenMeteoResult(
                    tool_name="open_meteo_marine",
                    api_url=OPEN_METEO_MARINE_URL,
                    request_url=req_url,
                    status="malformed",
                    message="Open-Meteo Marine API returned mismatched hourly array lengths.",
                    retrieved_at=retrieved_at,
                    requested_lat=latitude,
                    requested_lon=longitude,
                    raw_error="Mismatched array lengths",
                )

            null_counts = {
                "wave_height": sum(1 for v in wave_h if v is None),
                "wave_period": sum(1 for v in wave_p if v is None),
                "sea_surface_temperature": sum(1 for v in sst if v is None),
            }
            all_null = len(times) == 0 or all(
                (wave_h[i] is None and wave_p[i] is None and sst[i] is None)
                for i in range(len(times))
            )

            # If initial cell returned all nulls, try offshore fallback
            if all_null and idx < len(candidates) - 1:
                last_error = "Initial sea grid cell returned all null values"
                continue

            df = pd.DataFrame(
                {
                    "timestamp_ist": times,
                    "wave_height_m": wave_h,
                    "wave_period_s": wave_p,
                    "sea_surface_temperature_c": sst,
                }
            )
            valid_rows = int(df.dropna(subset=["wave_height_m", "wave_period_s", "sea_surface_temperature_c"]).shape[0])

            return OpenMeteoResult(
                tool_name="open_meteo_marine",
                api_url=OPEN_METEO_MARINE_URL,
                request_url=req_url,
                status="ok",
                message=(
                    f"Retrieved {len(df)} hourly marine rows ({valid_rows} complete non-null rows) "
                    f"from Open-Meteo Marine API."
                ),
                retrieved_at=retrieved_at,
                requested_lat=cand_lat,
                requested_lon=cand_lon,
                returned_lat=payload.get("latitude"),
                returned_lon=payload.get("longitude"),
                fallback_reason=fb_reason,
                units=payload.get("hourly_units", {}),
                valid_row_count=valid_rows,
                total_row_count=len(df),
                null_counts=null_counts,
                dataframe=df,
                attribution="Open-Meteo Marine API (https://open-meteo.com/en/docs/marine-weather-api) — modelled forecast data, NOT an official IMD safety warning",
            )

        return OpenMeteoResult(
            tool_name="open_meteo_marine",
            api_url=OPEN_METEO_MARINE_URL,
            request_url=last_url,
            status="unavailable",
            message=f"Open-Meteo Marine API unavailable: {last_error or 'Unknown error'}",
            retrieved_at=retrieved_at,
            requested_lat=latitude,
            requested_lon=longitude,
            raw_error=last_error,
        )


class OpenMeteoWindClient:
    """Client for the official Open-Meteo Weather Forecast API (10m wind speed & direction)."""

    def __init__(
        self,
        timeout_seconds: Optional[int] = None,
        session: Optional[requests.Session] = None,
    ) -> None:
        if timeout_seconds is not None:
            self.timeout_seconds = timeout_seconds
        else:
            try:
                self.timeout_seconds = int(os.getenv("REQUEST_TIMEOUT_SECONDS", "12"))
            except ValueError:
                self.timeout_seconds = 12
        self.session = session or requests.Session()

    def fetch_wind_forecast(
        self,
        latitude: float = DEFAULT_LAT,
        longitude: float = DEFAULT_LON,
        forecast_hours: int = 48,
    ) -> OpenMeteoResult:
        """Fetch 48-hour 10m wind speed and direction forecast in Asia/Kolkata timezone."""
        retrieved_at = now_ist_iso()
        params = {
            "latitude": latitude,
            "longitude": longitude,
            "hourly": "wind_speed_10m,wind_direction_10m",
            "forecast_hours": forecast_hours,
            "timezone": "Asia/Kolkata",
        }
        try:
            resp = self.session.get(
                OPEN_METEO_WIND_URL,
                params=params,
                headers={"User-Agent": "SeaSathi-AI/1.0"},
                timeout=self.timeout_seconds,
            )
            request_url = getattr(resp, "url", None) or OPEN_METEO_WIND_URL
        except requests.RequestException as exc:
            return OpenMeteoResult(
                tool_name="open_meteo_wind",
                api_url=OPEN_METEO_WIND_URL,
                request_url=OPEN_METEO_WIND_URL,
                status="unavailable",
                message=f"Open-Meteo Wind API network error: {exc}",
                retrieved_at=retrieved_at,
                requested_lat=latitude,
                requested_lon=longitude,
                raw_error=str(exc),
            )

        if resp.status_code != 200:
            return OpenMeteoResult(
                tool_name="open_meteo_wind",
                api_url=OPEN_METEO_WIND_URL,
                request_url=request_url,
                status="unavailable",
                message=f"Open-Meteo Wind API returned HTTP {resp.status_code}.",
                retrieved_at=retrieved_at,
                requested_lat=latitude,
                requested_lon=longitude,
                raw_error=f"HTTP {resp.status_code}",
            )

        try:
            payload = resp.json()
        except ValueError as exc:
            return OpenMeteoResult(
                tool_name="open_meteo_wind",
                api_url=OPEN_METEO_WIND_URL,
                request_url=request_url,
                status="malformed",
                message=f"Open-Meteo Wind API returned malformed JSON: {exc}",
                retrieved_at=retrieved_at,
                requested_lat=latitude,
                requested_lon=longitude,
                raw_error=str(exc),
            )

        if not isinstance(payload, dict) or not isinstance(payload.get("hourly"), dict):
            return OpenMeteoResult(
                tool_name="open_meteo_wind",
                api_url=OPEN_METEO_WIND_URL,
                request_url=request_url,
                status="malformed",
                message="Open-Meteo Wind API missing 'hourly' object.",
                retrieved_at=retrieved_at,
                requested_lat=latitude,
                requested_lon=longitude,
                raw_error="Missing 'hourly' object",
            )

        hourly = payload["hourly"]
        for var in ("time", "wind_speed_10m", "wind_direction_10m"):
            if var not in hourly or not isinstance(hourly[var], list):
                return OpenMeteoResult(
                    tool_name="open_meteo_wind",
                    api_url=OPEN_METEO_WIND_URL,
                    request_url=request_url,
                    status="malformed",
                    message=f"Open-Meteo Wind API missing variable '{var}'.",
                    retrieved_at=retrieved_at,
                    requested_lat=latitude,
                    requested_lon=longitude,
                    raw_error=f"Missing variable: {var}",
                )

        times = hourly["time"]
        ws = hourly["wind_speed_10m"]
        wd = hourly["wind_direction_10m"]
        if not (len(times) == len(ws) == len(wd)):
            return OpenMeteoResult(
                tool_name="open_meteo_wind",
                api_url=OPEN_METEO_WIND_URL,
                request_url=request_url,
                status="malformed",
                message="Open-Meteo Wind API returned mismatched array lengths.",
                retrieved_at=retrieved_at,
                requested_lat=latitude,
                requested_lon=longitude,
                raw_error="Mismatched array lengths",
            )

        df = pd.DataFrame(
            {
                "timestamp_ist": times,
                "wind_speed_10m_kmh": ws,
                "wind_direction_10m_deg": wd,
            }
        )
        null_counts = {
            "wind_speed_10m": sum(1 for v in ws if v is None),
            "wind_direction_10m": sum(1 for v in wd if v is None),
        }
        valid_rows = int(df.dropna(subset=["wind_speed_10m_kmh", "wind_direction_10m_deg"]).shape[0])

        return OpenMeteoResult(
            tool_name="open_meteo_wind",
            api_url=OPEN_METEO_WIND_URL,
            request_url=request_url,
            status="ok",
            message=f"Retrieved {len(df)} hourly wind rows ({valid_rows} complete non-null rows).",
            retrieved_at=retrieved_at,
            requested_lat=latitude,
            requested_lon=longitude,
            returned_lat=payload.get("latitude"),
            returned_lon=payload.get("longitude"),
            units=payload.get("hourly_units", {}),
            valid_row_count=valid_rows,
            total_row_count=len(df),
            null_counts=null_counts,
            dataframe=df,
            attribution="Open-Meteo Weather Forecast API (https://open-meteo.com/en/docs) — modelled forecast data, NOT an official IMD safety warning",
        )
