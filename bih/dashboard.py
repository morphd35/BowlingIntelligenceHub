"""Local historical dashboard; capture-scoped totals only."""
import os
from datetime import datetime
import psycopg
import streamlit as st
from bih.reporting import historical_report, historical_hours, reporting_date, report_from_hours
from bih.revenue import period_estimates
from bih.pricing import guard
from bih.reporting_settings import load_cutoff, save_cutoff
from bih.operating_profiles import resolve_profile, save_profile_day
from bih.league_schedules import list_schedules, list_exceptions, add_schedule, save_exception, resolve_sessions, remove_exception
from bih.scenario_settings import load_settings, save_settings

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
        saved_cutoff = load_cutoff(conn,center)
        cutoff = st.sidebar.selectbox("Reporting day starts",list(range(24)),index=saved_cutoff,key=f"cutoff_{center}",format_func=lambda h: f"{h:02d}:00 local" + (" (calendar day)" if h == 0 else ""))
        if cutoff != saved_cutoff:
            save_cutoff(conn,center,cutoff)
        st.sidebar.caption("Reporting cutoff is automatically saved for this center.")
        rows = historical_report(conn,center,period)
        hours = historical_hours(conn,center)
        defaults = load_settings(conn,center)
        inventory = conn.execute("""SELECT c.id,c.imported_at,c.accepted_records,c.rejected_records,s.name,min(h.block_hour_local),max(h.block_hour_local),coalesce(sum(h.candidate_lines),0) FROM historical_captures c JOIN data_sources s ON s.id=c.source_id LEFT JOIN historical_hourly_counts h ON h.capture_id=c.id WHERE c.center_id=%s GROUP BY c.id,s.name ORDER BY c.imported_at DESC,c.id DESC""",(center,)).fetchall()
    if not rows:
        st.info("No historical observations for this center.")
        return
    labels = {}
    for cid in sorted({r["capture_id"] for r in rows}):
        dates = sorted({h["block_hour_local"][:10] for h in hours if h["capture_id"] == cid})
        labels[cid] = f"{dates[0]} to {dates[-1]} (#{cid})" if dates else f"Capture #{cid}"
    capture = st.sidebar.selectbox("Overview capture",list(labels),format_func=labels.get)
    rows = report_from_hours(hours,period,cutoff,{r["capture_id"]:r["source_id"] for r in rows})
    selected = [r for r in rows if r["capture_id"] == capture]
    hourly = [r for r in hours if r["capture_id"] == capture]
    total = sum(r["candidate_lines"] for r in selected)
    st.sidebar.header("Revenue assumptions")
    share = st.sidebar.slider("League share of non-complimentary games (%)",0,100,defaults[3],key=f"share_{center}")
    free = st.sidebar.slider("Complimentary share of observed games (%)",0,100,defaults[4],key=f"free_{center}")
    fee = st.sidebar.number_input("League session fee ($)",min_value=0.0,value=defaults[0],step=0.25,key=f"fee_{center}")
    games = st.sidebar.number_input("Games per league session",min_value=1,value=defaults[2],key=f"games_{center}")
    rec = st.sidebar.number_input("Recreational effective fee per game ($)",min_value=0.0,value=defaults[1],step=0.25,key=f"rec_{center}")
    if st.sidebar.button("Save revenue assumptions"):
        with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
            save_settings(conn,center,fee,rec,games,share,free)
        st.sidebar.success("Saved for this center.")
    def scenarios(report_rows):
        return period_estimates(report_rows,str(share/100),str(free/100),str(fee),games,str(rec))
    estimate = scenarios([{"candidate_lines":total}])[0]
    st.subheader(centers[center])
    st.caption("Overview capture (original calendar dates): " + labels[capture])
    st.caption(f"Reporting day starts at {cutoff:02d}:00 local. Hourly observations retain their original clock hour.")
    st.warning("Coverage unknown; game identity unverified. Missing observations are not zero activity.")
    overview, trends, revenue, explorer, management = st.tabs(["Center Overview","Historical Trends","Revenue Intelligence","Data Explorer","Data Management"])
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
            c.metric("Assumed complimentary games",f"{estimate['expected_complimentary_games']:,.1f}")
        else:
            st.info("Enter positive league and recreational rates in the sidebar to display a revenue scenario.")
    with trends:
        import altair as alt
        import pandas as pd
        st.subheader("Compare observed activity")
        chosen = st.multiselect("Captures to compare",list(labels),default=list(labels),format_func=labels.get)
        comparison = [dict(Date=reporting_date(h["block_hour_local"],cutoff).isoformat(),
                           Hour=int(h["block_hour_local"][11:13]),
                           Games=h["candidate_lines"],
                           Capture=str(h["capture_id"])) for h in hours if h["capture_id"] in chosen]
        weekday = st.selectbox("Day of week",["All days","Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"])
        if weekday != "All days":
            comparison = [r for r in comparison if datetime.fromisoformat(r["Date"]).strftime("%A") == weekday]
        if comparison:
            frame = pd.DataFrame(comparison)
            daily = frame.groupby(["Date","Capture"],as_index=False)["Games"].sum()
            a,b,c = st.columns(3)
            a.metric("Date/capture observations",len(daily))
            b.metric("Average games per observation",f"{daily['Games'].mean():,.1f}")
            c.metric("Highest observed count",f"{daily['Games'].max():,}")
            st.caption("Each date/capture pair is independent; averages are not full-day estimates.")
            st.altair_chart(alt.Chart(daily).mark_bar().encode(
                x=alt.X("Date:O",title="Reporting date"),
                y=alt.Y("Games:Q",title="Candidate games",stack=None),
                xOffset="Capture:N",color=alt.Color("Capture:N",legend=None),
                tooltip=["Date","Capture","Games"]),use_container_width=True)
            st.subheader("Hourly activity heat map")
            frame["Date / capture"] = frame["Date"] + " (#" + frame["Capture"] + ")"
            heat = alt.Chart(frame).mark_rect().encode(
                x=alt.X("Hour:O",title="Local block-ending hour",scale=alt.Scale(domain=list(range(cutoff,24))+list(range(cutoff))),axis=alt.Axis(labelAngle=0,labelOverlap=False)),
                y=alt.Y("Date / capture:N",title=None,axis=alt.Axis(labelOverlap=False)),
                color=alt.Color("Games:Q",scale=alt.Scale(scheme="blues")),
                tooltip=["Date","Capture","Hour","Games"])
            st.altair_chart(heat.properties(height=max(150,28*frame["Date / capture"].nunique())),use_container_width=True)
            st.caption("Blank cells mean no observations. Captures remain separate, including overlapping dates. No combined totals or complete-day claims.")
            st.dataframe(daily,hide_index=True)
            st.subheader("Recurring weekly activity profile")
            profile_source = frame.copy()
            profile_source["Weekday"] = pd.to_datetime(profile_source["Date"]).dt.day_name()
            profile = profile_source.groupby(["Weekday","Hour"],as_index=False).agg(
                Average=("Games","mean"), Samples=("Games","size"))
            weekdays = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
            weekly_heat = alt.Chart(profile).mark_rect().encode(
                x=alt.X("Hour:O",title="Local block-ending hour",scale=alt.Scale(domain=list(range(cutoff,24))+list(range(cutoff))),axis=alt.Axis(labelAngle=0,labelOverlap=False)),
                y=alt.Y("Weekday:N",title=None,scale=alt.Scale(domain=weekdays)),
                color=alt.Color("Average:Q",title="Mean observed games",scale=alt.Scale(scheme="blues")),
                tooltip=["Weekday","Hour",alt.Tooltip("Average:Q",format=".1f"),"Samples:Q"])
            st.altair_chart(weekly_heat.properties(height=245),use_container_width=True)
            st.caption("Mean of observed date/capture/hour buckets only, subject to current filters. Missing buckets are excluded; overlapping captures may influence averages. Sample counts are available on hover. Not a complete-week utilization estimate.")
        else:
            st.info("No observations match the selected captures and day of week.")
    with revenue:
        import altair as alt
        import pandas as pd
        st.subheader("Estimated revenue by reporting period")
        revenue_captures = st.multiselect("Revenue captures",list(labels),default=list(labels),format_func=labels.get)
        modeled = scenarios([r for r in rows if r["capture_id"] in revenue_captures])
        st.caption(f"Reporting period: {period}; day starts {cutoff:02d}:00 local. Current assumptions apply uniformly to all selected observations, not historical price evidence.")
        st.warning("Modeled revenue only. Coverage unknown; captures are independent. No combined center totals, actual sales, or guaranteed league payments inferred.")
        if modeled:
            frame = pd.DataFrame([{"Period":r["period_start"],"Capture":str(r["capture_id"]),
                "Candidate games":r["candidate_lines"],"League estimate":float(r["league_revenue"]),
                "Recreational estimate":float(r["recreational_revenue"]),
                "Total estimate":float(r["total_revenue"]),
                "Revenue per game":float(r["revenue_per_game"]) if r["revenue_per_game"] is not None else None}
                for r in modeled])
            chart = alt.Chart(frame).mark_bar().encode(
                x=alt.X("Period:O",title="Reporting period"),
                xOffset="Capture:N",color=alt.Color("Capture:N"),
                y=alt.Y("Total estimate:Q",stack=None,axis=alt.Axis(format="$,.0f")),
                tooltip=["Period","Capture","Candidate games",alt.Tooltip("Total estimate:Q",format="$,.2f")])
            st.altair_chart(chart,use_container_width=True)
            st.dataframe(frame,hide_index=True,column_config={k:st.column_config.NumberColumn(format="$%.2f") for k in ["League estimate","Recreational estimate","Total estimate","Revenue per game"]})
            st.caption("Revenue per game includes complimentary observations. Fractional activity allocations are expected values; independently rounded currency amounts may differ by cents.")
        else:
            st.info("Select captures to compare revenue scenarios.")
    with explorer:
        st.subheader("Capture-level evidence")
        st.dataframe(selected,hide_index=True)
        st.dataframe([dict(h,reporting_date=reporting_date(h["block_hour_local"],cutoff).isoformat()) for h in hourly],hide_index=True)
        st.caption("Technical fields retained for validation. No cross-capture aggregation.")
    with management:
        st.subheader("Historical capture inventory")
        st.metric("Imported captures",len(inventory))
        entries = []
        for cid, imported, accepted, rejected, source, start, end, count in inventory:
            overlaps = [o[0] for o in inventory if o[0] != cid and start is not None and end is not None and o[5] is not None and o[6] is not None and start.date() <= o[6].date() and o[5].date() <= end.date()]
            entries.append({"Capture":cid,"Imported":imported,"Source":source,
                            "First observed hour":start,"Last observed hour":end,
                            "Accepted records":accepted,"Rejected records":rejected,
                            "Candidate games":int(count),"Coverage":"Unknown","Identity":"Unverified",
                            "Potential overlap":", ".join(map(str,overlaps)) or "None detected"})
        st.dataframe(entries,hide_index=True)
        st.caption("Overlap flags compare observed calendar-date ranges, not individual game identities. No combined totals or complete coverage inferred.")
        st.info("Read-only inventory. Imports and backups remain command-line operations.")
        st.subheader("Center operating profile")
        st.caption("Operator-entered context, not verified game classification. Choose the date from which these weekly conditions apply.")
        effective = st.date_input("Profile effective from",key=f"profile_date_{center}")
        weekdays = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
        with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
            profile = resolve_profile(conn,center,effective)
        statuses = ["unknown","possible","scheduled","none"]
        with st.form(f"operating_profile_{center}_{effective}"):
            edits = []
            for day,name in enumerate(weekdays):
                existing = profile.get(day,{})
                left,right = st.columns(2)
                options = [None]+list(range(24))
                opening = left.selectbox(f"{name} opening",options,index=options.index(existing.get("opening_hour")),format_func=lambda h:"Unknown" if h is None else f"{h:02d}:00")
                status = right.selectbox(f"{name} league activity",statuses,index=statuses.index(existing.get("league_status","unknown")))
                edits.append((day,opening,status))
            if st.form_submit_button("Save weekly operating profile"):
                with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
                    for day,opening,status in edits:
                        save_profile_day(conn,center,effective,day,opening,status)
                st.success("Operating profile saved.")
        st.caption("Opening hours are whole-hour local times. Closing times and specific league windows are not yet configured. Revenue estimates are unchanged.")
        st.subheader("League schedules")
        from datetime import time
        with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
            schedules = list_schedules(conn,center)
            exceptions = list_exceptions(conn,center)
        st.dataframe(schedules,hide_index=True)
        with st.form(f"add_league_{center}"):
            name = st.text_input("League name (required)")
            day = st.selectbox("League weekday",list(range(7)),format_func=weekdays.__getitem__)
            start = st.time_input("Scheduled start",value=time(18,30))
            known_end = st.checkbox("Expected finish known")
            end = st.time_input("Expected finish",value=time(22))
            first = st.date_input("Season effective from")
            last = st.date_input("Season effective until (optional)",value=None)
            recurrence = st.number_input("Repeat every N weeks",min_value=1,value=1)
            teams = st.number_input("Teams (0 = unknown)",min_value=0,value=0)
            bowlers = st.number_input("Bowlers per team (0 = unknown)",min_value=0,value=0)
            games = st.number_input("Games per session (0 = unknown)",min_value=0,value=0)
            source = st.text_input("Schedule information source (required)",help="For example: league rules, center website, or firsthand knowledge.")
            verified = st.date_input("Last verified (optional)",value=None)
            if st.form_submit_button("Add league schedule"):
                try:
                    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
                        add_schedule(conn,center,name,day,start,end if known_end else None,first,last,recurrence,teams or None,bowlers or None,games or None,source,verified)
                    st.rerun()
                except ValueError as exc:
                    st.error(f"Schedule not saved: {exc}")
                except psycopg.Error as exc:
                    st.error(f"Schedule not saved. PostgreSQL error {exc.sqlstate or 'unknown'}: {exc.diag.message_primary or type(exc).__name__}")
                    if exc.diag.constraint_name:
                        st.caption(f"Constraint: {exc.diag.constraint_name}")
        if schedules:
            names = {s["id"]:s["league_name"]+" (#"+str(s["id"])+")" for s in schedules}
            with st.form(f"league_exception_{center}"):
                sid = st.selectbox("League",list(names),format_func=names.get)
                exception_day = st.date_input("Session date")
                action = st.selectbox("Exception",["cancelled","rescheduled","extra"])
                replacement = st.date_input("Replacement date (reschedule only)",value=None)
                reason = st.text_input("Reason")
                if st.form_submit_button("Save session exception"):
                    try:
                        with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
                            save_exception(conn,center,sid,exception_day,action,replacement,reason)
                        st.rerun()
                    except ValueError as exc:
                        st.error(str(exc))
                    except psycopg.Error:
                        st.error("Exception not saved. Check required fields.")
            st.dataframe(exceptions,hide_index=True)
            if exceptions:
                choices = {(e["schedule_id"],e["session_date"]):f"{names[e['schedule_id']]} — {e['session_date']} ({e['action']})" for e in exceptions}
                with st.form(f"remove_exception_{center}"):
                    target = st.selectbox("Exception to remove",list(choices),format_func=choices.get)
                    confirmed = st.checkbox("Confirm removal and restore normal schedule behavior")
                    if st.form_submit_button("Remove selected exception"):
                        if not confirmed:
                            st.warning("Confirm removal first.")
                        else:
                            with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
                                remove_exception(conn,center,*target)
                            st.rerun()
            preview = st.date_input("Preview scheduled sessions on")
            sessions = resolve_sessions(schedules,exceptions,preview)
            if sessions:
                st.dataframe([{"League":s["league_name"],"Start":s["start_local"],"Finish":s["end_local"],"Kind":s["session_kind"],"Scheduled games":s["expected_games"]} for s in sessions],hide_index=True)
            else:
                st.info("No configured sessions on this date; schedule completeness is unknown.")
        st.caption("Schedules are operator-entered context. Rescheduled sessions retain original times. Scheduled games are not actual participation or sales. Revenue calculations remain unchanged.")
    st.divider()
    st.caption("A DigitalEdge Solutions product | © 2026 DigitalEdge Solutions, LLC")

if __name__ == "__main__":
    main()
