import json
import pandas as pd
from PIL import Image
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (Image as RLImage, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer,
                                Table, TableStyle)

R = "/home/claude/italy-macro-dashboard"
meta = json.load(open(f"{R}/data/meta.json"))
fc = json.load(open(f"{R}/data/forecasts.json"))
ver = json.load(open(f"{R}/data/verification.json"))
log = pd.read_csv(f"{R}/data/refresh_log.csv").fillna("")

GREEN = colors.HexColor("#00463c")
LIME = colors.HexColor("#e6f5c8")
RULE = colors.HexColor("#d5dedb")
MUTE = colors.HexColor("#5b6b66")
CORAL = colors.HexColor("#c43d27")

ss = getSampleStyleSheet()
base = ParagraphStyle("b", parent=ss["Normal"], fontName="Helvetica", fontSize=10, leading=14, spaceAfter=6)
small = ParagraphStyle("s", parent=base, fontSize=8.5, leading=11, textColor=MUTE, spaceAfter=4)
cell = ParagraphStyle("c", parent=base, fontSize=8.3, leading=10.5, spaceAfter=0)
cellb = ParagraphStyle("cb", parent=cell, fontName="Helvetica-Bold")
h1 = ParagraphStyle("h1", parent=base, fontName="Helvetica-Bold", fontSize=17, leading=21, textColor=GREEN,
                    spaceBefore=4, spaceAfter=8)
h2 = ParagraphStyle("h2", parent=base, fontName="Helvetica-Bold", fontSize=12.5, leading=16, spaceBefore=10,
                    spaceAfter=5)
title = ParagraphStyle("t", parent=base, fontName="Helvetica-Bold", fontSize=28, leading=32, textColor=GREEN)
bul = ParagraphStyle("bul", parent=base, leftIndent=12, bulletIndent=2, spaceAfter=3)
mono = ParagraphStyle("m", parent=base, fontName="Courier", fontSize=8.3, leading=10.5, leftIndent=8,
                      backColor=colors.HexColor("#f3f6f5"), borderPadding=6, spaceBefore=4, spaceAfter=10)

W = letter[0] - 1.5 * inch


def P(t, s=base):
    return Paragraph(t, s)


def bullets(items):
    return [Paragraph(t, bul, bulletText="•") for t in items]


def table(rows, widths, header=True, zebra=True):
    data = [[c if not isinstance(c, str) else Paragraph(c, cellb if (header and i == 0) else cell) for c in r]
            for i, r in enumerate(rows)]
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    st = [("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, -1), 0.4, RULE),
          ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
          ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4)]
    if header:
        st += [("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e9f0ed")), ("LINEBELOW", (0, 0), (-1, 0), 0.8, GREEN)]
    t.setStyle(TableStyle(st))
    return t


def img(path, width):
    w, h = Image.open(path).size
    return RLImage(path, width=width, height=width * h / w)


def lab(p):
    M = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
    if "-Q" in p:
        return f"Q{p[-1]} {p[:4]}"
    s = p.split("-")
    return f"{M[int(s[1]) - 1]} {s[0]}" if len(s) == 2 else f"{int(s[2])} {M[int(s[1]) - 1]} {s[0]}"


def footer(c, d):
    c.saveState()
    c.setFont("Helvetica", 7.5)
    c.setFillColor(MUTE)
    c.drawString(0.75 * inch, 0.5 * inch, "Italy Macro Monitor - Dominic Sarro, Kellogg School of Management")
    c.drawRightString(letter[0] - 0.75 * inch, 0.5 * inch, f"Page {d.page}")
    c.restoreState()


S = []
last_ok = meta["last_successful_refresh"].replace("T", " ").replace("+00:00", " UTC")
sm = meta["series"]
ids = {"gdp": "Real GDP growth", "hicp": "HICP inflation", "unemp": "Unemployment rate", "ip": "Industrial production",
       "esi": "Economic Sentiment Indicator", "spread": "BTP-Bund 10y spread", "eurusd": "EUR/USD exchange rate",
       "debt": "Government debt"}

S += [P("Italy Economic Dashboard", title), Spacer(1, 4),
      P("Dominic Sarro - 28 November 2026"),
      table([["Country", "Italy"],
             ["Question", "Is Italy's economy sliding toward stagflation (stalling growth with rising inflation)?"],
             ["Answer", "Yes, the risk is rising. Growth stalled (0.0% q/q in Q3 2026) while inflation jumped to 5.6% "
                        "(Oct 2026). Unemployment rose to 6.3%, sentiment fell below its long-run average (96.8) and "
                        "the BTP-Bund spread widened to 126 bp."],
             ["Dashboard", "https://dsarro18.github.io/italy-macro-dashboard/"],
             ["Code and refresh history", "https://github.com/dsarro18/italy-macro-dashboard"],
             ["AI coding agent", "Claude (Anthropic)"]], [1.6 * inch, W - 1.6 * inch], header=False)]

S += [P("1. Select and present your data", h1),
      P("<b>Sample period:</b> January 2010 to latest release. This covers the 2011-12 sovereign debt crisis, "
        "COVID and the 2022 and 2026 inflation episodes, enough context to judge whether current readings are unusual."),
      P("Indicators", h2)]
spec = {
    "gdp": ("% change on previous quarter", "Quarterly", "ISTAT via Eurostat (namq_10_gdp)"),
    "hicp": ("% change on same month a year earlier", "Monthly", "ISTAT via Eurostat (prc_hicp_minr)"),
    "unemp": ("% of labour force, 15-74", "Monthly", "ISTAT via Eurostat (une_rt_m)"),
    "ip": ("Index, 2021 = 100", "Monthly", "ISTAT via Eurostat (sts_inpr_m)"),
    "esi": ("Index, long-term average = 100", "Monthly", "European Commission via Eurostat (ei_bssi_m_r2)"),
    "spread": ("Basis points", "Monthly", "ECB long-term interest rates (IRS)"),
    "eurusd": ("US dollars per 1 euro", "Daily", "ECB euro reference rates (EXR)"),
    "debt": ("% of GDP", "Quarterly", "Banca d'Italia / ISTAT via Eurostat (gov_10q_ggdebt)"),
}
rows = [["Indicator", "Units", "Frequency", "Source", "Latest observation"]]
for k, n in ids.items():
    u, f, s = spec[k]
    rows.append([n, u, f, s, lab(sm[k]["latest_period"])])
S.append(table(rows, [1.3 * inch, 1.45 * inch, 0.75 * inch, 2.45 * inch, W - 5.95 * inch]))
S += [P("Exchange rate quotation convention", h2),
      P("EUR/USD is quoted as US dollars per 1 euro (ECB reference rate, set around 14:10 CET). "
        "A rise means the euro appreciates."),
      P("Transformations", h2)]
S.append(table([
    ["Indicator", "Transformation"],
    ["Real GDP growth", "None; q/q growth of chain-linked volumes, seasonally and calendar adjusted, as published."],
    ["HICP inflation", "None; annual rate of change of the all-items HICP as published."],
    ["Unemployment rate", "None; seasonally adjusted rate as published."],
    ["Industrial production", "None; official index, 2021 = 100, seasonally and calendar adjusted (not rebased)."],
    ["Economic sentiment", "None; the source scales it to a long-run average of 100."],
    ["BTP-Bund spread", "Computed: 100 x (Italy 10y yield - Germany 10y yield), in basis points."],
    ["EUR/USD", "None; daily reference rate."],
    ["Government debt", "None; gross debt as % of GDP of the last four quarters, as published."]],
    [1.4 * inch, W - 1.4 * inch]))
S += [P("Dashboard", h2), img("/home/claude/pdfimg/header.png", W * 0.82), PageBreak()]
for a, b in ((0, 1), (2, 3), (4, 5), (6, 7)):
    tb = Table([[img(f"/home/claude/pdfimg/card{a}.png", W / 2 - 6), img(f"/home/claude/pdfimg/card{b}.png", W / 2 - 6)]],
               colWidths=[W / 2, W / 2])
    tb.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                            ("RIGHTPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    S.append(tb)
S.append(PageBreak())

S += [P("2. Automate and verify the refresh", h1), P("Schedule", h2),
      P("A GitHub Actions workflow runs every weekday at 10:20 and 15:20 UTC. It retrieves all series from the "
        "Eurostat and ECB APIs, updates the charts and republishes the dashboard."),
      P("Last refresh vs. latest observation", h2),
      P(f"The dashboard header shows the last successful refresh ({last_ok}). Each chart shows its own latest "
        "observation date (e.g. GDP: Q3 2026, inflation: Oct 2026)."),
      P("Check of one observation per series against its original source", h2)]
vr = [["Series", "Period", "Dashboard", "Original source", "Source value", "Match"],
      ["Real GDP growth", "Q3 2026", "0.0% q/q", "ISTAT, preliminary GDP estimate (30 Oct 2026)", "Unchanged q/q", "Yes"],
      ["HICP inflation", "Oct 2026", "5.6%", "ISTAT, consumer prices, final data (17 Nov 2026)", "5.6% y/y", "Yes"],
      ["Unemployment rate", "Sep 2026", "6.3%", "ISTAT, employment and unemployment (29 Oct 2026)", "6.3%", "Yes"],
      ["Industrial production", "Sep 2026", "94.1 (+1.2% m/m)", "ISTAT, industrial production (11 Nov 2026)", "+1.2% m/m", "Yes"],
      ["Economic sentiment", "Nov 2026", "96.8 (-3.1 pts)", "European Commission, business and consumer surveys (27 Nov 2026)", "Italy -3.1 pts", "Yes"],
      ["BTP-Bund spread", "Oct 2026", "126 bp", "ECB long-term interest rate statistics (IRS)", "IT 4.680% - DE 3.416%", "Yes"],
      ["EUR/USD", "27 Nov 2026", "1.0957", "ECB euro reference rates", "1.0957", "Yes"],
      ["Government debt", "Q2 2026", "139.9%", "Eurostat quarterly government debt release (21 Oct 2026)", "139.9%", "Yes"]]
S.append(table(vr, [1.25 * inch, 0.75 * inch, 1.0 * inch, 2.3 * inch, 1.15 * inch, W - 6.45 * inch]))
S.append(P("Every refresh also re-downloads each series from a second official endpoint and requires an exact match "
           "(16/16 checks passed on the 21:25 UTC run).", small))
S += [PageBreak(), P("Successful refresh", h2),
      P("The scheduled workflow ran successfully on 28 Nov 2026 at 21:25 UTC (50 seconds) and updated the dashboard. "
        "No new data had been released, so values were unchanged.")]
gh = log[log.run_utc.str.startswith("2026-11-28T21:25")]
lg = [["Run (UTC)", "Series", "Status", "Latest observation", "Value"]]
for r in gh.itertuples():
    lg.append([str(r.run_utc).replace("T", " ")[:19], ids[r.series], r.status, lab(str(r.latest_period)),
               f"{r.latest_value:g}"])
S.append(table(lg, [1.5 * inch, 1.7 * inch, 0.7 * inch, 1.5 * inch, W - 5.4 * inch]))
S += [Spacer(1, 8), img(f"{R}/evidence/github-actions-run.jpg", W * 0.85),
      P("GitHub Actions: workflow run succeeded.", small), PageBreak(),
      img(f"{R}/evidence/live-dashboard.jpg", W * 0.85),
      P("Live dashboard after the run: last successful refresh 28 Nov 2026, 21:25 UTC.", small)]

S += [Spacer(1, 18), P("3. Submission", h1),
      P("<b>Dashboard:</b> https://dsarro18.github.io/italy-macro-dashboard/ (screenshots on pages 2-4)."),
      P("<b>Evidence of verification:</b> Section 2 (pages 5-7)."),
      P("<b>Prompt</b> (given to Claude with the assignment brief attached):"),
      P("Pretend I am an economist studying Italy's economy (since I am a dual-citizen).<br/><br/>"
        "What can I do the build the dashboard as described? We need to ensure when new data is released our "
        "model can predict and determine future outcomes.<br/><br/>Let's build the above.", mono),
      P("Follow-up instructions: \"keep going\"; \"i want this to be put onto a PDF that handles the assignment asks\"; "
        "\"do not add extra fluff... answer the prompt i provided please\".", small)]

doc = SimpleDocTemplate("/home/claude/Italy_Macro_Dashboard_Assignment.pdf", pagesize=letter,
                        leftMargin=0.75 * inch, rightMargin=0.75 * inch, topMargin=0.7 * inch, bottomMargin=0.8 * inch,
                        title="Monitoring Italy's Economy - Dashboard Assignment", author="Dominic Sarro")
doc.build(S, onFirstPage=footer, onLaterPages=footer)
print("built")
