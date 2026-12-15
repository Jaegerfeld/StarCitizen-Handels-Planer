# StarCitizen Trade Planner

*Deutsche Fassung: [README.de.md](README.de.md)*

A standalone HTML tool (works offline) for commodity trading in Star Citizen: **top trade routes**, a **trade overview of every commodity** with all buy and sell locations, views **by sell and buy location** and a **cargo calculator** – same layout and handling as the [Blueprint Planner](https://github.com/Jaegerfeld/StarCitizen-Bauplan-Planer) and [Wikelo Planner](https://github.com/Jaegerfeld/StarCitizen-Wikelo-Planer).

**🌐 Online version:** in the SC Cockpit: https://jaegerfeld.github.io/sc-cockpit/#/fracht/handel · single page: https://jaegerfeld.github.io/StarCitizen-Handels-Planer/app.html

## Features

- **Routes:** three tables – legal bulk routes (buy stock ≥ 100 SCU), highest margins overall, illegal routes – with buy/sell place, prices, margin per SCU and, for the chosen cargo size, **outlay and profit per load**. Warns when the stock at the buy place is smaller than your cargo.
- **All commodities:** every commodity with best buy place (cheapest with stock), best sell place, margin, stock; search, filters (type, legality, system), sortable columns; click a row to see **all** buy and sell places with price, stock, container sizes and date.
- **By sell location / by buy location:** per place, what sells there at a profit or what loads there with a good margin (plan multi-commodity cargo).
- **Cargo ledger:** keep track of which commodity in which containers (1–32 SCU) sits at which station or on which of your ships. Ships with cargo space and overload (+1/3, switchable), places with a freight elevator, move by drag & drop or click, journal with undo, search across all places, cargo value with optional buy price and best sell place, repacking into other container sizes. Saved in the browser and optionally in a file of your choice (e.g. USB stick or shared folder, Chrome/Edge), export as JSON (re-importable) and XLSX.
- **Sessions:** reads the game logs (`StarCitizen\LIVE` or `PTU`) in the browser and shows per session how it ended (normal/crashed), the last server/shard with region, the last place and the last ship – after a crash you see where you were. The logs never leave your computer.
- **Game.log:** shows the content of the game logs: search, filter by errors and category, follow live.
- **Reputation:** from the same logs, estimates the reputation per organisation as a bar to the next rank: align once with the mobiGlas (rank + bar in %), then the tab adds the completed missions with their reputation value from the game data and a factor learned per organisation. Shared missions as a range. Aligning also works with a screenshot of the mobiGlas “Reputation” page: the page measures the bars itself – or with many screenshots at once (“Align from screenshots …”, files or a whole folder): the page reads the organisation from the heading (text recognition, tesseract.js loaded on first use), keeps the newest image per organisation and shows a list to check before applying. Since 1.59.0 the unfolded card names the fastest way to the next rank: up to three unlocked missions with the most reputation and the rough number of completions needed. Per organisation, an overview lists all known missions by the rank that unlocks them; mission texts can be switched on (read from the language file in the loaded game folder). Organisations are grouped by the guilds of Alpha 5.0; those not aligned yet can be hidden. “To the phone …” transfers rank and bar to the phone by QR code (view only there); the cargo ledger can be taken over to the phone the same way. Since 1.56.0 the reputation table (`ruf_tabelle.json`) comes from the game data itself: `py werkzeuge/spieldaten/ruf_bauen.py --p4k "<…\StarCitizen\LIVE\Data.p4k>"` reads organisation, reputation amount, minimum rank and title of every contract from `Data.p4k` (rebuild and commit on each patch). Completed missions are matched exactly by the contract id in Game.log. Since 1.57.0 the rank ladders are checked against the game data as well, and reputation is counted per ladder. Since 1.58.0 a second ladder of an organisation (Covalex: “Standing”, further down on the mobiGlas page) has a bar and an alignment of its own; batch alignment recognises the ladder from the heading above the tiles. The German rank names still come from `python ruf_daten.py <path to global.ini>` (annotations of the German community translation).
- **Cargo calculator:** Cutlass Black (46), Freelancer (66), Mercury Star Runner (114) or a custom SCU value.
- Bilingual (DE/EN), light/dark, choices persisted in the browser.
- **Daily data:** the online version is rebuilt every day (GitHub Actions, 05:00 UTC). The button "Load latest build (GitHub)" fetches that build's `data.json` from GitHub Pages – also from an offline copy – instead of hitting star-head directly. Right-click resets to the built-in data.
- **Downloads** (online version): `SC_Waren_Handelsuebersicht.xlsx`, `SC_Waren_Top_Handelsrouten.md`, `data.json`.

## Usage

- **Just use it:** open the online version above, or double-click `SC_Handels_Planer.html` (works fully offline).
- **Rebuild with fresh data:** run `Handels_Planer_aktualisieren.bat` (Windows) / `.sh` (Linux) / `.command` (macOS), or:

  ```bash
  python handels_planer_bauen.py          # HTML + data.json + routes Markdown
  python handels_planer_bauen.py --xlsx   # plus the Excel file (needs openpyxl)
  python handels_planer_bauen.py --cache  # raw data from handel_cache.json (for development, spares star-head)
  ```

  This pulls commodities, shops and prices from star-head.de (about 280 requests, 10–30 s) and bakes them into `SC_Handels_Planer.html`. Only the Python standard library is required; `openpyxl` only for `--xlsx`.

## Own data from terminal screenshots

Prices you read off a trade terminal yourself come in through the [SC Screenshot Evaluator](https://github.com/Jaegerfeld/StarCitizen-Screenshot-Auswerter): put its reviewed `auswertung.json` into the folder `eigene_daten/` and rebuild. Same shop + commodity + side replaces the star-head row, new ones are added, rows still marked "to check" stay out. Such rows are tagged "own data" in the commodity detail table. Alternatively `python handels_planer_bauen.py --eigene <file|folder>`. The folder stays local (gitignored); the online version holds star-head data only.

## How it works

- `handel_core.py` – the **single** place holding the business logic: fetching (`fetch_all`), best buy (cheapest place with stock > 0, else cheapest) and best sell (highest-paying place), margin, route selection (`select_routes`), per-location views, routes guide as Markdown.
- `handel_xlsx.py` – the Excel workbook from the same data.
- `handels_planer_bauen.py` – builds the app; every evaluation comes from `handel_core`, the app only renders.
- Data is **community-maintained** (star-head.de) and may be days old ("as of" per price row). Margin/SCU excludes fuel, time and risk. Verify in game before buying.

## Sources

- Commodities, shops, prices: **star-head.de** (API `commodity`, `shop`, `shopitem/price`, `celestialobject`, `location`)
- Cargo ledger (places with a freight elevator, commodities, ships with cargo space): **UEX** (API 2.0 `terminals`, `commodities`, `vehicles`)
- Stock value (shop prices of items): **Star Citizen Wiki API** (`items`, with the UEX offers)
- Reputation, commodity IDs, item catalogue: **Star Citizen game data** (`Data.p4k` → `Game2.dcb`, `global.ini`; numbers, IDs, names and the English mission texts)
- German rank names and organisation → ladder: the **German community translation** of `global.ini` (SC-Deutsch), ladders supplemented by **sc-market.space**
- Run-time libraries: **tesseract.js** (OCR in the reputation check) and **qrcode-generator** (phone QR) from jsDelivr, fonts from Google Fonts
- Everything with its terms: [QUELLEN.md](QUELLEN.md)

## License

BSD-3-Clause, see `LICENSE`. This site is not endorsed by or affiliated with the Cloud Imperium or Roberts Space Industries group of companies. All game content and materials are copyright Cloud Imperium Rights LLC and Cloud Imperium Rights Ltd. Star Citizen®, Squadron 42®, Roberts Space Industries®, and Cloud Imperium® are registered trademarks of Cloud Imperium Rights LLC. All rights reserved.
