# Project report: AI Timetable Generator

## Problem
Assign every weekly class hour a day, time and room without clashes.

## Method
Each class hour is a CSP variable; its domain is every valid (day, slot, room).
The solver picks the course with the fewest valid options first, tries the most
preferred option, and backtracks on dead ends. A step limit stops endless searches.

    score = 100 + 3 x preferred slots - 2 x gaps - 5 x same-day repeats

## Modules
- `timetable.py`: solver, metrics, conflict check
- `exporters.py`: Excel and PDF
- `main.py` / `app.py`: command line and web interfaces

## Improvements over the sample code
The sample never checks teacher double-booking, compares course IDs where room
and teacher IDs are needed, and places classes by random attempts.

## Limitations and future work
The score only ranks solutions and is not proven optimal. Classes are one hour
long. Google OR-Tools could be used for larger institutions and lab blocks.
