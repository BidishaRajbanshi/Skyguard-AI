"""SkyGuard AI - premium Streamlit dashboard.

Run from the project folder:
    python -m streamlit run app.py
"""

from __future__ import annotations

import pandas as pd
import streamlit as st
import altair as alt

from src.dashboard import (
    build_if_investigation,
    build_rule_investigation,
    download_df,
    filter_if_flags,
    filter_rule_flags,
    fmt_metric,
    if_threshold,
    load_confusion_matrices,
    load_evaluation_summary,
    load_if_predictions,
    load_overall_metrics,
    load_per_fault_type_metrics,
    load_review_status,
    load_rule_flags,
    load_rule_summary,
    load_sensor_data,
    load_validation_report,
    method_overlap,
    missing_output_message,
    neighborhood,
    outputs_dir,
    overview_counts,
    review_status_for,
    save_review_status,
    score_convention_text,
    sensor_label,
)

alt.themes.enable("dark")

st.set_page_config(page_title="SkyGuard AI", layout="wide", page_icon="SG")

# ---------- premium theme ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
.stApp {
  background:
    radial-gradient(1200px 700px at 8% -5%, rgba(34,211,238,0.10) 0%, transparent 60%),
    radial-gradient(900px 500px at 95% 10%, rgba(167,139,250,0.08) 0%, transparent 55%),
    radial-gradient(1000px 600px at 50% 110%, rgba(59,130,246,0.07) 0%, transparent 60%),
    linear-gradient(180deg, #070b14 0%, #0b1220 40%, #070b14 100%);
  color: #e2e8f0;
}
.block-container { padding-top: 1.4rem; padding-bottom: 2.5rem; max-width: 1500px; }
h1,h2,h3,h4 { color:#f1f5f9; letter-spacing:-0.02em; font-weight:700; }
.sg-hero { background: linear-gradient(135deg, rgba(34,211,238,0.12), rgba(167,139,250,0.08) 60%, rgba(59,130,246,0.05)); border:1px solid rgba(34,211,238,0.25); border-radius:20px; padding:28px 32px; margin-bottom:18px; box-shadow: 0 20px 60px rgba(0,0,0,0.4), inset 0 1px 0 rgba(255,255,255,0.05); position:relative; overflow:hidden; }
.sg-hero::before { content:""; position:absolute; inset:0; background: radial-gradient(600px 200px at 80% 0%, rgba(34,211,238,0.15), transparent 70%); pointer-events:none; }
.sg-eyebrow { color:#22d3ee; font-size:0.78rem; font-weight:700; letter-spacing:0.18em; text-transform:uppercase; margin-bottom:8px; }
.sg-headline { font-size:2.6rem; font-weight:800; line-height:1.1; margin:0 0 10px 0; background: linear-gradient(90deg,#e2e8f0 0%,#22d3ee 60%,#a78bfa 100%); -webkit-background-clip:text; -webkit-text-fill-color:transparent; }
.sg-sub { color:#94a3b8; font-size:1.05rem; max-width:760px; line-height:1.5; }
.sg-card { background: linear-gradient(180deg, rgba(19,28,46,0.85), rgba(11,18,32,0.9)); border:1px solid rgba(31,42,68,0.9); border-radius:16px; padding:18px 20px; margin-bottom:14px; box-shadow: 0 12px 32px rgba(0,0,0,0.35), inset 0 1px 0 rgba(255,255,255,0.04); backdrop-filter: blur(6px); transition: transform .18s ease, border-color .18s ease; }
.sg-card:hover { transform: translateY(-2px); border-color: rgba(34,211,238,0.35); }
.sg-card-title { color:#94a3b8; font-size:0.78rem; font-weight:600; text-transform:uppercase; letter-spacing:0.1em; margin-bottom:6px; }
.sg-card-value { color:#22d3ee; font-size:1.9rem; font-weight:800; line-height:1; }
.sg-card-detail { color:#64748b; font-size:0.8rem; margin-top:6px; }
.sg-badge { display:inline-block; padding:4px 12px; border-radius:999px; font-size:0.75rem; font-weight:600; border:1px solid; }
.sg-ok { background:rgba(34,197,94,0.12); color:#22c55e; border-color:rgba(34,197,94,0.35); }
.sg-warn { background:rgba(245,158,11,0.12); color:#f59e0b; border-color:rgba(245,158,11,0.35); }
.sg-alert { background:rgba(239,68,68,0.12); color:#ef4444; border-color:rgba(239,68,68,0.35); }
.sg-info { background:rgba(34,211,238,0.12); color:#22d3ee; border-color:rgba(34,211,238,0.35); }
.sg-muted { color:#94a3b8; font-size:0.88rem; line-height:1.5; }
.sg-section { margin-top:6px; margin-bottom:10px; }
[data-testid="stMetric"] { background:linear-gradient(180deg,rgba(19,28,46,0.9),rgba(11,18,32,0.95)); border:1px solid rgba(31,42,68,0.9); border-radius:14px; padding:14px 16px; }
[data-testid="stMetric"] label { color:#94a3b8 !important; font-size:0.78rem !important; text-transform:uppercase; letter-spacing:0.08em; }
[data-testid="stMetric"] [data-testid="stMetricValue"] { color:#22d3ee; font-weight:800; }
.stTabs [data-baseweb="tab"] { color:#94a3b8; }
.stTabs [aria-selected="true"] { color:#22d3ee !important; border-bottom-color:#22d3ee !important; }
div[data-testid="stDataFrame"] { border:1px solid rgba(31,42,68,0.9); border-radius:12px; overflow:hidden; }
.stButton>button { background:linear-gradient(180deg,#1e293b,#0f172a); color:#e2e8f0; border:1px solid #334155; border-radius:10px; font-weight:600; transition: all .15s ease; }
.stButton>button:hover { border-color:#22d3ee; color:#22d3ee; box-shadow:0 0 0 3px rgba(34,211,238,0.15); }
.stSelectbox label, .stSlider label, .stRadio label, .stMultiselect label { color:#cbd5e1 !important; font-size:0.85rem; }
.stCaption { color:#64748b !important; }
/* sidebar */
section[data-testid="stSidebar"] { background: linear-gradient(180deg,#0a0f1c,#070b14); border-right:1px solid #1f2a44; }
section[data-testid="stSidebar"] .stRadio label { color:#cbd5e1; }
/* animated background grid */
.sg-grid { position:fixed; inset:0; pointer-events:none; z-index:0; opacity:0.06; background-image: linear-gradient(rgba(34,211,238,0.4) 1px, transparent 1px), linear-gradient(90deg, rgba(34,211,238,0.4) 1px, transparent 1px); background-size: 48px 48px; mask-image: radial-gradient(ellipse 80% 60% at 50% 40%, black 30%, transparent 80%); }
</style>
<div class="sg-grid"></div>
""", unsafe_allow_html=True)

DISCLAIMER = ("An anomaly flag is a **candidate for investigation**, not a confirmed "
              "sensor fault. Nothing here deletes or corrects data.")

# ---------- branded header ----------
hc1, hc2 = st.columns([3, 1])
with hc1:
    st.markdown('<p class="sg-title">SkyGuard AI</p>', unsafe_allow_html=True)
    st.markdown('<p class="sg-sub">Weather Intelligence Platform &middot; '
                'AWS sensor anomaly screening &middot; historical analysis, 2024</p>',
                unsafe_allow_html=True)
with hc2:
    st.markdown('<div style="text-align:right;padding-top:8px;">'
                '<span class="sg-badge sg-info">HISTORICAL DATA</span></div>',
                unsafe_allow_html=True)
st.caption(DISCLAIMER)

with st.sidebar:
    st.markdown("### Navigation")
    page = st.radio("Page", [
        "1  Overview",
        "2  Explore sensor data",
        "3  Anomaly investigation",
        "4  Understand the methods",
        "5  Evaluation",
        "6  Data quality & methodology",
    ], label_visibility="collapsed")
    st.markdown("---")
    st.markdown("**How to use**")
    st.markdown("1. Check **Overview** for dataset health.\n"
                "2. **Explore** a sensor and date range.\n"
                "3. **Investigate** flagged readings.\n"
                "4. **Methods** explains scores.\n"
                "5. **Evaluation** shows synthetic-fault metrics.\n"
                "6. **Data quality** lists limitations.")
    st.markdown("---")
    st.caption("All numbers come from saved artifacts under `outputs/`. "
               "No live station connection.")

COLORS = {"temp": "#22d3ee", "rhum": "#a78bfa", "pres": "#f59e0b",
           "flag": "#ef4444", "normal": "#334155"}


def _missing(name):
    st.error(missing_output_message(outputs_dir() / name))


def _card(title, value, detail="", accent="#22d3ee"):
    st.markdown(
        f'<div class="sg-card"><div class="sg-card-title">{title}</div>'
        f'<div class="sg-card-value" style="color:{accent};">{value}</div>'
        f'<div class="sg-card-detail">{detail}</div></div>',
        unsafe_allow_html=True)


def altair_sensor_chart(df, sensor, flags=None):
    ytitle = {"temp": "Temperature (deg C, assumed)",
              "rhum": "Relative humidity (%)",
              "pres": "pres (UNCONFIRMED)"}[sensor]
    base = alt.Chart(df).mark_line(color=COLORS[sensor], strokeWidth=1.4).encode(
        x=alt.X("time:T", title="Time"),
        y=alt.Y(f"{sensor}:Q", title=ytitle),
        tooltip=["time:T", alt.Tooltip(f"{sensor}:Q", format=".2f")],
    ).properties(height=360)
    if flags is not None and not flags.empty:
        pts = alt.Chart(flags).mark_point(color=COLORS["flag"], size=90,
                                         filled=True, shape="diamond").encode(
            x="time:T", y=alt.Y(f"{sensor}:Q"),
            tooltip=["time:T", "rule:N", alt.Tooltip("value:Q", format=".2f")])
        return base + pts
    return base


def altair_hist(df, sensor):
    return alt.Chart(df).mark_bar(color=COLORS[sensor], opacity=0.8).encode(
        x=alt.X(f"{sensor}:Q", bin=alt.Bin(maxbins=40), title=sensor),
        y=alt.Y("count()", title="Count"),
        tooltip=[alt.Tooltip(f"{sensor}:Q", bin=True), "count()"],
    ).properties(height=240)


def altair_scatter(df, x, y):
    return alt.Chart(df).mark_circle(size=10, opacity=0.22,
                                     color="#22d3ee").encode(
        x=alt.X(f"{x}:Q", title=x), y=alt.Y(f"{y}:Q", title=y),
        tooltip=[f"{x}:Q", f"{y}:Q"]).properties(height=240)


# ============================================================ 1. Overview ===
if page.startswith("1"):
    st.header("Is everything okay?")
    st.write("SkyGuard AI screens hourly temperature, relative humidity and a "
             "pressure-related field from one automatic weather station. "
             "Everything below is **historical analysis** of a saved 2024 "
             "dataset - there is no live station connection.")

    counts = overview_counts()
    if counts["dataset"]:
        d = counts["dataset"]
        c1, c2, c3 = st.columns(3)
        c1.metric("Readings analysed", f"{d['n_rows']:,}")
        c2.metric("Period start", str(d["time_min"])[:10])
        c3.metric("Period end", str(d["time_max"])[:10])
    else:
        _missing("validation_report.json")

    # hero metric cards
    if counts["rule"] and counts["isolation_forest"]:
        r = counts["rule"]; i = counts["isolation_forest"]
        ov = method_overlap(load_rule_flags(), load_if_predictions())
        st.markdown('<div class="sg-section"></div>', unsafe_allow_html=True)
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            _card("Total observations", f"{counts['dataset']['n_rows']:,}",
                  "Hourly rows, 2024 (leap year)", "#22d3ee")
        with c2:
            _card("Rule-based flags", r["n_rows_flagged"],
                  f"{r['n_records']} rule records; by variable {r['by_variable']}",
                  "#f59e0b")
        with c3:
            _card("Isolation Forest flags", i["n_flagged"],
                  i["coverage"], "#a78bfa")
        with c4:
            _card("Unique flagged timestamps",
                  ov["rule_total"] + ov["if_total"] - ov["both"],
                  f"overlap (both) = {ov['both']}", "#22c55e")

    data = load_sensor_data()
    if data is not None:
        st.markdown('<div class="sg-section"></div>', unsafe_allow_html=True)
        sel = st.selectbox("Preview parameter", ["temp", "rhum", "pres"],
                           format_func=sensor_label, key="ov_sensor")
        rng = st.slider("Preview range", min_value=data["time"].min().date(),
                        max_value=data["time"].max().date(),
                        value=(data["time"].min().date(),
                               data["time"].max().date()),
                        format="YYYY-MM-DD", key="ov_range")
        m = (data["time"].dt.date >= rng[0]) & (data["time"].dt.date <= rng[1])
        st.altair_chart(altair_sensor_chart(data.loc[m], sel), use_container_width=True)
        st.caption("Each point is one hourly reading. Smooth seasonal curves "
                   "are normal; sharp spikes, flat runs or sudden steps are the "
                   "unusual points worth investigating.")

    st.info(DISCLAIMER)
    st.markdown("### Key findings")
    st.markdown(
        "- Dataset structurally clean: no missing values, duplicate timestamps, "
        "or gaps across 2024.\n"
        "- Rule-based detector raised 265 row flags (287 records); mostly "
        "pressure jump flags (213 of 287).\n"
        "- Isolation Forest flagged only 4 of 4,416 held-out rows (0.09%).\n"
        "- On synthetic faults: rule-based recall 0.245 / F1 0.218; Isolation "
        "Forest recall 0.011 / F1 0.020. These are controlled-test results, "
        "not real-world accuracy."
    )
    st.markdown("**Next step:** open **3. Anomaly investigation** to inspect "
                "flagged readings and their reasons.")


# ================================================= 2. Explore sensor data ===
elif page.startswith("2."):
    st.header("What are the sensors reporting?")
    data = load_sensor_data()
    if data is None:
        _missing("skyguard_cleaned_data.csv")
        st.stop()

    sensor = st.selectbox("Parameter", ["temp", "rhum", "pres"],
                          format_func=sensor_label)
    tmin, tmax = data["time"].min().date(), data["time"].max().date()
    start, end = st.slider("Date range", min_value=tmin, max_value=tmax,
                           value=(tmin, tmax), format="YYYY-MM-DD")
    mask = (data["time"].dt.date >= start) & (data["time"].dt.date <= end)
    view = data.loc[mask]

    detector_choice = st.radio("Overlay flags from", ["none", "rule_based",
                                                     "isolation_forest"],
                               horizontal=True)
    unit_note = ("units/provenance UNCONFIRMED" if sensor == "pres"
                 else "assumed units from source CSV")
    st.caption(f"{sensor_label(sensor)} | {unit_note}")

    flags_df = None
    if detector_choice == "rule_based":
        flags = filter_rule_flags(load_rule_flags(), sensors=[sensor])
        if flags is not None:
            fm = (flags["time"].dt.date >= start) & (flags["time"].dt.date <= end)
            flags_df = flags.loc[fm]
    elif detector_choice == "isolation_forest":
        preds = load_if_predictions()
        if preds is not None:
            pm = (preds["time"].dt.date >= start) & (preds["time"].dt.date <= end)
            pview = preds.loc[pm]
            if len(pview):
                st.altair_chart(alt.Chart(pview).mark_line(color="#f59e0b").encode(
                    x="time:T", y="anomaly_score:Q",
                    tooltip=["time:T", alt.Tooltip("anomaly_score:Q", format=".4f")],
                ).properties(title="Isolation Forest anomaly score (higher = more unusual)",
                            height=220), use_container_width=True)
                st.caption(f"{int(pview['is_anomaly'].sum())} flagged row(s) in "
                           "this range. Scores exist only for Jul-Dec 2024. "
                           "Higher score = more unusual.")
            else:
                st.caption("No Isolation Forest scores in this range.")

    st.altair_chart(altair_sensor_chart(view, sensor, flags_df),
                    use_container_width=True)
    st.caption(f"X: time. Y: {sensor} ({unit_note}). "
               f"{len(view):,} hourly readings. Smooth seasonal curves are "
               "normal; sharp spikes, flat runs or sudden steps are unusual.")

    if flags_df is not None:
        if len(flags_df):
            st.caption(f"{len(flags_df)} rule-based flag(s) for {sensor}.")
            st.dataframe(flags_df[["time", "rule", "value", "threshold",
                                   "severity"]],
                         use_container_width=True, hide_index=True)
        else:
            st.caption("No rule-based flags for this sensor in this range.")

    st.subheader("Inspect one reading")
    if len(view):
        ts = st.selectbox("Timestamp", view["time"].dt.strftime(
            "%Y-%m-%d %H:%M:%S").tolist())
        row = view[view["time"].dt.strftime("%Y-%m-%d %H:%M:%S") == ts].iloc[0]
        st.write(f"**{ts}** | temp={row['temp']}  rhum={row['rhum']}  "
                 f"pres={row['pres']}")
        if flags_df is not None and len(flags_df):
            hit = flags_df[flags_df["time"].dt.strftime(
                "%Y-%m-%d %H:%M:%S") == ts]
            if len(hit):
                st.warning(f"Rule flag: {hit.iloc[0]['rule']} "
                           f"(threshold {hit.iloc[0]['threshold']}) - "
                           f"{hit.iloc[0].get('explanation', '')}")
            else:
                st.success("No rule flag for this reading.")
    else:
        st.info("No readings in the selected range.")

    st.subheader("Distribution and relationships")
    c1, c2 = st.columns(2)
    with c1:
        st.altair_chart(altair_hist(view, sensor), use_container_width=True)
        st.caption(f"Histogram of {sensor}. A single broad peak is normal; "
                   "isolated bars far from the peak are unusual values.")
    with c2:
        other = "rhum" if sensor == "temp" else "temp"
        st.altair_chart(altair_scatter(view, sensor, other),
                        use_container_width=True)
        st.caption(f"{sensor} vs {other}. Shows how the two parameters move "
                   "together (temp and humidity are strongly anti-correlated).")


# ================================================= 3. Anomaly investigation ===
elif page.startswith("3."):
    st.header("What did SkyGuard AI detect?")
    st.write("A searchable list of detections. Flagged readings are candidates "
             "for review - they may be sensor faults, legitimate weather "
             "events, communication problems, or other data-quality issues.")

    rule_flags = load_rule_flags()
    if_preds = load_if_predictions()
    data = load_sensor_data()

    det_filter = st.multiselect("Detector", ["rule_based", "isolation_forest"],
                                default=["rule_based", "isolation_forest"])
    sensor_filter = st.multiselect("Sensor (rule-based only)",
                                   ["temp", "rhum", "pres"],
                                   default=["temp", "rhum", "pres"])

    inv = pd.DataFrame()
    if "rule_based" in det_filter:
        inv = pd.concat([inv, build_rule_investigation(
            filter_rule_flags(rule_flags, sensors=sensor_filter), data)],
                        ignore_index=True)
    if "isolation_forest" in det_filter:
        inv = pd.concat([inv, build_if_investigation(if_preds)],
                        ignore_index=True)

    if inv.empty:
        st.info("No detections match the current filters.")
    else:
        st.dataframe(inv[["time", "detector", "variable", "rule",
                          "anomaly_score", "reason", "review_status"]],
                     use_container_width=True, hide_index=True)

        st.subheader("Inspect one detection")
        labels = inv["time"].dt.strftime("%Y-%m-%d %H:%M:%S").tolist()
        sel = st.selectbox("Detection", labels)
        row = inv[inv["time"].dt.strftime("%Y-%m-%d %H:%M:%S") == sel].iloc[0]
        ts = row["time"]

        st.write(f"**Timestamp:** {ts}  |  **Detector:** {row['detector']}  "
                 f"|  **Sensor:** {row.get('variable')}  "
                 f"|  **Reason:** {row.get('reason')}")
        if pd.notna(row.get("anomaly_score")):
            thr = if_threshold()
            st.write(f"**Anomaly score:** {row['anomaly_score']:.4f}  "
                     f"(threshold {thr:.4f}; higher = more anomalous)")

        st.markdown("**Neighbouring readings (context)**")
        nb = neighborhood(data, ts, n=5)
        if not nb.empty:
            st.dataframe(nb, use_container_width=True, hide_index=True)

        st.markdown("### Review status (local, separate from the dataset)")
        cur = review_status_for(ts, row["detector"], str(row.get("variable")))
        opts = ["pending", "reviewed", "likely_data_quality_issue", "unresolved"]
        new_status = st.selectbox("Status", opts, index=opts.index(cur))
        note = st.text_input("Note (optional)")
        if st.button("Save review status"):
            rs = load_review_status()
            new_row = pd.DataFrame([{
                "time": ts, "detector": row["detector"],
                "sensor": row.get("variable"), "status": new_status,
                "note": note, "updated_at": pd.Timestamp.now(),
            }])
            rs = pd.concat([rs, new_row], ignore_index=True)
            save_review_status(rs)
            st.success("Saved to outputs/review_status.csv (separate file).")

        st.markdown("### Recommended investigation steps")
        st.markdown(
            "1. Check calibration history and recent maintenance.\n"
            "2. Check power supply and sensor connections.\n"
            "3. Check communication logs for gaps or retries.\n"
            "4. Compare with neighbouring stations or reanalysis.\n"
            "5. Check environmental conditions (icing, heat, storms).\n\n"
            "These are possible checks, not proven causes. A technician or "
            "domain expert must verify before any corrective action."
        )

        st.download_button("Download investigation CSV",
                           data=download_df(inv, "investigation.csv"),
                           file_name="skyguard_investigation.csv",
                           mime="text/csv")


# ================================================= 4. Understand methods ===
elif page.startswith("4."):
    st.header("How does the AI decide?")
    st.markdown(score_convention_text())

    st.subheader("Rule-based detection")
    st.markdown(
        "- **Plausibility limits** (temp -40..55, rhum 0..100, pres 870..1085): "
        "catches physically impossible values.\n"
        "- **Sudden change** (jump): temp > 5 degC/h, rhum > 20 %/h, pres > 5 "
        "hPa/h. Catches spikes and abrupt steps.\n"
        "- **Flatline**: same value for >= 12 h. Catches stuck sensors.\n"
        "- **Missing measurement**: NaN cell. Catches missing blocks.\n"
        "- **Invalid timestamp**: unparseable time.\n\n"
        "Limits: thresholds are engineering screening choices, not WMO standards; "
        "real weather fronts can produce genuine large jumps (false positives)."
    )

    st.subheader("Isolation Forest")
    st.markdown(
        "- Features used: temp, rhum, pres only (no timestamps, no labels).\n"
        "- Training: pristine Jan-Jun 2024 (4,368 rows); test: Jul-Dec 2024 "
        "(4,416 rows), chronological split, no leakage of labels.\n"
        "- Preprocessing: median imputation + standardisation, **fit on "
        "training data only**, then applied to test data.\n"
        "- Score: average path length across 200 random trees; observations "
        "that are easy to isolate get short paths -> lower raw score -> more "
        "anomalous. anomaly_score = -raw_score.\n"
        "- Threshold: training-period quantile set by contamination=0.01 "
        "(offset_). A row is flagged iff anomaly_score > threshold.\n"
        "- Why a plausible row can be flagged: Isolation Forest uses the "
        "joint pattern across all three sensors, not individual limits.\n"
        "- Why a suspicious row may not be flagged: if its joint pattern is "
        "common in training, or its score stays below the threshold."
    )

    st.subheader("Method comparison")
    ov = method_overlap(load_rule_flags(), load_if_predictions())
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Rule flags", ov["rule_total"])
    c2.metric("IF flags", ov["if_total"])
    c3.metric("Both", ov["both"])
    c4.metric("Rule only", ov["rule_only"])
    c5.metric("IF only", ov["if_only"])
    st.caption("Agreement does not prove correctness. The two methods flag "
               "different things: rules catch known patterns, IF catches "
               "unusual joint patterns.")

    st.subheader("Synthetic evaluation metrics (where ground truth exists)")
    m = load_overall_metrics()
    if m is not None:
        st.dataframe(m[["detector", "level", "precision", "recall", "f1",
                        "specificity", "fpr"]],
                     use_container_width=True, hide_index=True)
    else:
        _missing("overall_metrics.csv")


# ============================================================ 5. Evaluation ===
elif page.startswith("5."):
    st.header("How well did it work?")
    st.warning("Metrics below are on **synthetic injected faults** (known "
               "ground truth by construction). They are **not** real-world AWS "
               "accuracy.")
    m = load_overall_metrics()
    if m is not None:
        show = m.copy()
        for c in ("precision", "recall", "f1", "specificity", "fpr"):
            show[c] = show[c].map(fmt_metric)
        st.dataframe(show, use_container_width=True, hide_index=True)
        st.caption("FPR denominator = all truly clean rows/cells (TN+FP). "
                   "'n/a' = empty denominator.")
    else:
        _missing("overall_metrics.csv")
    cm = load_confusion_matrices()
    if cm is not None:
        st.subheader("Confusion matrices")
        for det, by_level in cm.items():
            st.markdown(f"**{det}**")
            st.dataframe(pd.DataFrame(by_level), use_container_width=True)
    pt = load_per_fault_type_metrics()
    if pt is not None and len(pt):
        st.subheader("Per-fault-type detection")
        lvl = st.selectbox("Level", sorted(pt["level"].unique()))
        v = pt[pt["level"] == lvl].copy()
        for c in ("precision", "recall", "f1", "specificity", "fpr"):
            v[c] = v[c].map(fmt_metric)
        st.dataframe(v, use_container_width=True, hide_index=True)
        st.caption("One-vs-rest per type; small samples (spike_up n=1) are not "
                   "conclusive.")


# ============================================ 6. Data quality & methodology ===
elif page.startswith("6."):
    st.header("Data quality and methodology")
    report = load_validation_report()
    if report is not None:
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Rows", f"{report.get('n_rows', 0):,}")
        c2.metric("Missing values (total)",
                  sum((report.get("missing_values") or {}).values()))
        c3.metric("Duplicate timestamps",
                  len(report.get("duplicate_timestamps") or []))
        c4.metric("Missing hourly slots",
                  len(report.get("missing_hourly_timestamps") or []))
        st.write("Missing values per column:", report.get("missing_values"))
        gaps = report.get("missing_hourly_timestamps") or []
        if gaps:
            st.warning(f"{len(gaps)} missing hourly timestamp(s): {gaps[:5]}")
        else:
            st.success("No missing hourly timestamps in the year.")
        st.json({"plausibility_violations": report.get("plausibility_violations"),
                 "field_metadata": report.get("field_metadata")})
    else:
        _missing("validation_report.json")

    rule = load_rule_summary()
    if rule is not None:
        st.write("Rule-based flagged rows:", rule.get("n_rows_flagged"),
                 "| records:", rule.get("n_records"))
        st.write("By rule:", rule.get("by_rule"))
        st.write("By severity:", rule.get("by_severity"))
        st.caption("Severity = impact on data usability, not fault probability.")
    else:
        _missing("rule_based_summary.json")

    st.markdown("### Historical analysis vs operational monitoring")
    st.markdown(
        "Everything here is **historical analysis** of a saved 2024 dataset. "
        "There is no live AWS connection, no real-time ingestion, and no "
        "automatic maintenance action. Operational use would require live data "
        "feeds, verified labels, and human review of every flag."
    )
    st.markdown("### Limitations")
    st.markdown(
        "- `pres` units/provenance UNCONFIRMED.\n"
        "- Rule thresholds are engineering screening choices.\n"
        "- Synthetic magnitudes may be easier than real faults.\n"
        "- Contamination=0.01 is an assumption, not a measured fault rate.\n"
        "- No browser-based visual testing beyond HTTP 200 smoke test."
    )