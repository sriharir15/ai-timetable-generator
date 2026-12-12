"""Timetable generation as a Constraint Satisfaction Problem.

Variables : one per weekly class hour of each course
Domains   : (day, slot, room) combinations
Hard rules: no teacher/room/group clash, availability, daily limit,
            room type and capacity
Soft rules: teacher preferences, spread across the week, few gaps
"""
import json
import random
from pathlib import Path

import pandas as pd

DATA_FILE = Path(__file__).parent / "data" / "config.json"


def load_data(path=DATA_FILE):
    with open(path) as f:
        return json.load(f)


class TimetableGenerator:
    def __init__(self, data=None, seed=None):
        self.data = data or load_data()
        self.rng = random.Random(seed)
        self.teachers = {t["id"]: t for t in self.data["teachers"]}
        self.sessions = [c for c in self.data["courses"] for _ in range(c["hours"])]

    def candidates(self, course, schedule):
        """All (day, slot, room) choices that break no hard rule."""
        teacher = self.teachers[course["teacher"]]
        size = self.data["groups"][course["group"]]
        # smallest suitable room first, so large rooms stay free
        rooms = sorted((r for r in self.data["rooms"]
                        if r["type"] == course["room_type"] and r["capacity"] >= size),
                       key=lambda r: r["capacity"])
        options = []
        for day in self.data["days"]:
            today = [x for x in schedule if x["day"] == day]
            if sum(x["teacher"] == teacher["id"] for x in today) >= teacher["max_per_day"]:
                continue
            for slot in self.data["slots"]:
                if f"{day}-{slot}" in teacher["unavailable"]:
                    continue
                now = [x for x in today if x["slot"] == slot]
                if any(x["teacher"] == teacher["id"] or x["group"] == course["group"] for x in now):
                    continue
                busy = {x["room"] for x in now}
                room = next((r["id"] for r in rooms if r["id"] not in busy), None)
                if room:
                    options.append((day, slot, room))
        return options

    def preference(self, course, option, schedule):
        """Higher is better. Guides which option is tried first."""
        day, slot, _ = option
        value = self.rng.random()
        if f"{day}-{slot}" in self.teachers[course["teacher"]]["preferred"]:
            value += 3
        value -= 4 * sum(x["day"] == day and x["course_id"] == course["id"] for x in schedule)
        value -= 0.5 * sum(x["day"] == day and x["group"] == course["group"] for x in schedule)
        value -= 0.2 * self.data["slots"].index(slot)
        return value

    def solve(self, max_steps=20000):
        """Backtracking search, scheduling the most constrained course first."""
        schedule, steps = [], 0

        def backtrack(remaining):
            nonlocal steps
            if not remaining:
                return True
            steps += 1
            if steps > max_steps:
                return False
            # Minimum Remaining Values heuristic
            domains = {c["id"]: self.candidates(c, schedule) for c in remaining}
            i = min(range(len(remaining)), key=lambda k: len(domains[remaining[k]["id"]]))
            course = remaining[i]
            rest = remaining[:i] + remaining[i + 1:]
            options = sorted(domains[course["id"]],
                             key=lambda o: self.preference(course, o, schedule), reverse=True)
            for day, slot, room in options:
                schedule.append({"day": day, "slot": slot, "room": room,
                                 "course_id": course["id"], "course": course["name"],
                                 "teacher": course["teacher"], "group": course["group"]})
                if backtrack(rest):
                    return True
                schedule.pop()
                if steps > max_steps:
                    break
            return False

        return schedule if backtrack(self.sessions) else None

    def metrics(self, schedule):
        slots = self.data["slots"]
        preferred = sum(f"{x['day']}-{x['slot']}" in self.teachers[x["teacher"]]["preferred"]
                        for x in schedule)
        by_group, by_course = {}, {}
        for x in schedule:
            by_group.setdefault((x["group"], x["day"]), []).append(slots.index(x["slot"]))
            by_course.setdefault((x["course_id"], x["day"]), []).append(x)
        gaps = sum(max(v) - min(v) + 1 - len(v) for v in by_group.values())
        repeats = sum(len(v) - 1 for v in by_course.values())
        return {"classes": len(schedule), "preferred_hits": preferred,
                "gaps": gaps, "same_day_repeats": repeats,
                "score": 100 + 3 * preferred - 2 * gaps - 5 * repeats}

    def generate(self, options=3):
        """Return up to `options` timetables, best score first."""
        found = [s for s in (self.solve() for _ in range(options)) if s]
        return sorted(found, key=lambda s: self.metrics(s)["score"], reverse=True)

    def conflicts(self, schedule):
        """Independent check of a finished timetable."""
        problems, seen = [], set()
        for x in schedule:
            for kind in ("teacher", "room", "group"):
                key = (kind, x[kind], x["day"], x["slot"])
                if key in seen:
                    problems.append(f"{kind} clash: {x[kind]} on {x['day']} {x['slot']}")
                seen.add(key)
        return problems

    def grid(self, schedule, group):
        g = pd.DataFrame("", index=self.data["slots"], columns=self.data["days"])
        for x in schedule:
            if x["group"] == group:
                name = self.teachers[x["teacher"]]["name"]
                g.loc[x["slot"], x["day"]] = f"{x['course_id']} | {name} | {x['room']}"
        return g
