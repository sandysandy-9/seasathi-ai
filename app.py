"""SeaSathi AI – An AI Marine Information Assistant for Fishers.

Streamlit frontend providing a mobile-friendly, grounded chat interface
for coastal marine warnings and ocean state information.
"""

from __future__ import annotations

import os

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from agent.assistant import SeaSathiAssistant
from agent.bilingual_agent import MANDATORY_WARNING, BilingualMarineAgent
from tools.cap_client import SACHET_CAP_FEED_URL, CAPFeedClient
from tools.imd_client import (
    IMD_API_DOCS_URL,
    IMD_MARINE_PORTAL_URL,
    SUPPORTED_COASTAL_AREAS,
    IMDClient,
)
from tools.incois_client import INCOIS_OSF_INFO_URL, INCOIS_OSF_PORTAL_URL, INCOISClient
from tools.open_meteo_client import DEFAULT_LAT, DEFAULT_LON, OpenMeteoMarineClient, OpenMeteoWindClient
from utils.formatters import format_source_attribution, map_status_label

load_dotenv()

EXAMPLE_QUESTIONS = [
    "What are the latest sea warnings for North Andhra coast?",
    "What is the expected wave condition?",
    "Are there any fishermen warnings for South Andhra?",
    "Explain this marine bulletin in simple language.",
]

st.set_page_config(
    page_title="SeaSathi AI – Marine Assistant for Fishers",
    page_icon="🌊",
    layout="centered",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .stButton > button {
        width: 100%;
        text-align: left;
        border-radius: 8px;
        padding: 0.5rem 0.75rem;
    }
    .status-banner {
        padding: 0.75rem 1rem;
        border-radius: 8px;
        margin-bottom: 0.75rem;
        font-weight: 500;
    }
    .banner-warning {
        background-color: #fdecea;
        border-left: 5px solid #d93025;
        color: #7f1d1d;
    }
    .banner-info {
        background-color: #e8f4fd;
        border-left: 5px solid #1a73e8;
        color: #0c3d75;
    }
    .banner-caution {
        background-color: #fef7e0;
        border-left: 5px solid #f29900;
        color: #6b4500;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource
def get_assistant() -> SeaSathiAssistant:
    """Create and cache the SeaSathiAssistant instance."""
    return SeaSathiAssistant(
        imd_client=IMDClient(),
        incois_client=INCOISClient(),
        cap_client=CAPFeedClient(),
    )


@st.cache_data(ttl=300)
def get_source_status_snapshot(coastal_area: str) -> list[dict[str, str]]:
    """Fetch a lightweight status snapshot across all official marine sources."""
    a = get_assistant()
    checks = [
        a.cap_client.fetch_cap_alerts(coastal_area, max_xml_fetches=2),
        a.imd_client.fetch_coastal_bulletin(coastal_area),
        a.imd_client.check_marine_portal_status(),
        a.incois_client.fetch_ocean_state_forecast(coastal_area),
    ]
    return format_source_attribution(checks)


def init_session_state() -> None:
    """Initialize Streamlit session state variables."""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "selected_area" not in st.session_state:
        st.session_state.selected_area = SUPPORTED_COASTAL_AREAS[0]
    if "pending_question" not in st.session_state:
        st.session_state.pending_question = None


init_session_state()
assistant = get_assistant()

with st.sidebar:
    st.title("🌊 SeaSathi AI")
    st.caption("Marine Information Assistant for Fishers")
    st.warning(MANDATORY_WARNING)

    selected_area = st.selectbox(
        "Select Coastal Area",
        options=SUPPORTED_COASTAL_AREAS,
        index=SUPPORTED_COASTAL_AREAS.index(st.session_state.selected_area),
    )
    st.session_state.selected_area = selected_area

    if st.button("🔄 Refresh Data & Clear Cache"):
        st.cache_resource.clear()
        st.cache_data.clear()
        st.toast("Refreshed marine data clients.", icon="🔄")
        st.rerun()

    st.divider()
    st.subheader("Official Data Sources")
    imd_key_configured = bool(os.getenv("IMD_API_KEY", "").strip())
    gemini_key_configured = bool(os.getenv("GEMINI_API_KEY", "").strip())
    llm_key_configured = bool(os.getenv("LLM_API_KEY", "").strip())

    st.write(
        f"**IMD API Key:** {'Configured' if imd_key_configured else 'Not configured (Portal fallback)'}"
    )
    st.write(
        f"**Bilingual Gemini Key:** {'Configured (' + os.getenv('GEMINI_MODEL', 'gemini-3.5-flash-lite') + ')' if gemini_key_configured else 'Not configured'}"
    )
    st.write(
        f"**CAP Assistant Engine:** {'LLM-Assisted' if llm_key_configured else 'Deterministic Fallback'}"
    )

    st.markdown(
        f"""
        - [NDMA SACHET CAP Feed]({SACHET_CAP_FEED_URL})
        - [IMD API Reference]({IMD_API_DOCS_URL})
        - [IMD Marine Forecast Portal]({IMD_MARINE_PORTAL_URL})
        - [INCOIS Ocean State Forecast]({INCOIS_OSF_PORTAL_URL})
        - [INCOIS OSF Services Info]({INCOIS_OSF_INFO_URL})
        """
    )

    st.divider()
    st.subheader("Emergency Contacts")
    st.error(
        "**Indian Coast Guard (SAR):** `1554`\n\n"
        "**National Emergency:** `112`\n\n"
        "Always follow local Port Officer & Fisheries Department alerts."
    )

st.title("🌊 SeaSathi AI")
st.markdown(
    f"Ask about sea warnings, wave conditions, or marine bulletins for **{st.session_state.selected_area}**."
)

st.markdown(
    f'<div class="status-banner banner-warning">⚠️ {MANDATORY_WARNING}</div>',
    unsafe_allow_html=True,
)
st.markdown(
    '<div class="status-banner banner-caution">'
    "Safety Reminder: SeaSathi AI summarizes official sources only and never declares the sea safe for fishing."
    "</div>",
    unsafe_allow_html=True,
)

with st.expander("🌊 Open-Meteo 48-Hour Marine & Wind Forecast (Live Modelled Data)", expanded=False):
    st.caption(
        "Attribution: Open-Meteo Marine & Weather Forecast APIs (https://open-meteo.com/). "
        "Important: Open-Meteo provides modelled marine/weather forecast data and is NOT an official IMD safety warning or INCOIS advisory."
    )
    om_marine = OpenMeteoMarineClient().fetch_marine_forecast(DEFAULT_LAT, DEFAULT_LON, 48)
    om_wind = OpenMeteoWindClient().fetch_wind_forecast(DEFAULT_LAT, DEFAULT_LON, 48)
    st.write(
        f"**Marine API:** `{om_marine.status}` | Rows: `{om_marine.valid_row_count}/{om_marine.total_row_count}` | "
        f"Returned Coords: `({om_marine.returned_lat}, {om_marine.returned_lon})`"
    )
    st.write(
        f"**Wind API:** `{om_wind.status}` | Rows: `{om_wind.valid_row_count}/{om_wind.total_row_count}` | "
        f"Returned Coords: `({om_wind.returned_lat}, {om_wind.returned_lon})`"
    )
    if om_marine.status == "ok" and not om_marine.dataframe.empty:
        st.dataframe(om_marine.dataframe, use_container_width=True, hide_index=True)

    bilingual_q = st.text_input(
        "Ask Bilingual Marine Agent (English + Tamil via Free-Tier Gemini)",
        placeholder="Example: What will the wave height be tomorrow morning?",
        key="bilingual_q_input",
    )
    if st.button("Ask Bilingual Agent", key="ask_bilingual_btn") and bilingual_q.strip():
        b_agent = BilingualMarineAgent()
        b_out = b_agent.answer_question(bilingual_q.strip(), use_model_tool_selection=True)
        st.caption(
            f"AI-Generated: `{b_out.is_ai_generated}` | Model Status: `{b_out.model_status}` | "
            f"Tool Selection: `{b_out.tool_selection_mode}`"
        )
        st.markdown(b_out.answer)

with st.expander("📡 Data Status & Official Source Availability", expanded=True):
    st.caption(
        "Status Legend: **Live data retrieved** | **Official portal only** | "
        "**Authentication required** | **User-provided bulletin** | **Data unavailable**"
    )
    st.info(
        "Plain-Language Limitations: NDMA SACHET is an official alert aggregator (not a direct sea-state forecast "
        "with wave heights or wind speeds), and 0 matching alerts never proves the sea is safe. "
        "IMD JSON APIs require an official API key, and IMD/INCOIS web portals require opening the official links."
    )
    status_rows = get_source_status_snapshot(st.session_state.selected_area)
    if st.session_state.get("has_user_bulletin"):
        status_rows = status_rows + [
            {
                "Source": "User-Provided Bulletin",
                "Data Status": "User-provided bulletin",
                "Detail": "user_provided",
                "Issued / Updated": "See pasted text",
                "Valid From": "See pasted text",
                "Validity (hrs)": "See pasted text",
                "Retrieved At": "User session",
                "Stale / Expired": "Verify with official source",
                "Official Link": IMD_MARINE_PORTAL_URL,
            }
        ]
    st.dataframe(pd.DataFrame(status_rows), use_container_width=True, hide_index=True)

with st.expander("📋 Paste an Official IMD / INCOIS Bulletin (Safe Bulletin Explainer)", expanded=False):
    st.caption(
        "Copy text from an official IMD or INCOIS bulletin to get a plain-language breakdown. "
        "User-pasted text is always labeled **User-provided bulletin** and is never presented as live data."
    )
    with st.form("paste_bulletin_form", clear_on_submit=False):
        bulletin_source = st.selectbox(
            "Official Bulletin Source",
            options=[
                "IMD Marine Forecast / Coastal Bulletin",
                "IMD Port Warning",
                "INCOIS Ocean State Forecast",
                "Other Official Source",
            ],
        )
        bulletin_text = st.text_area(
            "Paste Official Bulletin Text",
            height=130,
            placeholder="Example: Layer: North Andhra coast | Valid From: 2026-12-08 10:00:00 | TTT Warning: NIL | Wind: North Easterly, 10 - 15 Knots | Sea Condition: Smooth to Slight",
        )
        submitted_bulletin = st.form_submit_button("Explain Official Bulletin")

    if submitted_bulletin:
        st.session_state.has_user_bulletin = True
        b_resp = assistant.process_pasted_bulletin(
            raw_text=bulletin_text,
            source_label=bulletin_source,
            selected_area=st.session_state.selected_area,
        )
        st.session_state.messages.append(
            {"role": "user", "content": f"[User-Provided Bulletin – {bulletin_source}]\n\n{bulletin_text.strip() or '(empty)'}"}
        )
        st.session_state.messages.append(
            {
                "role": "assistant",
                "content": b_resp.answer,
                "attribution": format_source_attribution(b_resp.tool_results),
                "records": [],
                "meta": {
                    "mode": b_resp.mode,
                    "intent": b_resp.routed.intent,
                    "area": b_resp.routed.coastal_area,
                    "has_active_warning": b_resp.has_active_warning,
                    "has_live_data": False,
                    "is_user_provided": True,
                },
            }
        )
        st.rerun()

with st.expander("Sample Questions (Tap to Ask)", expanded=True):
    cols = st.columns(2)
    for idx, sample_q in enumerate(EXAMPLE_QUESTIONS):
        with cols[idx % 2]:
            if st.button(sample_q, key=f"sample_q_{idx}"):
                st.session_state.pending_question = sample_q

# Render chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        if msg["role"] == "assistant":
            meta = msg.get("meta", {})
            if meta.get("is_user_provided"):
                st.markdown(
                    '<div class="status-banner banner-info">📋 User-Provided Bulletin (Not Automatically Retrieved Live Data)</div>',
                    unsafe_allow_html=True,
                )
            elif meta.get("has_active_warning"):
                st.markdown(
                    '<div class="status-banner banner-warning">⚠️ Active Official Warning Detected</div>',
                    unsafe_allow_html=True,
                )
            elif meta.get("has_live_data"):
                st.markdown(
                    '<div class="status-banner banner-info">ℹ️ Live Feed Checked (No Active Warning for Area / Ordinary Forecast)</div>',
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    '<div class="status-banner banner-caution">🔎 Live API Data Unavailable — Official Links Provided</div>',
                    unsafe_allow_html=True,
                )

            mode_label = (
                "LLM-Assisted Mode"
                if meta.get("mode") == "llm"
                else "Deterministic Mode (No LLM API Key)"
            )
            st.caption(
                f"Mode: `{mode_label}` | Intent: `{meta.get('intent', 'unknown')}` | "
                f"Area: `{meta.get('area', st.session_state.selected_area)}`"
            )

        st.markdown(msg["content"])

        if msg["role"] == "assistant" and msg.get("attribution"):
            with st.expander("Source Attribution & Timestamps"):
                attr_df = pd.DataFrame(msg["attribution"])
                st.dataframe(attr_df, use_container_width=True, hide_index=True)

            if msg.get("records"):
                with st.expander("Structured Official Bulletin Data"):
                    rec_df = pd.DataFrame(msg["records"])
                    st.dataframe(rec_df, use_container_width=True, hide_index=True)

user_input = st.chat_input("Ask about sea warnings, waves, wind, or paste a marine bulletin...")
prompt = st.session_state.pending_question or user_input
if st.session_state.pending_question:
    st.session_state.pending_question = None

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Checking official IMD & INCOIS sources..."):
            response = assistant.answer_question(prompt, st.session_state.selected_area)

        attribution_rows = format_source_attribution(response.tool_results)
        combined_records: list[dict] = []
        for res in response.tool_results:
            combined_records.extend(res.records)

        if response.has_active_warning:
            st.markdown(
                '<div class="status-banner banner-warning">⚠️ Active Official Warning Detected</div>',
                unsafe_allow_html=True,
            )
        elif response.has_live_data:
            st.markdown(
                '<div class="status-banner banner-info">ℹ️ Live Alert Feed Checked (No Matching Active Warning — Not Proof of Safe Sea)</div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                '<div class="status-banner banner-caution">🔎 Live API Data Unavailable — Official Links Provided</div>',
                unsafe_allow_html=True,
            )

        mode_label = (
            "LLM-Assisted Mode"
            if response.mode == "llm"
            else "Deterministic Mode (No LLM API Key)"
        )
        st.caption(
            f"Mode: `{mode_label}` | Intent: `{response.routed.intent}` | "
            f"Area: `{response.routed.coastal_area}`"
        )
        st.markdown(response.answer)

        if attribution_rows:
            with st.expander("Source Attribution & Timestamps"):
                st.dataframe(pd.DataFrame(attribution_rows), use_container_width=True, hide_index=True)

        if combined_records:
            with st.expander("Structured Official Bulletin Data"):
                st.dataframe(pd.DataFrame(combined_records), use_container_width=True, hide_index=True)

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": response.answer,
            "attribution": attribution_rows,
            "records": combined_records,
            "meta": {
                "mode": response.mode,
                "intent": response.routed.intent,
                "area": response.routed.coastal_area,
                "has_active_warning": response.has_active_warning,
                "has_live_data": response.has_live_data,
            },
        }
    )
