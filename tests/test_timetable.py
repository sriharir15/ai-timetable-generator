from timetable import TimetableGenerator


def test_all_hard_constraints():
    for seed in range(10):
        gen = TimetableGenerator(seed=seed)
        s = gen.solve()
        assert s and len(s) == len(gen.sessions)
        assert gen.conflicts(s) == []
        rooms = {r["id"]: r for r in gen.data["rooms"]}
        for x in s:
            t = gen.teachers[x["teacher"]]
            assert f"{x['day']}-{x['slot']}" not in t["unavailable"]
            assert rooms[x["room"]]["capacity"] >= gen.data["groups"][x["group"]]
            same_day = [y for y in s if y["day"] == x["day"] and y["teacher"] == x["teacher"]]
            assert len(same_day) <= t["max_per_day"]


def test_impossible_input_returns_none():
    gen = TimetableGenerator(seed=1)
    gen.data["rooms"] = []
    assert gen.solve() is None
