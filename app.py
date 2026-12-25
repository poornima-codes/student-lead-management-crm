import streamlit as st
import pandas as pd
from pathlib import Path
from datetime import date

st.set_page_config(page_title="Student Lead CRM", page_icon="🎓", layout="wide")
st.title("🎓 Student Lead Management CRM")
st.caption("Manage prospective students, counselling stages and follow-up dates.")

DATA = Path("leads.csv")
ALLOWED_NAMES = ["Poornima Singh", "Niharika Singh", "Tejal Verma", "Ananya Singh"]
COLUMNS = ["Lead ID", "Student Name", "Program", "Source", "Stage", "Assigned To", "Next Follow-up", "Notes"]
STAGES = ["New", "Contacted", "Counselling", "Interested", "Application", "Admitted", "Not Interested"]

def load_data():
    if DATA.exists():
        df = pd.read_csv(DATA)
        # Keep only the approved fields and names; discard legacy contact columns.
        for col in COLUMNS:
            if col not in df.columns:
                df[col] = ""
        df = df[COLUMNS]
        df = df[df["Student Name"].isin(ALLOWED_NAMES)]
        return df
    return pd.DataFrame(columns=COLUMNS)

def save_data(df):
    df[COLUMNS].to_csv(DATA, index=False)

df = load_data()

with st.sidebar:
    st.header("Filters")
    stages = st.multiselect("Lead stage", STAGES, default=STAGES)
    programs = st.multiselect("Program", sorted(df["Program"].dropna().unique()), default=sorted(df["Program"].dropna().unique()))
    search = st.text_input("Search approved student names")

filtered = df[df["Stage"].isin(stages) & df["Program"].isin(programs)] if len(df) else df
if search:
    filtered = filtered[filtered["Student Name"].str.contains(search, case=False, na=False)]

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total leads", len(df))
c2.metric("Active prospects", int(df["Stage"].isin(["New", "Contacted", "Counselling", "Interested"]).sum()) if len(df) else 0)
c3.metric("Admissions", int((df["Stage"] == "Admitted").sum()) if len(df) else 0)
due = pd.to_datetime(df["Next Follow-up"], errors="coerce").dt.date <= date.today() if len(df) else pd.Series(dtype=bool)
c4.metric("Follow-ups due", int(due.sum()) if len(df) else 0)

st.subheader("Lead pipeline")
st.dataframe(filtered, use_container_width=True, hide_index=True)

st.subheader("Add a lead")
with st.form("new_lead", clear_on_submit=True):
    a, b = st.columns(2)
    name = a.selectbox("Student name", ALLOWED_NAMES)
    program = b.text_input("Program of interest")
    source = a.selectbox("Lead source", ["Website", "Referral", "Social Media", "Advertisement", "Event", "Other"])
    stage = b.selectbox("Stage", STAGES)
    owner = a.text_input("Assigned advisor")
    follow = b.date_input("Next follow-up", value=date.today())
    notes = st.text_area("Notes")
    submitted = st.form_submit_button("Save lead", type="primary")
    if submitted:
        if len(df) and (df["Student Name"] == name).any():
            st.error("This approved name already has a lead record. Update the existing record instead.")
        else:
            next_id = int(pd.to_numeric(df["Lead ID"], errors="coerce").max()) + 1 if len(df) and pd.to_numeric(df["Lead ID"], errors="coerce").notna().any() else 1
            new_row = pd.DataFrame([[next_id, name, program.strip(), source, stage, owner.strip(), str(follow), notes.strip()]], columns=COLUMNS)
            save_data(pd.concat([df, new_row], ignore_index=True))
            st.success("Lead saved.")
            st.rerun()

st.subheader("Update an existing lead")
if len(df):
    selected = st.selectbox("Select student", df["Student Name"].tolist())
    row = df[df["Student Name"] == selected].iloc[0]
    with st.form("update_lead"):
        new_program = st.text_input("Program", value=str(row["Program"]))
        new_stage = st.selectbox("Stage", STAGES, index=STAGES.index(row["Stage"]) if row["Stage"] in STAGES else 0)
        new_owner = st.text_input("Assigned advisor", value=str(row["Assigned To"]))
        parsed_date = pd.to_datetime(row["Next Follow-up"], errors="coerce")
        default_date = parsed_date.date() if pd.notna(parsed_date) else date.today()
        new_follow = st.date_input("Next follow-up date", value=default_date)
        new_notes = st.text_area("Notes", value=str(row["Notes"]))
        if st.form_submit_button("Update lead"):
            df.loc[df["Student Name"] == selected, ["Program", "Stage", "Assigned To", "Next Follow-up", "Notes"]] = [new_program.strip(), new_stage, new_owner.strip(), str(new_follow), new_notes.strip()]
            save_data(df)
            st.success("Lead updated.")
            st.rerun()

st.download_button("Download leads as CSV", df.to_csv(index=False).encode("utf-8"), "student_leads.csv", "text/csv")
st.caption("Demo data uses only the four approved names. No phone numbers or email addresses are collected or stored.")
