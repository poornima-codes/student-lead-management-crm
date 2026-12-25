# Student Lead Management CRM

A small Streamlit CRM to demonstrate how an education counselling team can track prospective students through the admissions pipeline.

## Features
- Uses only four approved sample names: Poornima Singh, Niharika Singh, Tejal Verma and Ananya Singh.
- No phone numbers or email addresses are collected, displayed or stored.
- Add and update lead stage, program, assigned advisor, notes and follow-up date.
- Filter and search the lead pipeline.
- View total leads, active prospects, admissions and follow-ups due.
- Export the current records to CSV.

## Run locally
```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

The included `leads.csv` is demonstration data. Replace it only with information you are authorised to use.
