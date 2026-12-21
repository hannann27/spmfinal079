"""Campus Complaint & Maintenance Management System - Streamlit UI.  Run: streamlit run app.py"""
import streamlit as st, pandas as pd
import db

st.set_page_config(page_title="CCMS - COMSATS Sahiwal", page_icon="🛠️", layout="wide")
db.init_db()

if "user" not in st.session_state: st.session_state.user = None

def login_screen():
    st.title("🛠️ Campus Complaint & Maintenance System")
    st.caption("COMSATS University Islamabad, Sahiwal Campus")
    t1, t2 = st.tabs(["Login", "Student Sign-up"])
    with t1:
        reg = st.text_input("Registration No / Username", key="l_reg")
        pw = st.text_input("Password", type="password", key="l_pw")
        if st.button("Login", type="primary"):
            u = db.login(reg, pw)
            if u: st.session_state.user = u; st.rerun()
            else: st.error("Invalid registration number or password")
        st.info("Demo accounts: admin / admin123  |  FA23-BSE-129 / student123")
    with t2:
        r = st.text_input("Registration No", key="s_reg"); n = st.text_input("Full Name", key="s_name")
        p = st.text_input("Password (min 6 chars)", type="password", key="s_pw")
        if st.button("Create account"):
            try: db.register_student(r, n, p); st.success("Account created. Please login.")
            except ValueError as e: st.error(str(e))

def student_view(u):
    page = st.sidebar.radio("Menu", ["Submit Complaint", "My Complaints"])
    if page == "Submit Complaint":
        st.header("Submit a Complaint")
        with st.form("cf", clear_on_submit=True):
            cat = st.selectbox("Category", db.CATEGORIES)
            title = st.text_input("Title"); loc = st.text_input("Location (e.g. Lab 3, Block B)")
            desc = st.text_area("Description"); pr = st.selectbox("Priority", db.PRIORITIES, index=1)
            if st.form_submit_button("Submit", type="primary"):
                try:
                    cid = db.submit_complaint(u["user_id"], cat, title, desc, loc, pr)
                    st.success(f"Complaint submitted. Your complaint ID is #{cid}")
                except ValueError as e: st.error(str(e))
    else:
        st.header("My Complaints")
        rows = db.my_complaints(u["user_id"])
        if rows:
            st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
            cid = st.selectbox("View status history of complaint #", [r["complaint_id"] for r in rows])
            st.table(pd.DataFrame(db.status_history(cid)))
        else: st.info("You have not submitted any complaints yet.")

def admin_view(u):
    page = st.sidebar.radio("Menu", ["All Complaints", "Update Status", "Summary Report"])
    if page == "All Complaints":
        st.header("All Complaints")
        c1, c2, c3 = st.columns(3)
        s = c1.selectbox("Status", ["All"] + db.STATUSES); g = c2.selectbox("Category", ["All"] + db.CATEGORIES)
        q = c3.text_input("Search")
        rows = db.all_complaints(s, g, q)
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True) if rows else st.info("No complaints found.")
    elif page == "Update Status":
        st.header("Update Complaint Status")
        rows = db.all_complaints()
        if not rows: st.info("No complaints yet."); return
        cid = st.selectbox("Complaint", [r["complaint_id"] for r in rows],
                           format_func=lambda i: next(f"#{r['complaint_id']} - {r['title']} [{r['status']}]" for r in rows if r["complaint_id"] == i))
        new = st.selectbox("New status", db.STATUSES); rem = st.text_input("Remarks")
        if st.button("Update", type="primary"):
            db.update_status(cid, new, rem); st.success("Status updated"); st.rerun()
        st.subheader("History"); st.table(pd.DataFrame(db.status_history(cid)))
    else:
        st.header("Complaint Summary Report")
        sm = db.summary()
        a, b, c, d = st.columns(4)
        a.metric("Total", sm["total"]); b.metric("Pending", sm["by_status"]["Pending"])
        c.metric("In Progress", sm["by_status"]["In Progress"]); d.metric("Resolved", sm["by_status"]["Resolved"])
        st.write(f"**Resolution rate:** {sm['resolution_rate']}%")
        st.subheader("Complaints by category"); st.bar_chart(pd.Series(sm["by_category"]))
        st.download_button("Download summary (CSV)", pd.DataFrame(db.all_complaints()).to_csv(index=False), "complaint_summary.csv")

u = st.session_state.user
if not u: login_screen()
else:
    st.sidebar.write(f"👤 **{u['name']}** ({u['role']})")
    if st.sidebar.button("Logout"): st.session_state.user = None; st.rerun()
    (admin_view if u["role"] == "admin" else student_view)(u)
