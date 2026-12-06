"""Alerts and Incident Management Streamlit Page for AI-WAF.

Provides real-time inspection, triage, and state management for security alerts.
"""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import time
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

import streamlit as st

from dashboard import db_reader

st.set_page_config(
    page_title="AI-WAF - Security Incidents & Alerts",
    layout="wide",
    page_icon="🚨",
)


def render_alert_metrics(alert_counts: Dict[str, int]) -> None:
    """Render metric cards partitioning alert count by severity level."""
    col1, col2, col3, col4 = st.columns(4)
    high_count = alert_counts.get("high", 0) + alert_counts.get("critical", 0)
    med_count = alert_counts.get("medium", 0)
    info_count = alert_counts.get("info", 0) + alert_counts.get("low", 0)
    total_new = high_count + med_count + info_count

    col1.metric("Active Incidents", total_new, help="Unresolved alerts awaiting triage")
    col2.metric("Critical / High Severity", high_count, delta=f"{high_count} urgent", delta_color="inverse")
    col3.metric("Medium Severity", med_count, delta=f"{med_count} warnings")
    col4.metric("Informational / Low", info_count)


def render_alert_filters() -> tuple[Optional[str], Optional[str]]:
    """Render sidebar or header filters for alert severity and lifecycle status."""
    col1, col2 = st.columns(2)
    with col1:
        status_sel = st.selectbox("Status Filter", ["All", "new", "acknowledged", "resolved"], index=1)
    with col2:
        severity_sel = st.selectbox("Severity Filter", ["All", "critical", "high", "medium", "info"], index=0)

    status = None if status_sel == "All" else status_sel
    severity = None if severity_sel == "All" else severity_sel
    return status, severity


def render_alert_item(alert: Dict[str, Any]) -> None:
    """Render an individual alert record card with severity color coding and actions."""
    sev = str(alert.get("severity", "medium")).lower()
    sev_icon = "🔴" if sev in ("critical", "high") else ("🟠" if sev == "medium" else "🔵")

    created = alert.get("created_at", "")
    try:
        ts_float = float(created)
        time_str = datetime.fromtimestamp(ts_float, tz=timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    except Exception:
        time_str = str(created)

    title = f"{sev_icon} [{sev.upper()}] {alert.get('attack_type', 'UNKNOWN').upper()} — IP: {alert.get('client_ip', 'unknown')}"
    
    with st.expander(title, expanded=(alert.get("status") in ("new", "open"))):
        col_meta1, col_meta2, col_meta3 = st.columns(3)
        col_meta1.markdown(f"**Target Path:** `{alert.get('path', '/')}`")
        col_meta2.markdown(f"**Occurrences:** `{alert.get('count', 1)}`")
        col_meta3.markdown(f"**Status:** `{alert.get('status', 'new').upper()}`")

        col_meta4, col_meta5, col_meta6 = st.columns(3)
        col_meta4.markdown(f"**Rule Triggered:** `{alert.get('rule_id') or 'N/A'}`")
        col_meta5.markdown(f"**Confidence:** `{float(alert.get('confidence', 0.0)):.2f}`")
        col_meta6.markdown(f"**Timestamp:** `{time_str}`")

        snippet = alert.get("payload_snippet")
        if snippet:
            st.markdown("**Inspected Payload Snippet (XSS-Safe View):**")
            # Strict XSS safety: render via st.code or st.text (Invariant 11)
            st.code(snippet, language="text")

        # Triage Action Buttons
        col_btn1, col_btn2, _ = st.columns([1, 1, 3])
        alert_id = str(alert.get("id"))
        current_status = alert.get("status")

        if current_status in ("new", "open"):
            with col_btn1:
                if st.button("Acknowledge", key=f"ack_{alert_id}"):
                    db_reader.update_alert_status(alert_id, "acknowledged")
                    st.rerun()
            with col_btn2:
                if st.button("Resolve", key=f"res_{alert_id}"):
                    db_reader.update_alert_status(alert_id, "resolved")
                    st.rerun()
        elif current_status == "acknowledged":
            with col_btn1:
                if st.button("Mark Resolved", key=f"res_{alert_id}"):
                    db_reader.update_alert_status(alert_id, "resolved")
                    st.rerun()


def handle_new_high_severity_toasts(alerts: List[Dict[str, Any]]) -> None:
    """Trigger Streamlit toast notifications for newly detected high-severity alerts."""
    high_alerts = [a for a in alerts if a.get("status") in ("new", "open") and a.get("severity") in ("critical", "high")]
    if high_alerts and "last_toast_alert_id" not in st.session_state:
        st.session_state["last_toast_alert_id"] = high_alerts[0].get("id")
        st.toast(f"🚨 New High Severity Threat: {high_alerts[0].get('attack_type')} from {high_alerts[0].get('client_ip')}", icon="⚠️")


@st.fragment(run_every=timedelta(seconds=2))
def alerts_live_fragment() -> None:
    """Streamlit fragment handling auto-refreshing alert feeds and triage actions."""
    # 1. Header & Metric overview
    alert_counts = db_reader.get_new_alert_counts()
    render_alert_metrics(alert_counts)
    st.divider()

    # 2. Filters
    status, severity = render_alert_filters()

    # 3. Incident List
    alerts = db_reader.get_alerts(status=status, severity=severity)
    handle_new_high_severity_toasts(alerts)

    if alerts:
        st.markdown(f"**Displaying {len(alerts)} Incident(s):**")
        for alert in alerts:
            render_alert_item(alert)
    else:
        st.success("🎉 No security incidents matching current filter criteria.")


def main() -> None:
    """Main page entry point for the Alerts triage view."""
    st.title("🚨 Security Incident Triage & Alerts")
    st.caption("Live correlation, deduplication, and manual analyst incident response")
    alerts_live_fragment()


if __name__ == "__main__":
    main()
