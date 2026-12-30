"""
Dashboard Module
Renders KPI cards and visual charts with a premium light/clean theme.
"""

import streamlit as st
import pandas as pd
import plotly.express as px

KPI_CSS = """
<style>
/* Dashboard Container & Elements Styling */
.kpi-box {
    background: #FFFFFF !important;
    border: 1px solid #E2E8F0 !important;
    border-radius: 16px !important;
    padding: 22px !important;
    text-align: center !important;
    transition: all 0.3s ease !important;
    border-top: 3px solid #6C63FF !important;
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -1px rgba(0, 0, 0, 0.03) !important;
}
.kpi-box:hover {
    border-color: rgba(108, 99, 255, 0.6) !important;
    transform: translateY(-2px) !important;
    box-shadow: 0 10px 15px -3px rgba(108, 99, 255, 0.1), 0 4px 6px -2px rgba(108, 99, 255, 0.05) !important;
}
.kpi-icon { 
    font-size: 26px !important; 
    margin-bottom: 4px !important;
}
.kpi-val { 
    font-size: 28px !important; 
    font-weight: 800 !important; 
    color: #0F172A !important; 
    margin: 4px 0 !important; 
}
.kpi-lbl { 
    font-size: 11px !important; 
    color: #64748B !important; 
    text-transform: uppercase !important; 
    letter-spacing: 1px !important; 
    font-weight: 700 !important; 
}
.kpi-sub { 
    font-size: 11px !important; 
    color: #6C63FF !important; 
    margin-top: 4px !important; 
    font-weight: 600 !important;
}
.sec-hdr { 
    font-size: 22px !important; 
    font-weight: 800 !important; 
    color: #0F172A !important; 
    margin: 32px 0 16px !important; 
    padding-bottom: 8px !important; 
    border-bottom: 2px solid rgba(108, 99, 255, 0.25) !important; 
}

/* Light background wrapper for dashboard widgets */
.dashboard-wrapper {
    background-color: #F8FAFC !important;
    padding: 24px !important;
    border-radius: 20px !important;
    border: 1px solid #E2E8F0 !important;
    margin-bottom: 30px !important;
}

/* Fix dataframe background in light mode if needed */
.stDataFrame {
    background-color: #FFFFFF !important;
    border: 1px solid #E2E8F0 !important;
    border-radius: 12px !important;
    padding: 8px !important;
}
</style>
"""

def _card(icon, value, label, sub=""):
    s = f'<div class="kpi-sub">{sub}</div>' if sub else ""
    return f'<div class="kpi-box"><div class="kpi-icon">{icon}</div><div class="kpi-lbl">{label}</div><div class="kpi-val">{value}</div>{s}</div>'

def _plotly_layout(title, h=350):
    return dict(
        title=dict(text=title, font=dict(size=16, color="#0F172A", weight="bold")),
        paper_bgcolor="#FFFFFF", 
        plot_bgcolor="#FFFFFF",
        font=dict(color="#334155"), 
        margin=dict(t=60, b=20, l=20, r=20), 
        height=h,
    )

def render_dashboard(data: dict):
    fleet = data["fleet"]
    bookings = data["bookings"]
    
    # Inject Light Theme Dashboard CSS
    st.markdown(KPI_CSS, unsafe_allow_html=True)

    # ── Fleet Section
    st.markdown('<div class="sec-hdr">🚗 Fleet Overview</div>', unsafe_allow_html=True)
    if not fleet.empty:
        total = len(fleet)
        avail = len(fleet[fleet["Status"].str.lower() == "available"]) if "Status" in fleet.columns else 0
        rented = len(fleet[fleet["Status"].str.lower() == "rented"]) if "Status" in fleet.columns else 0
        maint = len(fleet[fleet["Status"].str.lower().isin(["maintenance", "in service", "service"])]) if "Status" in fleet.columns else 0
        avg_rate = fleet["Rate_Per_Day"].mean() if "Rate_Per_Day" in fleet.columns else 0
        util = (rented / total * 100) if total else 0

        cols = st.columns(5)
        cards = [
            _card("🚘", str(total), "Total Fleet", "All vehicles"),
            _card("✅", str(avail), "Available", "Ready to rent"),
            _card("📋", str(rented), "Rented Out", f"{util:.0f}% utilization"),
            _card("🔧", str(maint), "In Service", "Maintenance"),
            _card("💰", f"${avg_rate:,.0f}", "Avg Daily Rate", "Per vehicle"),
        ]
        for i, c in enumerate(cols):
            c.markdown(cards[i], unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        with c1:
            if "Status" in fleet.columns:
                sdf = fleet["Status"].value_counts().reset_index()
                sdf.columns = ["Status", "Count"]
                fig = px.pie(sdf, values="Count", names="Status", hole=0.55,
                             color_discrete_sequence=["#6C63FF","#4CAF50","#FF6B6B","#FFA726","#29B6F6"])
                fig.update_layout(**_plotly_layout("Fleet Status Distribution"))
                fig.update_traces(textinfo="label+percent", textfont_size=12,
                                  marker=dict(line=dict(color="#FFFFFF", width=2)))
                st.plotly_chart(fig, use_container_width=True)
        with c2:
            if "Type" in fleet.columns:
                tdf = fleet["Type"].value_counts().reset_index()
                tdf.columns = ["Type", "Count"]
                fig = px.bar(tdf, x="Type", y="Count", color="Count",
                             color_continuous_scale=["#6C63FF","#8B5CF6","#D946EF"])
                lay = _plotly_layout("Vehicles by Type")
                lay["xaxis"] = dict(showgrid=False, color="#475569")
                lay["yaxis"] = dict(showgrid=True, gridcolor="#F1F5F9", color="#475569")
                lay["coloraxis_showscale"] = False
                fig.update_layout(**lay)
                st.plotly_chart(fig, use_container_width=True)

        if "Next_Service" in fleet.columns:
            upcoming = fleet.dropna(subset=["Next_Service"])
            upcoming = upcoming[upcoming["Next_Service"] >= pd.Timestamp.now()].sort_values("Next_Service").head(10)
            if not upcoming.empty:
                st.markdown('<div class="sec-hdr">📅 Upcoming Services</div>', unsafe_allow_html=True)
                disp = upcoming[[c for c in ["ID","Name","Type","Next_Service"] if c in upcoming.columns]].copy()
                disp["Next_Service"] = disp["Next_Service"].dt.strftime("%d %b %Y")
                st.dataframe(disp, use_container_width=True, hide_index=True)
    else:
        st.warning("No fleet data available.")

    # ── Bookings Section
    st.markdown('<div class="sec-hdr">📊 Bookings & Billings</div>', unsafe_allow_html=True)
    if not bookings.empty:
        tot = len(bookings)
        due = bookings["Balance_Due"].sum() if "Balance_Due" in bookings.columns else 0
        paid = len(bookings[bookings["Payment_Status"].str.lower() == "paid"]) if "Payment_Status" in bookings.columns else 0
        pend = len(bookings[bookings["Payment_Status"].str.lower().isin(["pending","unpaid","overdue","partial"])]) if "Payment_Status" in bookings.columns else 0
        custs = bookings["Name"].nunique() if "Name" in bookings.columns else 0

        cols = st.columns(5)
        cards = [
            _card("📑", str(tot), "Total Bookings", "Active records"),
            _card("👥", str(custs), "Customers", "Unique clients"),
            _card("✅", str(paid), "Paid", "Cleared"),
            _card("⏳", str(pend), "Pending", "Awaiting payment"),
            _card("💵", f"${due:,.0f}", "Balance Due", "Outstanding"),
        ]
        for i, c in enumerate(cols):
            c.markdown(cards[i], unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        with c1:
            if "Payment_Status" in bookings.columns:
                pdf = bookings["Payment_Status"].value_counts().reset_index()
                pdf.columns = ["Status", "Count"]
                fig = px.pie(pdf, values="Count", names="Status", hole=0.55,
                             color_discrete_sequence=["#4CAF50","#FFA726","#FF6B6B","#29B6F6"])
                fig.update_layout(**_plotly_layout("Payment Status Breakdown"))
                fig.update_traces(textinfo="label+percent", textfont_size=12,
                                  marker=dict(line=dict(color="#FFFFFF", width=2)))
                st.plotly_chart(fig, use_container_width=True)
        with c2:
            if "Balance_Due" in bookings.columns and "Name" in bookings.columns:
                top = bookings[bookings["Balance_Due"] > 0].sort_values("Balance_Due", ascending=True).tail(10)
                if not top.empty:
                    fig = px.bar(top, x="Balance_Due", y="Name", orientation="h", color="Balance_Due",
                                 color_continuous_scale=["#6C63FF","#EC4899","#EF4444"])
                    lay = _plotly_layout("Top Outstanding Balances")
                    lay["xaxis"] = dict(showgrid=True, gridcolor="#F1F5F9", color="#475569", title="Balance Due ($)")
                    lay["yaxis"] = dict(showgrid=False, color="#475569", title="")
                    lay["coloraxis_showscale"] = False
                    fig.update_layout(**lay)
                    st.plotly_chart(fig, use_container_width=True)

        st.markdown('<div class="sec-hdr">📋 All Booking Records</div>', unsafe_allow_html=True)
        st.dataframe(bookings, use_container_width=True, hide_index=True)
    else:
        st.warning("No booking data available.")
