import json

import streamlit as st

from exporters import to_excel, to_pdf
from timetable import TimetableGenerator, load_data

st.set_page_config(page_title="AI Timetable Generator", layout="wide")
st.title("AI Timetable Generator")

with st.sidebar:
    upload = st.file_uploader("Your own data (JSON, optional)", type="json")
    count = st.slider("Timetable options", 1, 5, 3)
    seed = st.number_input("Random seed", value=42, step=1)
    run = st.button("Generate timetable", type="primary")

try:
    data = json.load(upload) if upload else load_data()
    if run or "results" not in st.session_state or upload:
        gen = TimetableGenerator(data, seed=int(seed))
        st.session_state.gen = gen
        st.session_state.results = gen.generate(count)
except (KeyError, ValueError) as err:
    st.error(f"Could not read the data file. Check it against data/config.json. ({err})")
    st.stop()

gen, results = st.session_state.gen, st.session_state.results
if not results:
    st.error("No valid timetable found. Add rooms or slots, or relax teacher availability.")
    st.stop()

choice = st.selectbox("Option (best first)", range(len(results)), format_func=lambda i: f"Option {i + 1}")
schedule = results[choice]
m = gen.metrics(schedule)
for col, (label, key) in zip(st.columns(4), [("Classes", "classes"), ("Preferred slots used", "preferred_hits"),
                                             ("Free-period gaps", "gaps"), ("Score", "score")]):
    col.metric(label, m[key])

problems = gen.conflicts(schedule)
st.error("\n".join(problems)) if problems else st.success("No conflicts")

for tab, group in zip(st.tabs(list(gen.data["groups"])), gen.data["groups"]):
    tab.dataframe(gen.grid(schedule, group), width="stretch")

left, right = st.columns(2)
left.download_button("Download Excel", to_excel(gen, schedule), "timetable.xlsx")
right.download_button("Download PDF", to_pdf(gen, schedule), "timetable.pdf")
