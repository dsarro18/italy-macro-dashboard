# Prompt used to produce the dashboard

Tool: Claude (Anthropic) as an AI coding agent, working in a Linux workspace with shell, Python and web access.

## Initial instruction

> Pretend I am an economist studying Italy's economy (I am a dual citizen).
> What can I do to build the dashboard as described? We need to ensure that when new data is released
> our model can predict and determine future outcomes. Let's build the above.

The assignment brief was attached as an image:

> Choose one country whose economy you would like to monitor. Use an AI coding agent to build a dashboard
> that helps answer your question and updates automatically as new data become available.
> 1. Choose 4–8 relevant indicators from reliable primary sources (central banks, national statistical
>    agencies, international organizations). For each chart, report the units, data frequency, source and
>    latest observation date. Specify exchange rate quotation conventions and explain any transformations.
>    Choose a sample period that gives enough context.
> 2. Configure the dashboard to retrieve data and update its charts on a regular schedule. Display the date
>    and time of the last successful refresh separately from the latest observation date. Check at least one
>    observation from each series against its original source. Demonstrate a successful refresh.
> 3. Submit the dashboard, the prompt, and evidence of verification.

## Design decisions the agent made (and I accepted)

- **Question:** Is Italy heading into stagflation, and do new releases surprise a simple statistical baseline?
- **Indicators (8):** real GDP growth, HICP inflation, unemployment, industrial production, EC economic
  sentiment, BTP–Bund 10-year spread, EUR/USD, government debt/GDP.
- **Sources:** Eurostat and ECB APIs only (ISTAT, Banca d'Italia and the European Commission produce
  the data; Eurostat and the ECB redistribute it unchanged). ISTAT's own API timed out from the build
  environment, so ISTAT series are taken from Eurostat's copy and checked against ISTAT press releases.
- **Sample:** January 2010 to latest, covering the 2011–12 sovereign debt crisis, COVID and the 2022 and 2026
  inflation episodes.
- **Forecasting layer:** a GDP nowcast (bridge regression on the sentiment indicator) and ARIMA models for
  inflation, unemployment and the spread. All are refit on every refresh, backtested against a naive
  "no change" forecast, and each new release is scored as a surprise against the prior forecast.
- **Automation:** GitHub Actions runs `refresh.py` and `verify.py` twice each weekday and commits the
  rebuilt `docs/index.html`, served by GitHub Pages.
