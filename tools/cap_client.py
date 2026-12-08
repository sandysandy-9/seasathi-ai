"""Official NDMA SACHET CAP (Common Alerting Protocol) public feed client.

Retrieves publicly accessible CAP 1.2 XML alerts from:
https://sachet.ndma.gov.in/cap_public_website/rss/rss_india.xml

Important transparency note:
NDMA SACHET is an official alert aggregator (for IMD, INCOIS, CWC, and SDMAs),
NOT a direct ocean-state forecast. CAP alerts do not provide wave heights,
wind speeds, or complete sea-state conditions, and 0 matching alerts is never
confirmation that sea conditions are safe.
"""

from __future__ import annotations

import os
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from typing import Any, Optional

import requests

from tools.imd_client import (
    IST,
    MarineToolResult,
    _normalize_text,
    now_ist_iso,
)

SACHET_CAP_FEED_URL = "https://sachet.ndma.gov.in/cap_public_website/rss/rss_india.xml"
CAP_NS = {"cap": "urn:oasis:names:tc:emergency:cap:1.2"}

# Word-boundary-safe coastal sub-region aliases (strictly coastal districts/terms)
SPECIFIC_AREA_ALIASES: dict[str, list[str]] = {
    "North Andhra Coast": [
        "north andhra",
        "north andhra pradesh",
        "visakhapatnam",
        "srikakulam",
        "vizianagaram",
        "kakinada",
        "kalingapatnam",
    ],
    "South Andhra Coast": [
        "south andhra",
        "south andhra pradesh",
        "nellore",
        "prakasam",
        "krishna",
        "bapatla",
        "machilipatnam",
        "krishnapatnam",
    ],
    "North Tamil Nadu Coast": [
        "north tamil nadu",
        "north tamilnadu",
        "chennai",
        "tiruvallur",
        "chengalpattu",
        "villupuram",
        "cuddalore",
        "puducherry",
        "ennore",
    ],
    "South Tamil Nadu Coast": [
        "south tamil nadu",
        "south tamilnadu",
        "nagapattinam",
        "ramanathapuram",
        "rameswaram",
        "thoothukudi",
        "tuticorin",
        "kanyakumari",
        "tirunelveli",
    ],
}

BROAD_STATE_ALIASES: dict[str, list[str]] = {
    "North Andhra Coast": ["andhra pradesh", "andhra"],
    "South Andhra Coast": ["andhra pradesh", "andhra"],
    "North Tamil Nadu Coast": ["tamil nadu", "tamilnadu"],
    "South Tamil Nadu Coast": ["tamil nadu", "tamilnadu"],
}

MARINE_KEYWORDS = (
    "coast",
    "coastal",
    "sea",
    "marine",
    "fishermen",
    "fisher",
    "squally",
    "swell",
    "high wave",
    "wave",
    "storm surge",
    "tsunami",
    "cyclone",
    "depression",
    "gale",
    "harbour",
    "port",
    "bay of bengal",
    "arabian sea",
    "incois",
)


def _parse_iso_dt(value: Optional[str]) -> Optional[datetime]:
    """Parse ISO 8601 / UTC / IST timestamps and convert consistently to IST."""
    if not value or not isinstance(value, str):
        return None
    raw = value.strip()
    if raw.upper().endswith("UTC"):
        raw = raw[:-3].strip() + "+00:00"
    elif raw.upper().endswith("IST"):
        raw = raw[:-3].strip() + "+05:30"
    try:
        dt = datetime.fromisoformat(raw)
        if dt.tzinfo is None:
            return dt.replace(tzinfo=IST)
        return dt.astimezone(IST)
    except ValueError:
        return None


def _format_ist(dt: Optional[datetime], fallback: str = "Not specified") -> str:
    """Format an aware datetime consistently in IST."""
    if dt is None:
        return fallback
    return dt.strftime("%Y-%m-%d %H:%M:%S IST")


def _classify_alert_timing(
    effective_str: Optional[str],
    onset_str: Optional[str],
    expires_str: Optional[str],
    sent_str: Optional[str],
) -> tuple[str, bool]:
    """Classify alert timing status ('active', 'upcoming', 'expired', 'unknown_expiry').

    Returns (timing_status, is_stale_or_expired).
    """
    now = datetime.now(IST)
    expires_dt = _parse_iso_dt(expires_str)
    start_dt = _parse_iso_dt(onset_str) or _parse_iso_dt(effective_str)
    sent_dt = _parse_iso_dt(sent_str)

    if expires_dt is not None:
        if now > expires_dt:
            return "expired", True
        if start_dt is not None and now < start_dt:
            return "upcoming", False
        return "active", False

    # Missing expiry timestamp: check age from sent/start
    ref_dt = sent_dt or start_dt
    if ref_dt is not None and (now - ref_dt).total_seconds() > 24 * 3600:
        return "expired", True
    return "unknown_expiry", False


def _has_word_match(text: str, alias: str) -> bool:
    """Match an alias using word boundaries to avoid accidental partial-word hits."""
    return bool(re.search(rf"\b{re.escape(_normalize_text(alias))}\b", _normalize_text(text)))


def _is_marine_alert(sender: str, event: str, headline: str, description: str, area: str) -> bool:
    """Distinguish marine/coastal alerts from unrelated inland weather alerts."""
    combined = f"{sender} {event} {headline} {description} {area}"
    return any(_has_word_match(combined, kw) for kw in MARINE_KEYWORDS)


class CAPFeedClient:
    """Client for official NDMA SACHET CAP alerts (public, no auth required)."""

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

    @staticmethod
    def match_location(text: str, coastal_area: str) -> str:
        """Return 'specific', 'broad_state', or 'none' for coastal area matching."""
        if not text or _normalize_text(text) == "not specified":
            return "none"
        specific = SPECIFIC_AREA_ALIASES.get(coastal_area, [])
        if any(_has_word_match(text, alias) for alias in specific):
            return "specific"
        broad = BROAD_STATE_ALIASES.get(coastal_area, [])
        if any(_has_word_match(text, alias) for alias in broad):
            return "broad_state"
        return "none"

    @classmethod
    def _matches_coastal_area(cls, text: str, coastal_area: str) -> bool:
        """Return True if text matches the coastal area specifically or at state level."""
        return cls.match_location(text, coastal_area) != "none"

    @staticmethod
    def _parse_feed_entries(html_or_xml: str) -> list[tuple[str, str]]:
        """Extract (url, summary_text) pairs from the SACHET CAP feed."""
        matches = re.findall(r'<dd>.*?<a\s+href="([^"]+)">(.*?)</a>', html_or_xml, re.S | re.I)
        entries: list[tuple[str, str]] = []
        for url, raw_title in matches:
            title = re.sub(r"\s+", " ", raw_title).strip()
            entries.append((url.strip(), title))
        return entries

    def _fetch_cap_xml(self, xml_url: str, coastal_area: str) -> Optional[dict[str, Any]]:
        """Fetch and parse an individual CAP 1.2 XML alert."""
        try:
            resp = self.session.get(
                xml_url,
                headers={"User-Agent": "SeaSathi-AI/1.0"},
                timeout=self.timeout_seconds,
            )
            if resp.status_code != 200:
                return None
            root = ET.fromstring(resp.text)
        except (requests.RequestException, ET.ParseError):
            return None

        def _txt(path: str) -> str:
            el = root.find(path, CAP_NS)
            return el.text.strip() if el is not None and el.text else ""

        sent_raw = _txt("cap:sent")
        effective_raw = _txt("cap:info/cap:effective")
        onset_raw = _txt("cap:info/cap:onset")
        expires_raw = _txt("cap:info/cap:expires")

        timing_status, is_expired = _classify_alert_timing(
            effective_str=effective_raw,
            onset_str=onset_raw,
            expires_str=expires_raw,
            sent_str=sent_raw,
        )

        sender = _txt("cap:sender") or "Not specified"
        event = _txt("cap:info/cap:event") or "Not specified"
        headline = _txt("cap:info/cap:headline") or "Not specified"
        description = _txt("cap:info/cap:description") or "Not specified"
        area = _txt("cap:info/cap:area/cap:areaDesc") or "Not specified"

        location_match = self.match_location(f"{area} {headline} {description}", coastal_area)
        marine_related = _is_marine_alert(sender, event, headline, description, area)

        return {
            "identifier": _txt("cap:identifier") or "Not specified",
            "sender": sender,
            "event": event,
            "severity": _txt("cap:info/cap:severity") or "Not specified",
            "headline": headline,
            "description": description,
            "area": area,
            "location_match": location_match,
            "is_marine_related": marine_related,
            "issued_at": _format_ist(_parse_iso_dt(sent_raw)),
            "valid_from": _format_ist(_parse_iso_dt(onset_raw) or _parse_iso_dt(effective_raw) or _parse_iso_dt(sent_raw)),
            "onset_at": _format_ist(_parse_iso_dt(onset_raw)),
            "expires_at": _format_ist(_parse_iso_dt(expires_raw), fallback="Expiry not specified"),
            "timing_status": timing_status,
            "expired": is_expired,
            "warning": event if event != "Not specified" else (headline if headline != "Not specified" else "Active CAP Alert"),
            "source_url": xml_url,
        }

    def fetch_cap_alerts(self, coastal_area: str, max_xml_fetches: int = 5) -> MarineToolResult:
        """Fetch live CAP alerts from NDMA SACHET and filter for the selected coastal area."""
        retrieved_at = now_ist_iso()
        try:
            response = self.session.get(
                SACHET_CAP_FEED_URL,
                headers={"User-Agent": "SeaSathi-AI/1.0"},
                timeout=self.timeout_seconds,
            )
        except requests.RequestException as exc:
            return MarineToolResult(
                source_name="NDMA SACHET CAP Alert Aggregator (IMD/INCOIS)",
                source_url=SACHET_CAP_FEED_URL,
                endpoint_url=SACHET_CAP_FEED_URL,
                status="unavailable",
                message="Could not reach the official NDMA SACHET CAP alert aggregator.",
                retrieved_at=retrieved_at,
                raw_error=str(exc),
            )

        if response.status_code != 200:
            return MarineToolResult(
                source_name="NDMA SACHET CAP Alert Aggregator (IMD/INCOIS)",
                source_url=SACHET_CAP_FEED_URL,
                endpoint_url=SACHET_CAP_FEED_URL,
                status="unavailable",
                message=f"NDMA SACHET CAP feed returned HTTP {response.status_code}.",
                retrieved_at=retrieved_at,
                raw_error=f"HTTP {response.status_code}",
            )

        entries = self._parse_feed_entries(response.text)
        if not entries:
            return MarineToolResult(
                source_name="NDMA SACHET CAP Alert Aggregator (IMD/INCOIS)",
                source_url=SACHET_CAP_FEED_URL,
                endpoint_url=SACHET_CAP_FEED_URL,
                status="malformed",
                message="NDMA SACHET CAP feed returned no parseable alert entries.",
                retrieved_at=retrieved_at,
                raw_error="No <dd><a href=...> entries found",
            )

        matching_entries = [
            (url, title) for url, title in entries if self._matches_coastal_area(title, coastal_area)
        ]

        records: list[dict[str, Any]] = []
        for xml_url, _ in matching_entries[:max_xml_fetches]:
            parsed = self._fetch_cap_xml(xml_url, coastal_area)
            if parsed is not None:
                records.append(parsed)

        if not records:
            return MarineToolResult(
                source_name="NDMA SACHET CAP Alert Aggregator (IMD/INCOIS)",
                source_url=SACHET_CAP_FEED_URL,
                endpoint_url=SACHET_CAP_FEED_URL,
                status="ok",
                message=(
                    f"Retrieved {len(entries)} official alert(s) from the NDMA SACHET CAP aggregator; "
                    f"0 active or matching alerts found for {coastal_area}. "
                    "Note: SACHET is an alert aggregator (not a direct ocean forecast with wave/wind speeds), "
                    "and 0 matching alerts does NOT confirm safe sea conditions."
                ),
                retrieved_at=retrieved_at,
                records=[],
            )

        active_count = sum(1 for r in records if r.get("timing_status") == "active")
        marine_count = sum(1 for r in records if r.get("is_marine_related"))
        first = records[0]
        any_expired = any(bool(r.get("expired")) for r in records)
        return MarineToolResult(
            source_name="NDMA SACHET CAP Alert Aggregator (IMD/INCOIS)",
            source_url=first.get("source_url", SACHET_CAP_FEED_URL),
            endpoint_url=SACHET_CAP_FEED_URL,
            status="ok",
            message=(
                f"Retrieved {len(records)} CAP alert(s) matching {coastal_area} "
                f"({active_count} active, {marine_count} marine-related) from {len(entries)} feed entries. "
                "Note: SACHET is an alert aggregator and does not provide wave heights or wind-speed forecasts."
            ),
            retrieved_at=retrieved_at,
            issued_at=first.get("issued_at"),
            valid_from=first.get("valid_from"),
            validity_hours=f"Expires: {first.get('expires_at', 'Expiry not specified')}",
            is_stale=any_expired,
            records=records,
        )
