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

# ------------------------------------------------------------------ cover
S += [Spacer(1, 0.4 * inch), P("Monitoring Italy's Economy", title),
      P("An automatically refreshing macro dashboard with a nowcasting layer", ParagraphStyle(
          "st", parent=base, fontSize=14, leading=18, textColor=MUTE, spaceAfter=18)),
      P("<b>Dominic Sarro</b> - Kellogg School of Management - 28 November 2026"), Spacer(1, 10)]
cover = [["Live dashboard", "https://dsarro18.github.io/italy-macro-dashboard/"],
         ["Code and refresh history", "https://github.com/dsarro18/italy-macro-dashboard"],
         ["Built with", "Claude (Anthropic) as the AI coding agent; Python, Eurostat and ECB APIs, GitHub Actions"],
         ["Last successful refresh", last_ok],
         ["Refresh schedule", "Weekdays 10:20 and 15:20 UTC (GitHub Actions)"]]
S.append(table(cover, [1.8 * inch, W - 1.8 * inch], header=False))
S += [Spacer(1, 14), P("Question", h2),
      P("Is Italy sliding toward stagflation, and are new data releases surprising a simple statistical baseline? "
        "The dashboard tracks the four dimensions of that question: activity (GDP, industrial production, "
        "sentiment), prices (inflation), the labour market (unemployment), and financial and fiscal stress "
        "(the BTP-Bund spread, government debt, the euro)."),
      P("What the data show at the latest refresh", h2)]
S += bullets([
    "Real GDP was flat in Q3 2026 (0.0% q/q), and the sentiment-based nowcast puts Q4 at about 0.0% "
    f"(80% range {fc['gdp']['forecast'][0]['lo']:+.1f}% to {fc['gdp']['forecast'][0]['hi']:+.1f}%).",
    "HICP inflation jumped to 5.6% y/y in October 2026, from 4.2% in September and 1.0% in January.",
    "The BTP-Bund spread widened 38 bp to 126 bp in October; economic sentiment fell to 96.8, below its "
    "long-run average of 100.",
    "Unemployment is 6.3%, up from about 5.1% in spring 2026. Debt is 139.9% of GDP.",
    "Both the inflation and spread releases fell outside the model's 80% forecast band: news the baseline "
    "did not anticipate."])
S += [Spacer(1, 8), P("How this document maps to the assignment", h2)]
S.append(table([["Assignment ask", "Where it is answered"],
                ["1. Select and present 4-8 indicators from primary sources; units, frequency, source, latest "
                 "observation; exchange-rate convention; transformations; sample period", "Section 1 (pages 2-7)"],
                ["2. Automate the refresh; show last refresh separately from latest observation; check one "
                 "observation per series against its source; demonstrate a refresh", "Section 2 (pages 8-11)"],
                ["3. Submit the dashboard, the prompt and the verification evidence", "Section 3 (page 12)"]],
               [W - 1.9 * inch, 1.9 * inch]))
S.append(PageBreak())

# ------------------------------------------------------------------ section 1
S += [P("1. Select and present the data", h1),
      P("Eight indicators, all from official producers (ISTAT, Banca d'Italia, the European Commission and "
        "the ECB). They are retrieved through two primary-source APIs: Eurostat, which republishes ISTAT and "
        "Commission data unchanged, and the ECB Data Portal. No secondary sources are used. ISTAT's own API "
        "was unreachable from the build environment, so its series are taken from Eurostat's copy and "
        "checked against ISTAT press releases (Section 2)."),
      P("<b>Sample period:</b> January 2010 to the latest release. This covers the 2011-12 sovereign debt "
        "crisis (spread above 500 bp), the 2020 COVID collapse, the 2022 energy-driven inflation peak and the "
        "2026 shock, giving enough history to judge whether current readings are unusual. The dashboard has "
        "a selector to zoom to 10, 5 or 2 years.")]
ids = {"gdp": "Real GDP growth", "hicp": "HICP inflation", "unemp": "Unemployment rate", "ip": "Industrial production",
       "esi": "Economic Sentiment Indicator", "spread": "BTP-Bund 10y spread", "eurusd": "EUR/USD exchange rate",
       "debt": "Government debt"}
spec = {
    "gdp": ("% change on previous quarter", "Quarterly", "ISTAT national accounts via Eurostat (namq_10_gdp)"),
    "hicp": ("% change on same month a year earlier", "Monthly", "ISTAT via Eurostat (prc_hicp_minr)"),
    "unemp": ("% of labour force, 15-74", "Monthly", "ISTAT labour force survey via Eurostat (une_rt_m)"),
    "ip": ("Index, 2021 = 100", "Monthly", "ISTAT via Eurostat (sts_inpr_m)"),
    "esi": ("Index, long-term average = 100", "Monthly", "European Commission DG ECFIN via Eurostat (ei_bssi_m_r2)"),
    "spread": ("Basis points", "Monthly", "ECB long-term interest rates (IRS), from Banca d'Italia and Bundesbank"),
    "eurusd": ("US dollars per 1 euro", "Daily", "ECB euro reference rates (EXR)"),
    "debt": ("% of GDP", "Quarterly", "Banca d'Italia / ISTAT via Eurostat (gov_10q_ggdebt)"),
}
dec = {"gdp": 1, "hicp": 1, "unemp": 1, "ip": 1, "esi": 1, "spread": 1, "eurusd": 4, "debt": 1}
rows = [["Indicator", "Units", "Freq.", "Source", "Latest obs.", "Value"]]
for k, n in ids.items():
    u, f, s = spec[k]
    rows.append([n, u, f, s, lab(sm[k]["latest_period"]), f"{sm[k]['latest_value']:.{dec[k]}f}"])
S.append(table(rows, [1.15 * inch, 1.2 * inch, 0.6 * inch, 2.25 * inch, 0.8 * inch, 0.5 * inch]))
S.append(P(f"Latest observation dates as of the refresh at {last_ok}. Each chart on the dashboard repeats its "
           "own units, frequency, source (linked), latest observation and transformation.", small))
S += [P("Exchange rate quotation convention", h2),
      P("EUR/USD is the ECB euro foreign exchange reference rate, set around 14:10 CET on TARGET business days, "
        "quoted as <b>US dollars per 1 euro</b>. A <b>rise</b> means the euro <b>appreciates</b> against the "
        "dollar. The latest value, 1.0957 on 27 Nov 2026, means one euro buys 1.0957 dollars. The dashboard tile "
        "reports the % change against the same date a year earlier."),
      P("Transformations", h2)]
S.append(table([
    ["Indicator", "Transformation"],
    ["Real GDP growth", "None applied here. The source publishes the q/q growth of chain-linked volumes, seasonally "
                        "and calendar adjusted (SCA)."],
    ["HICP inflation", "None. Annual rate of change of the all-items harmonised index. From 2026 Eurostat uses "
                       "the ECOICOP ver.2 classification and has back-cast the history; the old series ends Dec "
                       "2025. HICP (5.6%) is used rather than ISTAT's national NIC (5.5%) because it is the "
                       "euro-area-comparable measure the ECB targets."],
    ["Unemployment", "None; seasonally adjusted rate as published."],
    ["Industrial production", "Published index is kept at its official base, 2021 = 100 (no rebasing). The chart "
                              "tooltip adds y/y growth computed as 100 x (I<sub>t</sub> / I<sub>t-12</sub> - 1)."],
    ["Economic sentiment", "None. The source scales the composite of five confidence surveys to a long-run mean "
                           "of 100 and standard deviation of 10."],
    ["BTP-Bund spread", "Computed: 100 x (Italy 10y yield - Germany 10y yield), from the monthly averages of "
                        "the EMU convergence benchmark yields (% p.a.), giving basis points."],
    ["EUR/USD", "None; daily reference rate."],
    ["Government debt", "None. Consolidated gross debt (Maastricht definition) at end of quarter, divided by "
                        "GDP of the last four quarters."]], [1.4 * inch, W - 1.4 * inch]))
S.append(PageBreak())

S += [P("The dashboard", h1),
      P("The first screen states the finding as its title, shows quarterly GDP growth with the nowcast "
        "(hatched bar with its 80% range), the refresh time stamp, and the latest value of all eight indicators "
        "with their change and observation date. <b>The last successful refresh time is shown separately from "
        "each indicator's latest observation date.</b>"),
      img("/home/claude/pdfimg/header.png", W), PageBreak(),
      P("Indicator charts (full sample, January 2010 onward)", h2),
      P("Each card shows the chart (dashed line and shaded fan = model forecast, not data) and the metadata the "
        "assignment asks for. Hovering shows exact values.", small)]
for a, b in ((0, 1), (2, 3), (4, 5), (6, 7)):
    t = Table([[img(f"/home/claude/pdfimg/card{a}.png", W / 2 - 6), img(f"/home/claude/pdfimg/card{b}.png", W / 2 - 6)]],
              colWidths=[W / 2, W / 2])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    S.append(t)
S.append(PageBreak())

S += [P("Forecasting layer: what happens when new data arrive", h1),
      P("Beyond the brief, the dashboard includes a forecasting layer so that each release can be read against "
        "a baseline. Every refresh refits all models from scratch on the newest data."),
      img("/home/claude/pdfimg/monitor.png", W * 0.8), Spacer(1, 4)]
S += bullets([
    "<b>GDP nowcast (bridge equation):</b> OLS of q/q GDP growth on the quarterly average of the sentiment index "
    "(ESI - 100), its quarterly change and lagged GDP growth; 2010 onward, COVID quarters excluded "
    f"(R<super>2</super> = {fc['gdp']['r2']}, n = {fc['gdp']['nobs']}). The ESI comes out about two months before GDP, "
    "so it nowcasts the quarter GDP hasn't reported yet.",
    "<b>ARIMA</b> for inflation, unemployment and the spread, six months ahead with 80% intervals; the "
    "differencing order is chosen by an ADF test and the lag order by AIC.",
    "<b>Release surprise:</b> each latest release is compared with the model's forecast made one step earlier "
    "using only data available before that release; z-scores beyond +/-1.28 are flagged.",
    "<b>Real-time record:</b> every refresh appends its forecasts to data/forecast_log.csv, so later releases "
    "are scored against forecasts that genuinely came before them."])
bt = [["Model", "Backtest window", "Model RMSE", "Naive RMSE", "Ratio"]]
for k, n in (("gdp", "GDP nowcast"), ("hicp", "HICP inflation ARIMA"), ("unemp", "Unemployment ARIMA"),
             ("spread", "Spread ARIMA")):
    f = fc[k]
    bt.append([n, f"{lab(f['backtest'][0]['period'])} - {lab(f['backtest'][-1]['period'])}",
               f"{f['rmse_model']:.3f}", f"{f['rmse_naive']:.3f}", f"{f['rmse_model'] / f['rmse_naive']:.2f}"])
S += [Spacer(1, 4), KeepTogether([P("Out-of-sample accuracy against a no-change forecast", h2),
                                  table(bt, [1.8 * inch, 1.9 * inch, 1 * inch, 1 * inch, W - 5.7 * inch])]),
      P("The GDP nowcast beats a no-change forecast by about 18%. The ARIMA models only roughly match no-change, "
        "as is usual for persistent monthly series. They are reduced-form baselines: they extrapolate the data's "
        "own dynamics and cannot anticipate shocks such as energy prices, so the inflation path toward 7% should "
        "be read as momentum, not a prediction.", small), PageBreak()]

# ------------------------------------------------------------------ section 2
S += [P("2. Automate and verify the refresh", h1), P("How the refresh is automated", h2)]
S += bullets([
    "<b>Pipeline:</b> refresh.py downloads all eight series through the APIs, validates them, saves CSVs, refits the "
    "models, appends to the logs and rebuilds the dashboard (docs/index.html). verify.py then cross-checks the data.",
    "<b>Schedule:</b> a GitHub Actions workflow (.github/workflows/refresh.yml) runs on cron "
    "<font face='Courier'>20 10 * * 1-5</font> and <font face='Courier'>20 15 * * 1-5</font>, i.e. every weekday "
    "at 10:20 UTC (after Eurostat's 11:00 CET release window) and 15:20 UTC (after the ECB's ~14:10 CET reference "
    "rates). It commits the refreshed data and page, and GitHub Pages republishes the live site.",
    "<b>Two separate dates:</b> the header shows <i>Last successful refresh</i> (a time stamp written by the "
    "pipeline, shown in UTC and Rome time). Each indicator shows its own <i>Latest observation</i> (the most recent "
    "period the source has published). They differ by design: a refresh on 28 Nov finds GDP for Q3 and inflation "
    "for October.",
    "<b>Safeguards:</b> retries with backoff; a sanity range per series (bad pulls are rejected, not plotted); "
    "if a series fails, its last good copy is kept and labelled stale, and the last-successful time stamp only "
    "advances when all eight series succeed; source revisions are counted in the log."])
S += [P("Verification: one or more observations per series checked against the source", h2),
      P("<b>(a) Automated cross-check.</b> verify.py downloads each series again through a <i>different publication "
        "channel</i> from the one the dashboard uses, and requires an exact match. It checks the latest observation "
        "and one historical observation. Eurostat series are re-pulled from the Eurostat SDMX 2.1 endpoint, the "
        "spread from Eurostat's separate copy of the convergence yields (irt_lt_mcby_m), and EUR/USD from the ECB's "
        "official reference-rate file (eurofxref-hist.zip). Result: <b>"
        f"{sum(r['match'] for r in ver['rows'])}/{len(ver['rows'])} checks passed</b> "
        f"(run {ver['checked_at'].replace('T', ' ').replace('+00:00', ' UTC')}, inside GitHub Actions).")]
vr = [["Series", "Check", "Period", "Dashboard", "Independent source", "Match"]]
for r in ver["rows"]:
    vr.append([ids[r["series"]], r["check"], r["period"], f"{r['dashboard']:g}", f"{r['independent_source']:g}",
               "Yes" if r["match"] else "NO"])
S.append(table(vr, [1.6 * inch, 0.8 * inch, 0.9 * inch, 1.0 * inch, 1.3 * inch, W - 5.6 * inch]))
S += [Spacer(1, 8),
      KeepTogether([P("<b>(b) Manual check against the original producers' press releases.</b>"),
                    table([["Series", "Period", "Dashboard", "Original source", "Source value", "Match"],
                           ["Real GDP growth", "Q3 2026", "0.0% q/q",
                            "ISTAT, Stima preliminare del Pil - III trimestre 2026 (30 Oct 2026)",
                            "Unchanged on previous quarter", "Yes"],
                           ["HICP inflation", "Oct 2026", "5.6% y/y",
                            "ISTAT, Prezzi al consumo - dati definitivi, ottobre 2026 (17 Nov 2026)",
                            "IPCA +5.6% y/y, +1.2% m/m", "Yes"],
                           ["Unemployment", "Sep 2026", "6.3%",
                            "ISTAT, Occupati e disoccupati - settembre 2026 (29 Oct 2026)", "6.3%, stable", "Yes"],
                           ["EUR/USD", "27 Nov 2026", "1.0957", "ECB euro reference rates", "1.0957", "Yes"]],
                          [1.05 * inch, 0.75 * inch, 0.75 * inch, 2.35 * inch, 1.5 * inch, W - 6.4 * inch])]),
      P("Other series (industrial production, sentiment, spread, debt) are covered by the automated check in (a), "
        "which compares them with a second official channel of the same producer.", small), PageBreak()]

S += [P("Demonstration of a successful refresh", h2),
      P("The refresh ran three times on 28 Nov 2026: twice in the build environment and once unattended on GitHub "
        "Actions, the host that runs the schedule. Every series returned <b>ok</b> on every run. <i>New obs</i> "
        "is 0 because no source published new data between runs; as the assignment notes, that is still a "
        "successful refresh. The pipeline fetched, validated, refit the models and rebuilt the page, and the "
        "last-refresh time stamp advanced.")]
lg = [["Run (UTC)", "Series", "Status", "Latest period", "Value", "Obs", "New", "Revised"]]
for r in log.itertuples():
    lg.append([str(r.run_utc).replace("T", " ")[:19], r.series, r.status, str(r.latest_period),
               f"{r.latest_value:g}" if r.latest_value != "" else "", str(r.n_obs), str(r.new_obs), str(r.revised_obs)])
S.append(table(lg, [1.35 * inch, 0.65 * inch, 0.5 * inch, 0.95 * inch, 0.75 * inch, 0.55 * inch, 0.5 * inch,
                    W - 5.25 * inch]))
S += [P("Source: data/refresh_log.csv, written by the pipeline. The 21:25 UTC run is the GitHub Actions run.", small),
      PageBreak(),
      P("GitHub Actions run (screenshot)", h2),
      P("The workflow \"Refresh Italy dashboard\" completed successfully in 50 seconds, committed \"Scheduled refresh "
        "2026-11-28 21:25 UTC\", and triggered the GitHub Pages deployment."),
      img(f"{R}/evidence/github-actions-run.jpg", W), Spacer(1, 10),
      P("Live dashboard after the automated run (screenshot)", h2),
      P("https://dsarro18.github.io/italy-macro-dashboard/ shows \"Last successful refresh: 28 Nov 2026, 21:25 UTC\", "
        "the time of the GitHub Actions run."),
      img(f"{R}/evidence/live-dashboard.jpg", W), PageBreak()]

# ------------------------------------------------------------------ section 3
S += [P("3. Submission", h1), P("Dashboard", h2),
      P("Live and refreshing: https://dsarro18.github.io/italy-macro-dashboard/. Screenshots are on pages 4-6. Code, "
        "data, logs and workflow: https://github.com/dsarro18/italy-macro-dashboard."),
      P("Prompt used to produce the dashboard", h2),
      P("Tool: Claude (Anthropic), working as an AI coding agent with shell, Python, web and browser access. The "
        "full instructions I gave, in order:"),
      P("<b>Prompt 1</b> (with the assignment brief attached as an image):", base),
      P("Pretend I am an economist studying Italy's economy (since I am a dual-citizen).<br/><br/>"
        "What can I do the build the dashboard as described? We need to ensure when new data is released our "
        "model can predict and determine future outcomes.<br/><br/>Let's build the above.", mono),
      P("<b>Clarifying choice</b> (answered when the agent asked where to host the scheduled refresh): "
        "\"New public repo\" on GitHub, with GitHub Actions for the schedule and GitHub Pages for the live page.", base),
      P("<b>Prompt 2:</b>", base), P("keep going", mono),
      P("<b>Prompt 3:</b>", base), P("i want this to be put onto a PDF that handles the assignment asks", mono),
      P("Attached brief (summarized)", h2),
      P("Choose one country whose economy you would like to monitor. Use ChatGPT Codex, Claude Code, or another AI "
        "coding agent to build a dashboard that helps answer your question and updates automatically as new data "
        "become available. (1) Select and present 4-8 relevant indicators from reliable primary sources; for each "
        "chart, report units, frequency, source and latest observation date; specify exchange rate quotation "
        "conventions and explain transformations; choose a sample period with enough context. (2) Configure the "
        "dashboard to retrieve data and update on a regular schedule; display the last successful refresh "
        "separately from the latest observation date; check at least one observation from each series against "
        "its original source; demonstrate a successful refresh. (3) Submit the dashboard, the prompt and evidence "
        "of verification.", small),
      P("Design choices the agent proposed and I accepted", h2)]
S += bullets([
    "The question (stagflation risk and release surprises) and the eight indicators.",
    "Eurostat and ECB APIs as the primary channels, with ISTAT press releases as the original-source check.",
    "A January 2010 start, to include the sovereign crisis, COVID and both inflation episodes.",
    "A forecasting layer (GDP nowcast plus ARIMA) that is refit on every refresh and scored against "
    "no-change, so that 'new data in, updated outlook out' happens automatically.",
    "GitHub Actions twice each weekday, timed to Eurostat's and the ECB's release schedules."])
S += [P("Evidence of verification", h2),
      P("Section 2 of this document: the automated 16/16 cross-check, the press-release check, the refresh log and "
        "the GitHub Actions screenshots. The same material is in the repository as VERIFICATION.md, "
        "data/verification.json, data/refresh_log.csv and evidence/.")]

doc = SimpleDocTemplate("/home/claude/Italy_Macro_Dashboard_Assignment.pdf", pagesize=letter,
                        leftMargin=0.75 * inch, rightMargin=0.75 * inch, topMargin=0.7 * inch, bottomMargin=0.8 * inch,
                        title="Monitoring Italy's Economy - Dashboard Assignment", author="Dominic Sarro")
doc.build(S, onFirstPage=footer, onLaterPages=footer)
print("built")
