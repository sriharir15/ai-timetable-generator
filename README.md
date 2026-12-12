# AI Timetable Generator

Creates conflict-free weekly class timetables using constraint satisfaction
(backtracking with the Minimum Remaining Values heuristic). Task ID: AI-EI-005.

## Features
- Course, teacher, room and time-slot data in `data/config.json`
- Hard constraints: no teacher, room or group clashes; availability; daily limits; room type and capacity
- Soft preferences: teacher preferred slots, classes spread over the week
- Multiple options ranked by score, conflict check, Excel/PDF export, Streamlit UI

## Setup (Python 3.10+)
    python -m venv .venv
    .venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
    pip install -r requirements.txt

## Run
    python main.py                  # console output + files in output/
    streamlit run app.py            # web interface
    python -m pytest                # tests
