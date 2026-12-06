"""Main Streamlit application for the AI-WAF Monitoring Dashboard.

Renders real-time telemetry, traffic volumes, threat breakdowns,
and interactive event auditing logs.
"""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import time
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from dashboard import db_reader

# Configure Streamlit page parameters
st.set_page_config(
    page_title="AI-WAF Security Operations Center",
    layout="wide",
    page_icon="🛡️",
    initial_sidebar_state="expanded",
)


def render_header() -> None:
    """Render page title, status indicator, and descriptive subtitle."""
    col1, col2 = st.columns([4, 1])
    with col1:
        st.title("🛡️ AI-WAF Security Operations Center")
        st.caption("Layer 7 Next-Gen Adaptive Reverse Proxy Firewall & Real-Time Threat Intelligence")
    with col2:
        st.success("🟢 WAF Engine Active")
        st.caption(f"Last updated: {datetime.now(timezone.utc).strftime('%H:%M:%S UTC')}")


def render_metric_cards(event_counts: Dict[str, int]) -> None:
    """Render the top-level KPI metrics cards."""
    total = event_counts.get("total", 0)
    blocked = event_counts.get("blocked", 0)
    allowed = event_counts.get("allowed", 0)
    monitor = event_counts.get("monitor", 0)
    block_rate = (blocked / total * 100) if total > 0 else 0.0

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Requests", f"{total:,}", help="Cumulative requests processed through proxy gateway")
    col2.metric("Blocked Attacks", f"{blocked:,}", delta=f"{blocked} threats blocked", delta_color="inverse")
    col3.metric("Allowed Requests", f"{allowed:,}", delta=f"{allowed} clean requests")
    col4.metric("Threat Block Rate", f"{block_rate:.1f}%", help="Percentage of traffic intercepted as malicious")


def render_timeline_chart(timeline_data: List[Dict[str, Any]]) -> None:
    """Render Plotly time series chart of requests colored by action."""
    st.subheader("Traffic Activity (Last Hour)")
    if timeline_data:
        df = pd.DataFrame(timeline_data)
        if "bucket" in df.columns:
            df["time"] = pd.to_datetime(df["bucket"], unit="s", errors="coerce")
        else:
            df["time"] = df.index

        fig = px.line(
            df,
            x="time",
            y="count",
            color="action",
            color_discrete_map={"allow": "#28a745", "block": "#dc3545", "monitor": "#ffc107"},
            markers=True,
            title="Requests by Action over Time",
        )
        fig.update_layout(xaxis_title="Time", yaxis_title="Request Count", margin=dict(l=20, r=20, t=40, b=20))
        st.plotly_chart(fig, width='stretch')
    else:
        st.info("No traffic recorded within the selected timeframe.")


def render_attack_distribution_chart(attack_data: List[Dict[str, Any]]) -> None:
    """Render Plotly chart depicting distribution across attack categories."""
    st.subheader("Threat Vectors Breakdown")
    if attack_data:
        df = pd.DataFrame(attack_data)
        fig = px.pie(
            df,
            names="attack_type",
            values="count",
            title="Distribution by Attack Vector",
            hole=0.45,
            color_discrete_sequence=px.colors.qualitative.Bold,
        )
        fig.update_traces(textposition="inside", textinfo="percent+label")
        fig.update_layout(margin=dict(l=20, r=20, t=40, b=20))
        st.plotly_chart(fig, width='stretch')
    else:
        st.info("No attack events detected yet.")


def render_top_ips_table(top_ips: List[Dict[str, Any]]) -> None:
    """Render dataframe view displaying top offending IP addresses."""
    st.subheader("Top Malicious IPs")
    if top_ips:
        df = pd.DataFrame(top_ips)
        if "last_seen" in df.columns:
            df["last_seen"] = pd.to_datetime(df["last_seen"], unit="s", errors="coerce").dt.strftime("%Y-%m-%d %H:%M:%S")
        df = df.rename(columns={"source_ip": "Client IP", "count": "Attacks Count", "last_seen": "Last Incident"})
        st.dataframe(df, width='stretch', hide_index=True)
    else:
        st.info("No malicious IP strikes recorded.")


def render_events_explorer(since_timestamp: float) -> None:
    """Render interactive telemetry events table with multi-dimensional filtering."""
    st.subheader("Interactive Telemetry Explorer")
    
    col1, col2, col3 = st.columns([1, 1, 2])
    with col1:
        action_filter = st.selectbox("Action Filter", ["All", "block", "allow", "monitor"], index=0)
    with col2:
        attack_filter = st.selectbox(
            "Attack Type",
            ["All", "sqli", "xss", "path_traversal", "command_injection", "rate_limit", "blacklisted_ip"],
            index=0,
        )

    act_val = None if action_filter == "All" else action_filter
    atk_val = None if attack_filter == "All" else attack_filter

    events = db_reader.get_recent_events(
        since=since_timestamp,
        limit=100,
        action=act_val,
        attack_type=atk_val,
    )

    if events:
        df_events = pd.DataFrame(events)
        if "timestamp" in df_events.columns:
            df_events["time"] = pd.to_datetime(df_events["timestamp"], unit="s", errors="coerce").dt.strftime("%H:%M:%S")

        display_cols = [c for c in ["time", "client_ip", "method", "path", "action", "layer", "attack_type", "confidence", "rule_id", "processing_time_ms", "payload_snippet"] if c in df_events.columns]
        st.dataframe(df_events[display_cols], width='stretch', hide_index=True)
    else:
        st.info("No matching telemetry events found.")


@st.fragment(run_every=timedelta(seconds=2))
def dashboard_live_fragment() -> None:
    """Streamlit fragment handling auto-refreshing dashboard visualization components."""
    # Look back 24 hours by default
    since_ts = time.time() - 86400

    # 1. Header
    render_header()
    st.divider()

    # 2. KPI Metrics
    counts = db_reader.get_event_counts(since=since_ts)
    render_metric_cards(counts)
    st.divider()

    # 3. Main Visualizations Grid
    col_chart1, col_chart2 = st.columns(2)
    with col_chart1:
        timeline_data = db_reader.get_events_timeline(since=since_ts, bucket_seconds=60)
        render_timeline_chart(timeline_data)
    with col_chart2:
        attack_dist = db_reader.get_attack_distribution(since=since_ts)
        render_attack_distribution_chart(attack_dist)

    st.divider()

    # 4. Top Malicious Actors
    top_ips = db_reader.get_top_ips(since=since_ts, limit=10)
    render_top_ips_table(top_ips)
    st.divider()

    # 5. Granular Telemetry Explorer
    render_events_explorer(since_ts)


def main() -> None:
    """Entry point to initialize and assemble the AI-WAF Streamlit dashboard."""
    with st.sidebar:
        st.image("https://raw.githubusercontent.com/OWASP/owasp-masvs/master/assets/images/logo.png", width=120)
        st.title("AI-WAF Engine")
        st.markdown("**Version:** 1.0.0")
        st.markdown("**Protection Layers:**")
        st.markdown("- 🚦 Token Bucket Rate Limiter")
        st.markdown("- 🧹 7-Stage Normalizer")
        st.markdown("- 📜 28 Regex Signatures (ReDoS Safe)")
        st.markdown("- 🤖 TF-IDF + Logistic Regression")
        st.divider()
        st.info("Dashboard auto-refreshes every 2 seconds via SQLite WAL mode.")

    dashboard_live_fragment()


if __name__ == "__main__":
    main()
