import streamlit as st
import pandas as pd
from pathlib import Path
from datetime import date

st.set_page_config(page_title="Student Lead CRM", page_icon="🎓", layout="wide")
st.title("🎓 Student Lead Management CRM")
st.caption("A lightweight CRM to organise prospective students, counselling follow-ups and admission outcomes.")

DATA = Path("leads.csv")
COLUMNS = ["Lead ID","Student Name","Phone","Email","Program","Source","Stage","Assigned To","Next Follow-up","Notes"]

def load_data():
    if DATA.exists():
        df = pd.read_csv(DATA, dtype={"Phone": str})
        for col in COLUMNS:
            if col not in df.columns: df[col] = ""
        return df[COLUMNS]
    return pd.DataFrame(columns=COLUMNS)

def save_data(df):
    df.to_csv(DATA, index=False)

df = load_data()
with st.sidebar:
    st.header("Filters")
    stages = st.multiselect("Lead stage", sorted(df["Stage"].dropna().unique()), default=sorted(df["Stage"].dropna().unique()))
    programs = st.multiselect("Program", sorted(df["Program"].dropna().unique()), default=sorted(df["Program"].dropna().unique()))
    search = st.text_input("Search name, phone or email")

filtered = df[df["Stage"].isin(stages) & df["Program"].isin(programs)] if len(df) else df
if search:
    mask = filtered.astype(str).apply(lambda col: col.str.contains(search, case=False, na=False)).any(axis=1)
    filtered = filtered[mask]

c1,c2,c3,c4 = st.columns(4)
c1.metric("Total leads", len(df))
c2.metric("Active prospects", int((df["Stage"].isin(["New","Contacted","Counselling","Interested"])).sum()) if len(df) else 0)
c3.metric("Admissions", int((df["Stage"]=="Admitted").sum()) if len(df) else 0)
c4.metric("Follow-ups due", int((pd.to_datetime(df["Next Follow-up"], errors="coerce").dt.date <= date.today()).sum()) if len(df) else 0)

st.subheader("Lead pipeline")
st.dataframe(filtered, use_container_width=True, hide_index=True)

st.subheader("Add a new lead")
with st.form("new_lead", clear_on_submit=True):
    a,b = st.columns(2)
    name = a.text_input("Student name *")
    phone = b.text_input("Phone")
    email = a.text_input("Email")
    program = b.text_input("Program of interest")
    source = a.selectbox("Lead source", ["Website","Referral","Social Media","Advertisement","Event","Other"])
    stage = b.selectbox("Stage", ["New","Contacted","Counselling","Interested","Application","Admitted","Not Interested"])
    owner = a.text_input("Assigned to")
    follow = b.date_input("Next follow-up", value=date.today())
    notes = st.text_area("Notes")
    submitted = st.form_submit_button("Save lead", type="primary")
    if submitted:
        if not name.strip():
            st.error("Student name is required.")
        else:
            next_id = int(pd.to_numeric(df["Lead ID"], errors="coerce").max()) + 1 if len(df) and pd.to_numeric(df["Lead ID"], errors="coerce").notna().any() else 1
            row = pd.DataFrame([[next_id,name.strip(),phone,email,program,source,stage,owner,str(follow),notes]], columns=COLUMNS)
            save_data(pd.concat([df,row], ignore_index=True))
            st.success("Lead saved. Refresh the page to see the updated pipeline.")
            st.rerun()

st.subheader("Update an existing lead")
if len(df):
    lead_ids = df["Lead ID"].astype(str).tolist()
    selected = st.selectbox("Select lead ID", lead_ids)
    row = df[df["Lead ID"].astype(str)==selected].iloc[0]
    with st.form("update_lead"):
        new_stage = st.selectbox("New stage", ["New","Contacted","Counselling","Interested","Application","Admitted","Not Interested"], index=["New","Contacted","Counselling","Interested","Application","Admitted","Not Interested"].index(row["Stage"]) if row["Stage"] in ["New","Contacted","Counselling","Interested","Application","Admitted","Not Interested"] else 0)
        new_follow = st.date_input("Next follow-up date", value=pd.to_datetime(row["Next Follow-up"], errors="coerce").date() if pd.notna(pd.to_datetime(row["Next Follow-up"], errors="coerce")) else date.today())
        new_notes = st.text_area("Update notes", value=str(row["Notes"]))
        if st.form_submit_button("Update lead"):
            df.loc[df["Lead ID"].astype(str)==selected, ["Stage","Next Follow-up","Notes"]] = [new_stage,str(new_follow),new_notes]
            save_data(df)
            st.success("Lead updated.")
            st.rerun()

st.download_button("Download leads as CSV", df.to_csv(index=False).encode("utf-8"), "student_leads.csv", "text/csv")
st.caption("Demo project: data is stored locally in leads.csv. Use appropriate access controls before storing real student information.")
