"""Local historical dashboard. Capture selection prevents overlapping totals."""
import os
import psycopg
import streamlit as st
from bih.reporting import historical_report, historical_hours
from bih.revenue import activity_estimate
from bih.pricing import guard

def main():
    st.set_page_config(page_title="BowlingIntelligenceHub", layout="wide")
    st.title("BowlingIntelligenceHub")
    st.caption("Historical activity | Scenario estimates, not actual sales")
    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        guard(conn)
        centers = dict(conn.execute("SELECT id,name FROM centers ORDER BY name,id").fetchall())
        if not centers:
            st.info("Import historical captures first.")
            return
        center = st.selectbox("Center",list(centers),format_func=centers.get)
        period = st.selectbox("Reporting period",["day","week","month","quarter"])
        rows = historical_report(conn,center,period)
        hours = historical_hours(conn,center)
    if not rows:
        st.info("No historical observations for this center.")
        return
    st.warning("Coverage unknown; game identity unverified. Missing observations are not zero activity.")
    capture = st.selectbox("Capture (reports remain separate)",sorted({r["capture_id"] for r in rows}))
    selected = [r for r in rows if r["capture_id"] == capture]
    total = sum(r["candidate_lines"] for r in selected)
    st.metric("Candidate games in selected capture",total)
    st.bar_chart(selected,x="period_start",y="candidate_lines")
    st.dataframe(selected,hide_index=True)
    st.subheader("Block-ending hourly activity")
    hourly = [r for r in hours if r["capture_id"] == capture]
    st.bar_chart(hourly,x="block_hour_local",y="candidate_lines")
    st.subheader("Revenue scenario")
    share = st.slider("League share of non-complimentary games (%)",0,100,75)
    free = st.slider("Complimentary share of observed games (%)",0,100,0)
    fee = st.number_input("League session fee ($)",min_value=0.0,value=0.0,step=0.25)
    games = st.number_input("Games per league session",min_value=1,value=3)
    rec = st.number_input("Recreational effective fee per game ($)",min_value=0.0,value=0.0,step=0.25)
    st.caption("Enter local pricing assumptions. Complimentary games are modeled, not identified.")
    paid = total - round(total*free/100)
    estimate = activity_estimate(paid,str(share/100),str(fee),games,str(rec))
    st.metric("Modeled revenue",f"${estimate['total_revenue']:,.2f}")
    st.caption("Single capture only; not a complete period total. No actual sales or payment status inferred.")

if __name__ == "__main__":
    main()
