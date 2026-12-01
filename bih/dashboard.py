"""Local historical dashboard; capture-scoped totals only."""
import os
from datetime import datetime
import psycopg
import streamlit as st
from bih.reporting import historical_report, historical_hours
from bih.revenue import activity_estimate
from bih.pricing import guard

def main():
    st.set_page_config(page_title="Bowling Intelligence Hub", layout="wide")
    st.title("Bowling Intelligence Hub")
    st.caption("Center intelligence | Historical observations and revenue scenarios")
    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        guard(conn)
        centers = dict(conn.execute("SELECT id,name FROM centers ORDER BY name,id").fetchall())
        if not centers:
            st.info("Import historical captures first.")
            return
        st.sidebar.header("Report settings")
        center = st.sidebar.selectbox("Center",list(centers),format_func=centers.get)
        period = st.sidebar.selectbox("Reporting period",["day","week","month","quarter"])
        rows = historical_report(conn,center,period)
        hours = historical_hours(conn,center)
    if not rows:
        st.info("No historical observations for this center.")
        return
    labels = {}
    for cid in sorted({r["capture_id"] for r in rows}):
        dates = sorted({h["block_hour_local"][:10] for h in hours if h["capture_id"] == cid})
        labels[cid] = f"{dates[0]} to {dates[-1]} (#{cid})" if dates else f"Capture #{cid}"
    capture = st.sidebar.selectbox("Observed date range",list(labels),format_func=labels.get)
    selected = [r for r in rows if r["capture_id"] == capture]
    hourly = [r for r in hours if r["capture_id"] == capture]
    total = sum(r["candidate_lines"] for r in selected)
    st.sidebar.header("Revenue assumptions")
    share = st.sidebar.slider("League share of non-complimentary games (%)",0,100,75)
    free = st.sidebar.slider("Complimentary share of observed games (%)",0,100,0)
    fee = st.sidebar.number_input("League session fee ($)",min_value=0.0,value=0.0,step=0.25)
    games = st.sidebar.number_input("Games per league session",min_value=1,value=3)
    rec = st.sidebar.number_input("Recreational effective fee per game ($)",min_value=0.0,value=0.0,step=0.25)
    paid = total - round(total*free/100)
    estimate = activity_estimate(paid,str(share/100),str(fee),games,str(rec))
    st.subheader(centers[center])
    st.caption(labels[capture])
    st.warning("Coverage unknown; game identity unverified. Missing observations are not zero activity.")
    overview, explorer = st.tabs(["Center Overview","Data Explorer"])
    with overview:
        a,b,c,d = st.columns(4)
        a.metric("Candidate games",f"{total:,}")
        b.metric("Estimated revenue",f"${estimate['total_revenue']:,.2f}" if fee and rec else "Set prices")
        peak = max(hourly,key=lambda h:h["candidate_lines"]) if hourly else None
        c.metric("Peak observed block hour",datetime.fromisoformat(peak["block_hour_local"]).strftime("%b %d, %I %p") if peak else "—")
        d.metric("Games attributed to peak",peak["candidate_lines"] if peak else "—")
        st.caption("Single capture only; not a complete period total. Revenue is modeled, not actual sales.")
        left,right = st.columns(2)
        with left:
            st.subheader("Activity by period")
            st.bar_chart([{"Period":r["period_start"],"Games":r["candidate_lines"]} for r in selected],x="Period",y="Games")
        with right:
            st.subheader("Activity by block-ending hour")
            st.bar_chart([{"Hour":datetime.fromisoformat(h["block_hour_local"]).strftime("%m/%d %H:00"),"Games":h["candidate_lines"]} for h in hourly],x="Hour",y="Games")
        st.subheader("Revenue scenario breakdown")
        if fee and rec:
            a,b,c = st.columns(3)
            a.metric("League estimate",f"${estimate['league_revenue']:,.2f}")
            b.metric("Recreational estimate",f"${estimate['recreational_revenue']:,.2f}")
            c.metric("Assumed complimentary games",total-paid)
        else:
            st.info("Enter positive league and recreational rates in the sidebar to display a revenue scenario.")
    with explorer:
        st.subheader("Capture-level evidence")
        st.dataframe(selected,hide_index=True)
        st.dataframe(hourly,hide_index=True)
        st.caption("Technical fields retained for validation. No cross-capture aggregation.")
    st.divider()
    st.caption("A DigitalEdge Solutions product | © 2026 DigitalEdge Solutions, LLC")

if __name__ == "__main__":
    main()
