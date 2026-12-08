"""Official INCOIS Ocean State Forecast (OSF) client.

Checks availability of the official INCOIS Ocean State Forecast portals:
- https://incois.gov.in/oceanservices/osfforecast.jsp
- https://incois.gov.in/site/services/osf.jsp

Note: These official pages are interactive map-based portals and do not expose
a documented public JSON REST API for coastal text bulletins. SeaSathi AI
never scrapes undocumented endpoints or fabricates wave/wind values.
"""

from __future__ import annotations

import os
from typing import Optional

import requests

from tools.imd_client import MarineToolResult, now_ist_iso

INCOIS_OSF_PORTAL_URL = "https://incois.gov.in/oceanservices/osfforecast.jsp"
INCOIS_OSF_INFO_URL = "https://incois.gov.in/site/services/osf.jsp"


class INCOISClient:
    """Client for checking official INCOIS Ocean State Forecast availability."""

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

    def fetch_ocean_state_forecast(self, coastal_area: str) -> MarineToolResult:
        """Check official INCOIS OSF portal availability for wave, swell, and wind info."""
        retrieved_at = now_ist_iso()

        try:
            response = self.session.get(
                INCOIS_OSF_PORTAL_URL,
                headers={"User-Agent": "SeaSathi-AI/1.0"},
                timeout=self.timeout_seconds,
            )
        except requests.RequestException as exc:
            return MarineToolResult(
                source_name="INCOIS Ocean State Forecast (OSF)",
                source_url=INCOIS_OSF_PORTAL_URL,
                endpoint_url=INCOIS_OSF_PORTAL_URL,
                status="unavailable",
                message=(
                    "Could not reach the official INCOIS Ocean State Forecast portal. "
                    f"Please check {INCOIS_OSF_PORTAL_URL} or {INCOIS_OSF_INFO_URL} directly."
                ),
                retrieved_at=retrieved_at,
                raw_error=str(exc),
            )

        if response.status_code != 200:
            return MarineToolResult(
                source_name="INCOIS Ocean State Forecast (OSF)",
                source_url=INCOIS_OSF_PORTAL_URL,
                endpoint_url=INCOIS_OSF_PORTAL_URL,
                status="unavailable",
                message=(
                    f"INCOIS OSF portal returned HTTP {response.status_code}. "
                    f"Please verify directly at {INCOIS_OSF_PORTAL_URL}."
                ),
                retrieved_at=retrieved_at,
                raw_error=f"HTTP {response.status_code}",
            )

        return MarineToolResult(
            source_name="INCOIS Ocean State Forecast (OSF)",
            source_url=INCOIS_OSF_PORTAL_URL,
            endpoint_url=INCOIS_OSF_PORTAL_URL,
            status="portal_only",
            message=(
                f"INCOIS Ocean State Forecast portal is online for {coastal_area}, but it is an "
                "interactive map viewer (Significant Wave Height, Swell Height, Wave Period, Surface Winds, "
                "and Surface Currents) without a public JSON forecast API. "
                f"Open the official INCOIS map at {INCOIS_OSF_PORTAL_URL} to view live wave and wind layers."
            ),
            retrieved_at=retrieved_at,
            records=[],
        )
