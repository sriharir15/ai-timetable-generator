from io import BytesIO

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Table


def to_excel(gen, schedule):
    buf = BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        for group in gen.data["groups"]:
            gen.grid(schedule, group).to_excel(writer, sheet_name=group)
            sheet = writer.sheets[group]
            for col in "ABCDEF":
                sheet.column_dimensions[col].width = 34
    return buf.getvalue()


def to_pdf(gen, schedule):
    buf, story = BytesIO(), []
    styles = getSampleStyleSheet()
    for group in gen.data["groups"]:
        g = gen.grid(schedule, group)
        rows = [["Time", *g.columns]] + [
            [slot, *[v.replace(" | ", "\n") for v in g.loc[slot]]] for slot in g.index]
        table = Table(rows, colWidths=[80] + [135] * len(g.columns))
        table.setStyle([("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                        ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
                        ("FONTSIZE", (0, 0), (-1, -1), 8),
                        ("VALIGN", (0, 0), (-1, -1), "MIDDLE")])
        story += [Paragraph(f"Timetable for {group}", styles["Title"]), table, PageBreak()]
    SimpleDocTemplate(buf, pagesize=landscape(A4)).build(story[:-1])
    return buf.getvalue()
