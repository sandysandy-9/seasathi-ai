"""Official India Meteorological Department (IMD) marine data client.

Uses documented endpoints from:
https://api.imd.gov.in/public/api_reference.html
and checks availability of:
https://mausam.imd.gov.in/responsive/marine_forecast.php
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Any, Optional

import pandas as pd
import requests

IST = timezone(timedelta(hours=5, minutes=30))

IMD_API_BASE = "https://api.imd.gov.in"
IMD_API_DOCS_URL = "https://api.imd.gov.in/public/api_reference.html"
IMD_MARINE_PORTAL_URL = "https://mausam.imd.gov.in/responsive/marine_forecast.php"
IMD_COASTAL_PORTAL_URL = "https://mausam.imd.gov.in/responsive/coastal_forecast.php"
IMD_PORT_WARNING_URL = "https://rsmcnewdelhi.imd.gov.in/port-warning.php"

COASTAL_AREA_ALIASES: dict[str, list[str]] = {
    "North Andhra Coast": ["north andhra", "north andhra pradesh", "visakhapatnam", "kalingapatnam"],
    "South Andhra Coast": ["south andhra", "south andhra pradesh", "machilipatnam", "nellore", "krishnapatnam"],
    "North Tamil Nadu Coast": ["north tamil nadu", "north tamilnadu", "chennai", "ennore", "puducherry", "cuddalore"],
    "South Tamil Nadu Coast": ["south tamil nadu", "south tamilnadu", "nagapattinam", "rameswaram", "tuticorin", "kanyakumari"],
}

SUPPORTED_COASTAL_AREAS = list(COASTAL_AREA_ALIASES.keys())


def now_ist_iso() -> str:
    """Return the current timestamp in IST formatted as ISO 8601."""
    return datetime.now(IST).strftime("%Y-%m-%d %H:%M:%S IST")


def _normalize_text(value: str) -> str:
    """Normalize area names for resilient matching (e.g. Tamilnadu -> Tamil Nadu)."""
    cleaned = " ".join(value.lower().strip().split())
    return cleaned.replace("tamilnadu", "tamil nadu")


def _parse_timestamp(ts: Optional[str]) -> Optional[datetime]:
    """Best-effort parse of IMD timestamp strings."""
    if not ts or not isinstance(ts, str):
        return None
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try:
            return datetime.strptime(ts.strip(), fmt).replace(tzinfo=IST)
        except ValueError:
            continue
    return None


def _is_record_stale(update_time: Optional[str], valid_from: Optional[str], max_age_hours: int = 24) -> bool:
    """Check whether a bulletin timestamp is older than max_age_hours."""
    parsed = _parse_timestamp(update_time) or _parse_timestamp(valid_from)
    if parsed is None:
        return False
    return (datetime.now(IST) - parsed) > timedelta(hours=max_age_hours)


@dataclass
class MarineToolResult:
    """Structured result returned by marine data retrieval tools."""

    source_name: str
    source_url: str
    endpoint_url: str
    status: str  # "ok", "auth_required", "portal_only", "unavailable", "malformed", "no_matching_area"
    message: str
    retrieved_at: str = field(default_factory=now_ist_iso)
    issued_at: Optional[str] = None
    valid_from: Optional[str] = None
    validity_hours: Optional[str] = None
    is_stale: bool = False
    records: list[dict[str, Any]] = field(default_factory=list)
    raw_error: Optional[str] = None

    def to_dataframe(self) -> pd.DataFrame:
        """Convert normalized records into a Pandas DataFrame."""
        if not self.records:
            return pd.DataFrame()
        return pd.DataFrame(self.records)


class IMDClient:
    """Client for official IMD marine APIs and portal status checks."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        api_key_header: Optional[str] = None,
        timeout_seconds: Optional[int] = None,
        session: Optional[requests.Session] = None,
    ) -> None:
        self.api_key = (api_key if api_key is not None else os.getenv("IMD_API_KEY", "")).strip()
        self.api_key_header = (
            api_key_header if api_key_header is not None else os.getenv("IMD_API_KEY_HEADER", "x-api-key")
        ).strip() or "x-api-key"
        if timeout_seconds is not None:
            self.timeout_seconds = timeout_seconds
        else:
            try:
                self.timeout_seconds = int(os.getenv("REQUEST_TIMEOUT_SECONDS", "12"))
            except ValueError:
                self.timeout_seconds = 12
        self.session = session or requests.Session()

    def _build_headers(self) -> dict[str, str]:
        headers = {
            "User-Agent": "SeaSathi-AI/1.0",
            "Accept": "application/json",
        }
        if self.api_key:
            headers[self.api_key_header] = self.api_key
            if self.api_key_header.lower() != "authorization":
                headers["Authorization"] = f"Bearer {self.api_key}"
        return headers

    def _request_json(
        self,
        endpoint_path: str,
        source_name: str,
        portal_url: str,
    ) -> tuple[Optional[list[dict[str, Any]]], Optional[MarineToolResult]]:
        """Call a documented IMD JSON endpoint and handle auth/network/malformed errors."""
        endpoint_url = f"{IMD_API_BASE}{endpoint_path}"
        retrieved_at = now_ist_iso()

        try:
            response = self.session.get(
                endpoint_url,
                headers=self._build_headers(),
                timeout=self.timeout_seconds,
            )
        except requests.RequestException as exc:
            return None, MarineToolResult(
                source_name=source_name,
                source_url=portal_url,
                endpoint_url=endpoint_url,
                status="unavailable",
                message=(
                    f"Could not reach the official IMD API endpoint ({endpoint_url}). "
                    f"Please check the official IMD portal directly."
                ),
                retrieved_at=retrieved_at,
                raw_error=str(exc),
            )

        if response.status_code in (401, 403):
            detail = ""
            try:
                err_json = response.json()
                if isinstance(err_json, dict) and err_json.get("error"):
                    detail = f" (API response: {err_json['error']})"
            except ValueError:
                detail = ""

            return None, MarineToolResult(
                source_name=source_name,
                source_url=portal_url,
                endpoint_url=endpoint_url,
                status="auth_required",
                message=(
                    f"Official IMD API endpoint requires an IMD API key (HTTP {response.status_code}){detail}. "
                    f"No live API credentials are configured. View official bulletins directly at {portal_url}."
                ),
                retrieved_at=retrieved_at,
                raw_error=f"HTTP {response.status_code}{detail}",
            )

        if response.status_code != 200:
            return None, MarineToolResult(
                source_name=source_name,
                source_url=portal_url,
                endpoint_url=endpoint_url,
                status="unavailable",
                message=(
                    f"Official IMD API returned HTTP {response.status_code}. "
                    f"Live data is currently unavailable; check {portal_url}."
                ),
                retrieved_at=retrieved_at,
                raw_error=f"HTTP {response.status_code}",
            )

        try:
            payload = response.json()
        except ValueError as exc:
            return None, MarineToolResult(
                source_name=source_name,
                source_url=portal_url,
                endpoint_url=endpoint_url,
                status="malformed",
                message=(
                    "Official IMD API returned non-JSON or malformed data. "
                    f"Please verify directly at {portal_url}."
                ),
                retrieved_at=retrieved_at,
                raw_error=str(exc),
            )

        if isinstance(payload, dict) and isinstance(payload.get("data"), list):
            rows = payload["data"]
        elif isinstance(payload, list):
            rows = payload
        else:
            return None, MarineToolResult(
                source_name=source_name,
                source_url=portal_url,
                endpoint_url=endpoint_url,
                status="malformed",
                message=(
                    "Official IMD API returned an unexpected response structure. "
                    f"Please verify directly at {portal_url}."
                ),
                retrieved_at=retrieved_at,
                raw_error=f"Unexpected payload type: {type(payload).__name__}",
            )

        valid_rows = [row for row in rows if isinstance(row, dict)]
        if rows and not valid_rows:
            return None, MarineToolResult(
                source_name=source_name,
                source_url=portal_url,
                endpoint_url=endpoint_url,
                status="malformed",
                message="Official IMD API returned malformed records.",
                retrieved_at=retrieved_at,
                raw_error="Records are not JSON objects",
            )

        return valid_rows, None

    @staticmethod
    def _filter_by_area(rows: list[dict[str, Any]], coastal_area: str, field_names: tuple[str, ...]) -> list[dict[str, Any]]:
        """Filter IMD bulletin rows matching the selected coastal area."""
        aliases = COASTAL_AREA_ALIASES.get(coastal_area, [coastal_area])
        normalized_aliases = [_normalize_text(a) for a in aliases]
        matched: list[dict[str, Any]] = []

        for row in rows:
            candidate_values = [_normalize_text(str(row.get(fname, ""))) for fname in field_names]
            combined = " ".join(candidate_values)
            if any(alias in combined for alias in normalized_aliases):
                matched.append(row)
        return matched

    def fetch_coastal_bulletin(self, coastal_area: str) -> MarineToolResult:
        """Fetch official IMD Coastal Bulletin (/api/v1/coastalbulletin) for a coastal area."""
        rows, error_result = self._request_json(
            endpoint_path="/api/v1/coastalbulletin",
            source_name="IMD Coastal Bulletin API",
            portal_url=IMD_COASTAL_PORTAL_URL,
        )
        if error_result is not None:
            return error_result

        assert rows is not None
        matched = self._filter_by_area(rows, coastal_area, ("Layer", "layer", "Coastal Area"))
        if not matched:
            return MarineToolResult(
                source_name="IMD Coastal Bulletin API",
                source_url=IMD_COASTAL_PORTAL_URL,
                endpoint_url=f"{IMD_API_BASE}/api/v1/coastalbulletin",
                status="no_matching_area",
                message=f"No coastal bulletin record matched '{coastal_area}' in the IMD response.",
                records=[],
            )

        normalized_records: list[dict[str, Any]] = []
        for row in matched:
            normalized_records.append(
                {
                    "area": row.get("Layer") or row.get("layer") or coastal_area,
                    "issued_by": row.get("Issued by") or row.get("Issued By") or "Not specified",
                    "observation_date": row.get("Date of Observation") or "Not specified",
                    "valid_from": row.get("Valid From") or "Not specified",
                    "validity_hours": str(row.get("Validity") or "Not specified"),
                    "warning": row.get("TTT Warning") or "NIL",
                    "wind": row.get("Wind") or "Not specified",
                    "weather": row.get("Weather") or "Not specified",
                    "visibility": row.get("Visibility") or "Not specified",
                    "sea_condition": row.get("Sea Condition") or "Not specified",
                    "port_signal": row.get("Port Signal") or "Not specified",
                    "synoptic_situation": row.get("Synoptic Situation") or "Not specified",
                    "update_time": row.get("Update Time") or "Not specified",
                }
            )

        first = normalized_records[0]
        stale = _is_record_stale(first.get("update_time"), first.get("valid_from"))
        return MarineToolResult(
            source_name="IMD Coastal Bulletin API",
            source_url=IMD_COASTAL_PORTAL_URL,
            endpoint_url=f"{IMD_API_BASE}/api/v1/coastalbulletin",
            status="ok",
            message=f"Retrieved {len(normalized_records)} coastal bulletin record(s) for {coastal_area}.",
            issued_at=first.get("update_time"),
            valid_from=first.get("valid_from"),
            validity_hours=first.get("validity_hours"),
            is_stale=stale,
            records=normalized_records,
        )

    def fetch_sea_area_bulletin(self, coastal_area: str) -> MarineToolResult:
        """Fetch official IMD Sea Area Bulletin (/api/v1/seabulletin)."""
        rows, error_result = self._request_json(
            endpoint_path="/api/v1/seabulletin",
            source_name="IMD Sea Area Bulletin API",
            portal_url=IMD_MARINE_PORTAL_URL,
        )
        if error_result is not None:
            return error_result

        assert rows is not None
        # Bay of Bengal sea-area mapping for Andhra & Tamil Nadu coasts
        bay_keywords = ("bay", "southwest bay", "westcentral bay", "west central bay", "andhra", "tamil")
        matched = [
            row for row in rows
            if any(kw in _normalize_text(str(row.get("Layer", ""))) for kw in bay_keywords)
        ] or rows[:3]

        normalized_records: list[dict[str, Any]] = []
        for row in matched:
            normalized_records.append(
                {
                    "area": row.get("Layer") or "Bay of Bengal",
                    "issued_by": row.get("Issued by") or "Not specified",
                    "observation_date": row.get("Date of Observation") or "Not specified",
                    "valid_from": row.get("Valid From") or "Not specified",
                    "validity_hours": str(row.get("Validity") or "Not specified"),
                    "warning": row.get("TTT Warning") or "NIL",
                    "wind": row.get("Wind") or "Not specified",
                    "weather": row.get("Weather") or "Not specified",
                    "visibility": row.get("Visibility") or "Not specified",
                    "sea_condition": row.get("Sea Condition") or "Not specified",
                    "synoptic_situation": row.get("Synoptic Situation") or "Not specified",
                    "update_time": row.get("Update Time") or "Not specified",
                }
            )

        first = normalized_records[0] if normalized_records else {}
        stale = _is_record_stale(first.get("update_time"), first.get("valid_from"))
        return MarineToolResult(
            source_name="IMD Sea Area Bulletin API",
            source_url=IMD_MARINE_PORTAL_URL,
            endpoint_url=f"{IMD_API_BASE}/api/v1/seabulletin",
            status="ok" if normalized_records else "no_matching_area",
            message=(
                f"Retrieved {len(normalized_records)} sea-area bulletin record(s) relevant to {coastal_area}."
                if normalized_records
                else "No sea-area bulletin records returned."
            ),
            issued_at=first.get("update_time"),
            valid_from=first.get("valid_from"),
            validity_hours=first.get("validity_hours"),
            is_stale=stale,
            records=normalized_records,
        )

    def fetch_port_warnings(self, coastal_area: str) -> MarineToolResult:
        """Fetch official IMD Port Warnings (/api/v1/portwarning)."""
        rows, error_result = self._request_json(
            endpoint_path="/api/v1/portwarning",
            source_name="IMD Port Warning API",
            portal_url=IMD_PORT_WARNING_URL,
        )
        if error_result is not None:
            return error_result

        assert rows is not None
        matched = self._filter_by_area(rows, coastal_area, ("Port Name", "Issued By", "Warning"))
        target_rows = matched if matched else rows

        normalized_records = [
            {
                "port_id": row.get("Port Id") or "Not specified",
                "port_name": row.get("Port Name") or "Not specified",
                "issued_by": row.get("Issued By") or "Not specified",
                "date_of_issue": row.get("Date of Issue") or "Not specified",
                "warning": row.get("Warning") or "NIL",
            }
            for row in target_rows
        ]
        first = normalized_records[0] if normalized_records else {}
        return MarineToolResult(
            source_name="IMD Port Warning API",
            source_url=IMD_PORT_WARNING_URL,
            endpoint_url=f"{IMD_API_BASE}/api/v1/portwarning",
            status="ok" if normalized_records else "no_matching_area",
            message=f"Retrieved {len(normalized_records)} port warning record(s).",
            issued_at=first.get("date_of_issue"),
            records=normalized_records,
        )

    def check_marine_portal_status(self) -> MarineToolResult:
        """Check reachability of the official IMD Marine Forecast web portal (no scraping)."""
        retrieved_at = now_ist_iso()
        try:
            response = self.session.get(
                IMD_MARINE_PORTAL_URL,
                headers={"User-Agent": "SeaSathi-AI/1.0"},
                timeout=self.timeout_seconds,
            )
            if response.status_code == 200:
                return MarineToolResult(
                    source_name="IMD Marine Forecast Portal",
                    source_url=IMD_MARINE_PORTAL_URL,
                    endpoint_url=IMD_MARINE_PORTAL_URL,
                    status="portal_only",
                    message=(
                        "The official IMD Marine Forecast portal is online and lists Fishermen Warnings, "
                        "Port Warnings, Sea Area Bulletins, and Coastal Forecasts. "
                        "Programmatic JSON access requires an IMD API key."
                    ),
                    retrieved_at=retrieved_at,
                )
            return MarineToolResult(
                source_name="IMD Marine Forecast Portal",
                source_url=IMD_MARINE_PORTAL_URL,
                endpoint_url=IMD_MARINE_PORTAL_URL,
                status="unavailable",
                message=f"IMD Marine Forecast portal returned HTTP {response.status_code}.",
                retrieved_at=retrieved_at,
                raw_error=f"HTTP {response.status_code}",
            )
        except requests.RequestException as exc:
            return MarineToolResult(
                source_name="IMD Marine Forecast Portal",
                source_url=IMD_MARINE_PORTAL_URL,
                endpoint_url=IMD_MARINE_PORTAL_URL,
                status="unavailable",
                message="Could not reach the official IMD Marine Forecast portal.",
                retrieved_at=retrieved_at,
                raw_error=str(exc),
            )
