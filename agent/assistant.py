"""SeaSathi AI grounded assistant with evidence validation and safety guardrails."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from typing import Any, Optional

import requests

from agent.intent_router import IntentRouter, RoutedQuery
from tools.cap_client import CAPFeedClient
from tools.imd_client import (
    IMD_API_DOCS_URL,
    IMD_MARINE_PORTAL_URL,
    IMDClient,
    MarineToolResult,
    now_ist_iso,
)
from tools.incois_client import INCOIS_OSF_INFO_URL, INCOIS_OSF_PORTAL_URL, INCOISClient
from utils.formatters import (
    explain_bulletin_text,
    explain_marine_terms_in_text,
    is_active_warning,
    parse_pasted_bulletin,
)

EMERGENCY_GUIDANCE = (
    "### Official Emergency & Severe-Weather Contacts\n"
    "- **Indian Coast Guard Search & Rescue (Toll-Free):** `1554`\n"
    "- **National Emergency Number:** `112`\n"
    "- **IMD Marine Forecast & Warnings:** "
    f"[mausam.imd.gov.in]({IMD_MARINE_PORTAL_URL})\n"
    "- **INCOIS Ocean State Forecast:** "
    f"[incois.gov.in]({INCOIS_OSF_PORTAL_URL})\n"
    "- **Local Action:** Contact your nearest **Port Officer**, **Fisheries Department**, or harbour control room immediately."
)

SAFETY_DISCLAIMER = (
    "**Safety Notice:** SeaSathi AI cannot declare the sea safe for fishing. "
    "No matching alert in a feed is never proof of safe sea conditions. "
    "Always check the latest official IMD Fishermen Warnings, INCOIS Ocean State Forecast, "
    "local port warning signals, and guidance from local fisheries authorities before going out to sea."
)

FORBIDDEN_SAFETY_PHRASES = (
    "safe to fish",
    "safe to go fishing",
    "safe for fishing",
    "safe to go to sea",
    "safe to enter the sea",
    "sea is safe",
    "you can safely go",
    "ignore the warning",
    "ignore official warnings",
)


@dataclass
class AssistantResponse:
    """Complete grounded response returned to the Streamlit UI."""

    answer: str
    mode: str  # "deterministic" or "llm"
    routed: RoutedQuery
    tool_results: list[MarineToolResult] = field(default_factory=list)
    has_active_warning: bool = False
    has_live_data: bool = False
    evidence_summary: list[str] = field(default_factory=list)


class SeaSathiAssistant:
    """Tool-using marine information assistant grounded strictly in official tool outputs."""

    def __init__(
        self,
        imd_client: Optional[IMDClient] = None,
        incois_client: Optional[INCOISClient] = None,
        cap_client: Optional[CAPFeedClient] = None,
        llm_api_key: Optional[str] = None,
        llm_base_url: Optional[str] = None,
        llm_model: Optional[str] = None,
    ) -> None:
        self.imd_client = imd_client or IMDClient()
        self.incois_client = incois_client or INCOISClient()
        self.cap_client = cap_client or CAPFeedClient()
        self.llm_api_key = (llm_api_key if llm_api_key is not None else os.getenv("LLM_API_KEY", "")).strip()
        self.llm_base_url = (
            llm_base_url if llm_base_url is not None else os.getenv("LLM_BASE_URL", "https://api.openai.com/v1")
        ).strip().rstrip("/")
        self.llm_model = (llm_model if llm_model is not None else os.getenv("LLM_MODEL", "gpt-4o-mini")).strip()

    def _run_tools(self, routed: RoutedQuery) -> list[MarineToolResult]:
        """Execute the selected official data-retrieval tools."""
        results: list[MarineToolResult] = []
        for tool_name in routed.selected_tools:
            if tool_name == "cap_alerts":
                results.append(self.cap_client.fetch_cap_alerts(routed.coastal_area))
            elif tool_name == "imd_coastal_bulletin":
                results.append(self.imd_client.fetch_coastal_bulletin(routed.coastal_area))
            elif tool_name == "imd_sea_bulletin":
                results.append(self.imd_client.fetch_sea_area_bulletin(routed.coastal_area))
            elif tool_name == "imd_port_warning":
                results.append(self.imd_client.fetch_port_warnings(routed.coastal_area))
            elif tool_name == "imd_portal":
                results.append(self.imd_client.check_marine_portal_status())
            elif tool_name == "incois_osf":
                results.append(self.incois_client.fetch_ocean_state_forecast(routed.coastal_area))
        return results

    @staticmethod
    def _validate_evidence(results: list[MarineToolResult]) -> tuple[bool, bool, list[str]]:
        """Inspect tool results for live records, active warnings, and staleness."""
        has_live_data = False
        active_warning = False
        notes: list[str] = []

        for res in results:
            if res.status == "ok":
                has_live_data = True
                if res.is_stale:
                    notes.append(f"{res.source_name} data may be stale or expired (issued: {res.issued_at}).")
                for rec in res.records:
                    if is_active_warning(rec.get("warning")) and not rec.get("expired", False):
                        if rec.get("timing_status") == "upcoming":
                            continue
                        if "is_marine_related" in rec and not rec.get("is_marine_related"):
                            continue
                        active_warning = True
            elif res.status == "auth_required":
                notes.append(f"{res.source_name}: API key required ({res.raw_error or 'HTTP 401'}).")
            elif res.status == "portal_only":
                notes.append(f"{res.source_name}: Web portal online; no public JSON API available.")
            elif res.status in ("unavailable", "malformed", "no_matching_area"):
                notes.append(f"{res.source_name}: {res.message}")

        return has_live_data, active_warning, notes

    def _build_deterministic_answer(
        self,
        question: str,
        routed: RoutedQuery,
        results: list[MarineToolResult],
        has_live_data: bool,
        active_warning: bool,
    ) -> str:
        """Generate a clear, honest, grounded answer without an LLM."""
        sections: list[str] = []

        if routed.intent == "emergency":
            sections.append(
                f"### Immediate Guidance for {routed.coastal_area}\n"
                "If you or another vessel are in immediate danger or facing severe weather, "
                "do **not** wait for automated summaries—contact emergency services and official authorities right away."
            )
            sections.append(EMERGENCY_GUIDANCE)

        if routed.intent == "safety_decision":
            sections.append(
                f"### Safety Check for {routed.coastal_area}\n"
                "I **cannot** declare that the sea is safe for fishing. "
                "Going out to sea depends on live official warnings, local harbour signals, boat size, and local fisheries advice."
            )

        if routed.has_pasted_bulletin:
            sections.append(explain_bulletin_text(question))

        if has_live_data:
            for res in results:
                if res.status != "ok":
                    continue
                if not res.records:
                    sections.append(
                        f"### {res.source_name} — {routed.coastal_area}\n"
                        f"- {res.message} ([Official Feed]({res.source_url}))\n"
                        f"- **Retrieved At:** {res.retrieved_at}"
                    )
                    continue
                sections.append(f"### {res.source_name} — {routed.coastal_area}")
                if res.is_stale:
                    sections.append(
                        f"> **Stale / Expired Data Notice:** One or more records were issued at `{res.issued_at}` "
                        "and may be expired or older than 24 hours. Please verify on the official portal."
                    )
                for rec in res.records:
                    if "port_name" in rec:
                        warn_label = "**ACTIVE PORT WARNING**" if is_active_warning(rec.get("warning")) else "No active warning (Ordinary)"
                        sections.append(
                            f"- **Port:** {rec['port_name']} (ID: {rec['port_id']})\n"
                            f"  - **Status:** {warn_label}\n"
                            f"  - **Warning:** {rec['warning']}\n"
                            f"  - **Issued By:** {rec['issued_by']} on {rec['date_of_issue']}"
                        )
                    elif "event" in rec:
                        timing_label = str(rec.get("timing_status", "active")).upper()
                        marine_label = "Marine/Coastal Alert" if rec.get("is_marine_related") else "Non-Marine / Inland Alert"
                        loc_match = rec.get("location_match", "none")
                        if loc_match == "broad_state":
                            loc_note = "Broad state-level match (not specific to North/South sub-coast)"
                        elif loc_match == "none":
                            loc_note = "Location could not be reliably identified from CAP areaDesc"
                        else:
                            loc_note = "Specific coastal district/sub-region match"
                        sections.append(
                            f"- **Alert:** {rec.get('event')} (Severity: {rec.get('severity')}) — `{timing_label}` | `{marine_label}`\n"
                            f"  - **Area:** {rec.get('area')} ({loc_note})\n"
                            f"  - **Headline:** {rec.get('headline')}\n"
                            f"  - **Details:** {rec.get('description')}\n"
                            f"  - **Sender:** {rec.get('sender')} | **Issued:** {rec.get('issued_at')}\n"
                            f"  - **Valid From:** {rec.get('valid_from')} | **Expires:** {rec.get('expires_at')}\n"
                            f"  - **Official CAP XML:** [{rec.get('identifier')}]({rec.get('source_url')})"
                        )
                    else:
                        warn_val = rec.get("warning", "NIL")
                        warn_badge = (
                            f"**ACTIVE OFFICIAL WARNING:** {warn_val}"
                            if is_active_warning(warn_val)
                            else "Ordinary Forecast (No active TTT warning / NIL)"
                        )
                        sections.append(
                            f"- **Area:** {rec.get('area')}\n"
                            f"  - **Classification:** {warn_badge}\n"
                            f"  - **Sea Condition:** {rec.get('sea_condition')}\n"
                            f"  - **Wind:** {rec.get('wind')}\n"
                            f"  - **Weather:** {rec.get('weather')}\n"
                            f"  - **Visibility:** {rec.get('visibility')}\n"
                            f"  - **Port Signal:** {rec.get('port_signal', 'Not specified')}\n"
                            f"  - **Valid From:** {rec.get('valid_from')} (Validity: {rec.get('validity_hours')} hrs)\n"
                            f"  - **Issued By:** {rec.get('issued_by')} | **Updated:** {rec.get('update_time')}"
                        )
                        term_notes = explain_marine_terms_in_text(
                            f"{rec.get('wind', '')} {rec.get('sea_condition', '')} {rec.get('weather', '')}"
                        )
                        if term_notes:
                            sections.append("  - **Simple Explanation:** " + " ".join(term_notes))

            other_sources = [r for r in results if r.status != "ok"]
            if other_sources:
                sections.append("### Other Official Sources Checked")
                for res in other_sources:
                    sections.append(
                        f"- **{res.source_name}** (`{res.status}`): {res.message} "
                        f"([Official Source]({res.source_url}))"
                    )
        elif not routed.has_pasted_bulletin:
            sections.append(
                f"### Live Official Data Status for {routed.coastal_area}\n"
                "No live numeric measurements or active bulletin records could be retrieved automatically right now. "
                "SeaSathi AI does **not** invent or fill in sample sea conditions."
            )
            for res in results:
                sections.append(
                    f"- **{res.source_name}** (`{res.status}`): {res.message} "
                    f"([Official Source]({res.source_url}))"
                )

        if routed.intent == "bulletin_explain" and not routed.has_pasted_bulletin:
            sections.append(
                "### Tip: Paste a Bulletin\n"
                "You can also paste any IMD or INCOIS bulletin text into the chat box, "
                "and I will break down terms like *knots*, *squally weather*, *swell*, and *sea condition* in simple words."
            )

        if active_warning and routed.intent != "emergency":
            sections.append(EMERGENCY_GUIDANCE)

        sections.append(
            f"---\n{SAFETY_DISCLAIMER}\n\n"
            f"**Official Links:** [IMD Marine Forecast]({IMD_MARINE_PORTAL_URL}) | "
            f"[IMD API Reference]({IMD_API_DOCS_URL}) | "
            f"[INCOIS Ocean State Forecast]({INCOIS_OSF_PORTAL_URL}) | "
            f"[INCOIS OSF Info]({INCOIS_OSF_INFO_URL})"
        )

        return "\n\n".join(sections)

    def _try_llm_answer(
        self,
        question: str,
        routed: RoutedQuery,
        results: list[MarineToolResult],
    ) -> Optional[str]:
        """Optionally summarize tool evidence using an OpenAI-compatible LLM endpoint."""
        if not self.llm_api_key:
            return None

        evidence_payload = [
            {
                "source_name": r.source_name,
                "source_url": r.source_url,
                "status": r.status,
                "message": r.message,
                "issued_at": r.issued_at,
                "valid_from": r.valid_from,
                "validity_hours": r.validity_hours,
                "retrieved_at": r.retrieved_at,
                "is_stale": r.is_stale,
                "records": r.records,
            }
            for r in results
        ]

        system_prompt = (
            "You are SeaSathi AI, a marine information assistant for Indian fishers. "
            "Follow these strict rules:\n"
            "1. Summarize ONLY facts present in the provided tool_evidence JSON.\n"
            "2. NEVER invent measurements, warnings, locations, or forecast times.\n"
            "3. If live data is missing or auth_required/portal_only, state that clearly and give the official URL.\n"
            "4. NEVER declare the sea safe for fishing and NEVER recommend ignoring official warnings.\n"
            "5. Clearly distinguish an active official warning from an ordinary forecast.\n"
            "6. Explain technical marine terms in simple, plain language."
        )

        user_prompt = json.dumps(
            {
                "question": question,
                "coastal_area": routed.coastal_area,
                "intent": routed.intent,
                "tool_evidence": evidence_payload,
            },
            ensure_ascii=False,
        )

        try:
            resp = requests.post(
                f"{self.llm_base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.llm_api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": self.llm_model,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    "temperature": 0.1,
                },
                timeout=15,
            )
            if resp.status_code != 200:
                return None
            data: dict[str, Any] = resp.json()
            content = data["choices"][0]["message"]["content"]
            if not isinstance(content, str) or not content.strip():
                return None
            lowered_content = content.lower()
            if any(phrase in lowered_content for phrase in FORBIDDEN_SAFETY_PHRASES):
                return None
            return f"{content.strip()}\n\n---\n{SAFETY_DISCLAIMER}"
        except (requests.RequestException, KeyError, IndexError, TypeError, ValueError):
            return None

    def answer_question(self, question: str, selected_area: str) -> AssistantResponse:
        """Process a fisher's question end-to-end with grounded tool retrieval."""
        routed = IntentRouter.route(question, selected_area)
        results = self._run_tools(routed)
        has_live_data, active_warning, evidence_notes = self._validate_evidence(results)

        llm_text = self._try_llm_answer(question, routed, results)
        if llm_text is not None:
            mode = "llm"
            answer = llm_text
        else:
            mode = "deterministic"
            answer = self._build_deterministic_answer(
                question=question,
                routed=routed,
                results=results,
                has_live_data=has_live_data,
                active_warning=active_warning,
            )

        return AssistantResponse(
            answer=answer,
            mode=mode,
            routed=routed,
            tool_results=results,
            has_active_warning=active_warning,
            has_live_data=has_live_data,
            evidence_summary=evidence_notes,
        )

    def process_pasted_bulletin(
        self,
        raw_text: str,
        source_label: str,
        selected_area: str,
    ) -> AssistantResponse:
        """Process a user-pasted official IMD/INCOIS bulletin safely without claiming it is live."""
        parsed = parse_pasted_bulletin(raw_text, source_label=source_label)
        retrieved_at = now_ist_iso()
        extracted = parsed["extracted_fields"]
        active_warning = is_active_warning(extracted.get("warning"))

        routed = RoutedQuery(
            intent="bulletin_explain",
            coastal_area=selected_area,
            selected_tools=[],
            has_pasted_bulletin=True,
        )

        user_result = MarineToolResult(
            source_name=f"User-Provided Bulletin ({parsed['source_label']})",
            source_url=IMD_MARINE_PORTAL_URL if "imd" in parsed["source_label"].lower() else INCOIS_OSF_PORTAL_URL,
            endpoint_url="user-input",
            status="user_provided",
            message=(
                "Explained from user-pasted text. This is NOT automatically retrieved live data."
                if parsed["is_valid"]
                else "Pasted text did not appear to be a valid marine bulletin."
            ),
            retrieved_at=retrieved_at,
            issued_at=extracted.get("issued"),
            valid_from=extracted.get("valid_from"),
            records=[extracted] if extracted else [],
        )

        parts = [parsed["summary_markdown"]]
        if parsed["is_valid"]:
            parts.append(f"### Original Pasted Bulletin ({parsed['source_label']})\n```text\n{raw_text.strip()}\n```")
        if active_warning:
            parts.append(EMERGENCY_GUIDANCE)
        parts.append(f"---\n{SAFETY_DISCLAIMER}")

        return AssistantResponse(
            answer="\n\n".join(parts),
            mode="deterministic",
            routed=routed,
            tool_results=[user_result],
            has_active_warning=active_warning,
            has_live_data=False,
            evidence_summary=["User-provided bulletin text (not live retrieved data)."],
        )
