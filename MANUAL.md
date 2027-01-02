# SC Trade Planner – Manual

## Quick guide

The Trade Planner shows you which commodity to buy where and where to sell it at a profit. It also keeps a ledger of your cargo, shows where you were after a crash, and estimates your reputation per organisation.

### The tabs

- **Routes:** three lists – Top legal bulk routes (buy stock of 100 SCU or more), Highest margins overall and Illegal routes. With a cargo size chosen you see the outlay and profit per load.
- **Places as links** (from 1.54.0): in routes, “All commodities” (also in the opened buy and sell places) and the location lists, a place is underlined when the cargo ledger knows it. A click opens it in the ledger; in the player cockpit under Cargo → Ledger. Places the ledger does not list stay plain text.
- **All commodities:** every commodity with best buy, best sell and margin. Click a row to see all buy and sell places with price, stock and date.
- **By sell location** and **By buy location:** per place, what you can sell or load there at a profit.
- **Cargo ledger:** which commodity sits in which containers at which station or on which of your ships, with its value.
- **Sessions:** reads the game logs and shows per session the server (shard), last place, last ship and whether the game crashed.
  **Places on Nyx I:** since 1.89.0 the 36 bases with a freight elevator on Nyx I are in the cargo ledger from the game data (“from the game data”). If a patch brings new bases the page does not know yet and you open a freight elevator there, the tab adds the place after reading the log (“from the Game.log”, since 1.88.0).
- **Game.log:** shows the content of the game logs: search, filter by errors and category, follow live. **🎥 Streamer mode** hides server and names here and in the sessions.
- **Reputation:** estimates your reputation per organisation as a bar to the next rank, after aligning it with your mobiGlas.

### Frequent actions

- Click a column header to sort the table; a second click reverses the order.
- If nothing matches the filters, **Reset filters** clears them.
- **DE | EN** switches the language, **Light / Dark** the colour scheme. Until you choose one, the page follows your browser's language.
- **What’s new?** shows the changes of the latest versions.
- In the cargo ledger, **Undo** (or Ctrl+Z) reverts the last change.

### Where the data comes from

- Prices, stock and places come from [star-head.de](https://star-head.de). They are maintained by the community and may be days old (column "As of"). Check prices in game before buying.
- Margin/SCU excludes fuel, time and risk.
- The online version is rebuilt every day. **Load latest build (GitHub)** fetches that build, also from an offline copy. Right-click the button to go back to the built-in data.
- The places, commodities and ships in the cargo ledger come from UEX. A **(UEX: …)** next to the cargo means UEX differs from the game data; the ledger uses the game value, which FleetYards confirms as well.

### What stays in the browser

- Ledger, alignments, favourites, chosen ship, language and colour scheme are stored only in your browser (localStorage). None of it goes to a server.
- The page reads game logs and screenshots only in the browser. They do not leave your computer.
- A locally opened copy (`SC_Handels_Planer.html`) has its own storage, separate from the online version. What you entered online does not show up there.
- The page also works offline. Only the QR code under **To the phone …**, the text recognition under **Align from screenshots …** and **Load latest build (GitHub)** need the internet.

## Tutorial: Plan a route

Goal: you find a profitable route for your ship and know what a full load costs and earns.

1. Open the **Routes** tab.
2. Under **Cargo**, pick your ship in **Ship** (Cutlass Black, Freelancer or Mercury Star Runner). For another ship, type its SCU into the **SCU** field; the selection then switches to "custom".
3. If needed, narrow **Buy in system** and **Sell in system**, e.g. to the system you are in.
4. Read the list **Top legal bulk routes**. Here the commodity is in stock in quantity at the buy place.
5. Compare the columns **Outlay/load** (the aUEC you need) and **Profit/load** (what is left before costs).
6. If a ⚠ with an SCU number appears next to the profit, the stock at the buy place is smaller than your cargo hold. You will not get a full load there.
7. For a specific commodity or place, type it into **Search (commodity/place)**, e.g. "Gold" or "Levski".
8. For all alternatives, switch to **All commodities**, search the commodity and click its row. Buy places are on the left (cheapest first), sell places on the right (highest first).
9. Check the **As of** column. If the price is old, check it at the terminal in game before you buy.

### Tips

- **Highest margins overall** also contains commodities that only come in tiny amounts. Watch the stock.
- **Illegal routes** only work at hidden terminals. A scan means you lose the cargo and get a CrimeStat.
- For a return load, open **By buy location** and choose your destination under **Buy location**. You then see what you can load there at a profit.
- The browser remembers your chosen ship and SCU.

## Tutorial: Track cargo

Goal: you add your cargo ship, book in the commodity you bought and move it to a station.

1. Open the **Cargo ledger** tab.
2. On the left under **My ships**, click **+ Add ship**.
3. Type the name in **Ship type** and pick it from the list. The list only contains ships with cargo space. You can give it a name under **Own name (optional)**. The ship belongs to your shared fleet: online it also appears with the same name in the **Components** tab of the Ship Purchase Planner, and ships from there (with cargo space) appear here.
4. To track cargo outside the cargo grid, tick **Allow overload (cargo outside the cargo grid)**. The field **Overload up to (% above cargo space)** is set to 33. Then click **Add**.
5. The new ship is selected. In the middle, click **+ Book cargo in**.
6. Choose the **Commodity** from the list, the **Container size** and the **Count**. The buttons **+1**, **+5**, **+10** and **+50** beside the count raise it by click; the count starts at 0. While you hold **Alt**, the buttons subtract (−1, −5, −10, −50; from 1.96.0). You can enter the **Buy price per SCU**; the ledger then estimates your profit. Click **Book in**.
7. The cargo appears as a post (e.g. "32 SCU × 4") with its value and best sell place. The ship's fill bar shows how full it is.
8. To move it, drag the post onto a place on the right under **Places** or onto another ship. Or click the post and choose the target in **To**.
9. Enter the amount in the dialog, as **Containers** or in **SCU**, and click **Move**. Remove sold cargo with **Book out**.
10. If your ship takes other container sizes, use **Repack …** in the same dialog, choose the **New container size** and click **Repack**.
11. Unfold the **Journal** at the bottom. Every entry is listed there with its time.
12. At the bottom of the middle column is the **Notes** field. It belongs to the selected place or ship, for example "buy here: 2 × cooler". With nothing selected you write **General notes**. The text is saved as you type; places and ships with a note carry the mark "📝 note" in the lists, and the filter **with cargo or a note only** includes them. The notes are also part of the exports and the storage file.
13. In the [SC Cockpit](https://jaegerfeld.github.io/sc-cockpit/) the same ledger runs in the **Cargo** area. There it also shows the **reminders** at their place, for example purchase reminders from the component planner. If the ledger is open in two tabs, each takes over the other's state as soon as that one saves.

### Tips

- **Find a commodity in the ledger** shows everywhere a commodity sits. Click a result to open that place.
- **Inventory** (switch above the ledger, “Items” up to 1.47.0) is the book for everything that is not container cargo: weapons, armour, food and medicine, tools, ship components, paints, resources with a quality, medals and scrip. As with cargo, pick a ship on the left or a place on the right and enter item and count in the middle. While typing, the **catalogue from the game** suggests matching items (about 7,800, read from the game data for each patch), with group, size and grade. Ship components and weapons show type, size, class and grade in the list (from 1.93.0), e.g. “Power Plant · S2 · Military · grade B”. Spaces and hyphens do not matter. For resources you pick the **quality band** (0–399 … 999–1000); otherwise quality is free text. Any other name works too, for example for medals that are not in the catalogue. Older entries are matched to the catalogue where the name fits uniquely. The whole list and every place show the **stock value** (from 1.53.0): own purchase price from the log, else the cheapest shop price, for resources the best sell price per SCU; entries without a price are listed apart. Paints and other real-money items without an in-game price appear as “real money, no in-game value” and are not part of the sum. Above the list you filter by **kind** (from 1.83.0), with the same kinds as in the selection of what is taken over from the log. Choose a kind and its **sub-kinds** appear below, for example cooler or shield. You can choose several at once; the list then shows everything that belongs to any of them. There are also “Wikelo” and “Not in the catalogue”; **All** clears the choice. The search finds an item at all places, **Group by** orders the list by item or by place. A click on a place opens it in the cargo view. **Sorting** (from 1.64.0): click the column headers item or place, quality or count; a second click reverses the order, and the page remembers the choice. **Quality from …** shows only entries from a quality band on, for example to see what is good enough for a blueprint. The view of a single place or ship also has search, kind and quality filters; search and filters apply to both views alike.
- **Crafted ship parts** (from 1.82.0): a crafted part has other values than a bought one. Click **🛠 Crafted** in its row and type the green numbers the game shows at the bottom of the part, for example Integrity 159.80 and Max. Shield Strength 2259.56. Leave empty what is not listed there. Below it you see at once which material quality that gives. If the part lies in a stack, the count you enter is taken off as its own entry. **Enter the quality per material slot instead** takes it directly. Where two slots raise the same values, the game only shows their joint effect; the page then assumes the same quality for both, and the part's values are still right. When you take such a piece out of the storage, it stays listed as **fitted or carried** and no longer counts towards the stock value; remove sold or lost pieces by hand. **Fitted in** shows the ship you assigned it to in the component planner. Verified in the game so far: integrity and shield strength of one shield; how the other values are displayed is derived from the game data.
- **Getting large parts into the inventory:** If a part fits no backpack but does fit an 8 SCU container, put it in there and drag it from there **one by one** into the station storage. The log matching recognises that; “take all” in the game it does not. Only what is too large even for that (e.g. VariPuck S3, some ship components from S2) you enter by hand with **Item**, **Count** and the place. Storing with the freight elevator alone does not name the item in the log.
- **Inventory from the game log** (from 1.49.0): with the log matching turned on (the same switch as for cargo), the inventory shows at the top what the “Sessions” tab recognised in the log: 🛒 **buys** at shops (with price, at the place of the session), ⬇ **storing** and ⬆ **taking out** at the storage terminal, and ⬆ **taking out via the freight elevator**. The game names a station storage only by a number. The page assigns it to the place of your session (from 1.52.0 without asking; each place has exactly one number). Only when the place is unknown do you pick the station and click “Remember”. If an item taken out is not in the inventory, the page asks whether it was there before. “Take over”, “Take over all” or “take over automatically” puts the movement into the inventory, “Drop” hides it. Whole stacks count with their amount when you move one item on its own; when you move several at once, each counts once. For a **buy**, the inventory asks where it went: **Into storage** or **Carried** (backpack, chest or leg armour). You choose that at the kiosk; the log does not say. Carried items count once you store them. When **taking out via the freight elevator** the game logs only the number of stacks. If you then pick the items up from the elevator, the page recognises them with name and count; otherwise you pick for each stack from that storage’s stock what it was and how many pieces, or “not in the inventory”. **SCU boxes:** the page remembers what you put into a box. When you open the box at a storage terminal, it offers the content for that storage; when you take the box out via the freight elevator, you pick it among the stacks. Movements of the last 24 hours before turning matching on or before the update count. **Not recognised** is **storing via the freight elevator**: for that the game logs only a count, no items.
- **What is watched** (from 1.61.0): below “Recognised in the log” the page says what is watched and how many events are hidden. **Change selection** sets which items go from the log into the inventory: **Everything**, **Important only** (without food & drink, medicine, magazines, grenades, hacking chips and fuses; the default, like the former switch “important only”) or an **own choice** by 19 kinds. Each kind opens up into its sub-kinds, e.g. weapon attachments on but magazines off. **Always watch Wikelo items** adds everything that is part of a Wikelo recipe, even if its kind is off (e.g. ship components and Wikelo only). What is not watched is neither offered nor taken over automatically; it stays stored, though, and shows up again when you turn its kind on later. Access cards, comp-boards, data drives and scrips (in the catalogue from 1.66.0) are sub-kinds of their own under “Other”; “Important only” keeps them. Items the catalogue does not know count as watched, so nothing disappears. A buy with watched and unwatched items takes only the watched part into the inventory; the rest is shown greyed out as “not watched”. **Taking out** is always offered as long as the item is in the inventory there, so the stock stays right. You can add anything by hand. The blueprint and Wikelo planners only see what is in the inventory. Every change can be undone.
- Warnings (hold full, container too big, illegal, decays) never block you. They only point things out.
- The **commodity's name** (dotted underline) and **all sell places ↗** jump to **All commodities**: searched for this commodity, its row opened with all buy and sell places. Commodities without trade prices (e.g. raw materials no terminal trades) have no link.
- Back up your ledger with **Export JSON** and read it back with **Import JSON**. **Export XLSX** creates an Excel file.
- In Chrome and Edge, **Storage …** also keeps the ledger in a file, e.g. on a USB stick.
- **Zero point in the inventory:** in the “Recognised in the log” box, **⏱ Set zero point …** sets a point in time (default now); older log events are no longer offered, without dropping each one. **Take back zero point** brings them back. When turning on, **Turn on from now** skips the last 24 hours right away.
- **Emptying a ship or a place** (from 1.95.0): on the selected ship, **🗑 Empty the hold …**, on the selected place **🗑 Empty the storage …** books out all cargo there; a dialog asks first. The bin **🗑** on the right of a commodity books out only that commodity, without asking. You can undo while the page stays open. Meant for tidying when the log missed a sale or a change of ship.
- **🗑 Cargo: delete all …** or **🗑 Inventory: delete all …** (depending on the mode) empties all cargo or the whole inventory. A dialog asks first. You can undo while the page stays open; back up with **Export JSON** first.
- **☆ Add to favourites** puts a place right after the home base in all place lists.
- **🚀 Ships here** at the selected place: **Park a ship here** remembers where a ship stands (any ship of the fleet); for cargo ships this also works in their own view under **Parked at**.
- **🏠 Set as home base** at the selected place puts that place first in all place lists and target choices. **Unset home base** takes it back.
- **To the phone …** shows a QR code. The phone takes over your ships, cargo and items as its ledger.

### Take buys and sales over from the game

Short and with a diagram: [guide “Telemetry & cargo ledger”](https://jaegerfeld.github.io/sc-guides/SC_Telemetrie_Fracht_Logbuch_Guide.html?lang=en).

1. In the **Sessions** tab, load the Star Citizen log folder once.
2. In the **Cargo ledger**, click **Turn on** in the line at the top. From now on your buys and sales count; older ones stay out.
3. After trading, read the log folder again in the **Sessions** tab (**⟳ Read again**).
4. The ledger shows **📒 Recognised in the log** with every buy and sale: commodity, amount, place, containers and price. Click **Take over all** or **Take over** per line. Remove what does not fit with **Drop**.
5. If something is missing, the line says "⚠ Please choose" and shows the field for it: commodity, place, containers ("3 × 8, 1 × 4", only with "ask for container sizes") or, for a trade straight at the ship, whether the goods went onto a ship or came from one. The log names the commodity only by an id. If the price at this place matches exactly one commodity, the row says "💡 Commodity recognised from the price" with it preselected: check it and take the row over on its own. Every takeover remembers the commodity for its id, so next time the ledger knows it. **copy remembered commodity ids** gives the entries for the table `waren_kennnummern.json` that every build brings along.
6. Bought goods are then at the place, in the station's inventory. Move them onto your ship as usual by drag or click.
7. With **take over automatically**, the ledger books everything that needs no answer as soon as the log is read. Undo with Ctrl+Z or the button at the top.
8. **Container sizes** (from 1.55.0): if the log does not name the containers of a buy, the ledger puts the amount into the largest containers the place takes and adds “containers estimated”. Usually only the amount in SCU matters. If you need the real sizes, turn on **ask for container sizes**: the ledger then asks, and the row waits for your answer.

## Tutorial: Align reputation

Goal: you see per organisation how far you are from the next rank.

1. Open the **Reputation** tab and click **Load log folder …**. Choose the folder `…\Roberts Space Industries\StarCitizen\LIVE` (or `PTU`).
2. In game, take a screenshot (**Print** key) of the mobiGlas "Reputation" page, one per organisation. A dark background works best, because the mobiGlas is translucent.
3. Click **Align from screenshots …**. Pick the images with **Choose screenshots …** or the whole folder with **Choose folder …** (`StarCitizen\LIVE\screenshots`). You can also drop the images into the dialog.
4. The first time, the page loads the text recognition (a few MB). It then finds the organisation, rank and bar in each image.
5. Check the list. Per row you can untick it or change the organisation. Per organisation the newest image counts.
6. Click the button at the bottom, e.g. **Apply 5 alignments**. The organisations now appear as cards with rank and bar.
7. For a single organisation, click the upper half of its card or ▾. Organisations without an alignment are listed by name under "Not aligned"; a click unfolds the card. Then click **Align with the mobiGlas …**.
8. Let **Read screenshot …** fill in the fields, or enter them yourself: **Rank (highlighted tile)** is your current rank, **Bar of this tile in %** the way to the next rank. Check **Time of the look** and click **Apply**.
9. From the alignment on, the tab adds every mission you complete afterwards from the logs. Load the log folder again after playing.
10. Unfolded, the card shows under **Fastest way to …** up to three unlocked missions with the most reputation per mission and roughly how many completions the next rank takes (“≈ 5×”). It counts with the lowest value and the card's factor; missions you have flown already say “flown n× already”. The tool does not know how long a mission takes. Below, **Missions by rank** shows which missions are unlocked and what comes next.

### Tips

- Align an organisation a second time later. The tab then learns how much reputation a mission really gives there (factor), and the estimate gets more precise.
- Shared missions count as a range (half to full amount). Failed and abandoned missions count 0.
- Some organisations have two rank ladders one below the other in the mobiGlas, for example Covalex “Hauling” on top and “Standing” below it (scroll down the reputation page). Reputation on the second ladder does not count in the upper bar. The card shows the second ladder as a section of its own with its own bar; align it with **⇄ Align “Standing” …**, best with a screenshot of the lower section. “Align from screenshots …” recognises the ladder from the heading above the tiles, also when the game runs with a German translation (“ANSEHEN”). Foxwell Enforcement shows the ladder “Security” below “Standing”, which no contract pays into according to the game data: the card always shows it, and only an alignment gives its standing. **Missions by rank** names the ladder at the group, for example “ladder Hauling” for Ling. Names from the game (ranks, ladders, organisations, items) are always shown in the English original.
- “⚠ costs reputation with …” means: completing the contract costs reputation with that organisation (according to the game data).
- The star (☆) pins an organisation to the top under **Favourites**.
- **Cards | List** and **Order:** "next rank-up first" quickly show where the next rank is closest.
- A wrong alignment? **Remove last alignment** in the unfolded card.
- **To the phone …** sends rank and bar to your phone by QR code. There you can only view the state.

## FAQ

### Where was I before the crash?

1. Open the **Sessions** tab and click **Load log folder …**.
2. Choose the folder `…\StarCitizen\LIVE` (or `PTU`). Chrome asks "Upload files?"; the files still stay on your computer.
3. At the top you see the card **Last time**, and after a crash also **Last crash**. It shows the shard – with the name the game shows when joining, if known, and the id below –, region, server, **Last place** and **Last ship**.
4. If the last place is an underlined name, a click opens that place in the cargo ledger. **copy** copies the shard id.

### How do I look into the Game.log myself?

1. Open the **Game.log** tab. If you already loaded the log folder in the **Sessions** tab, the newest log is there at once; otherwise click **Load log folder …**.
2. Under **File** you choose the current log or a copy from `logbackups`.
3. Narrow it down: **Search** (a word or phrase, upper and lower case do not matter), **Level** (errors only) and **Category** (the name in angle brackets, with the number of lines). Next to it you see how many lines match.
4. Click a line: it appears in full below. **Show in context** clears the filters and shows the lines before and after. **Copy line** puts it on the clipboard.
5. **Follow live** fetches new lines every 3 seconds while you play. This works for the current log only, and only with a remembered folder (**Remember folder …** in the Sessions tab, Chrome and Edge).

Times are your local time; the log itself uses UTC. The log holds your player name and server addresses; keep that in mind when you pass lines on.

### What does streamer mode hide?

Click **🎥 Streamer mode** in **Sessions** or **Game.log**; the switch applies to both tabs. It replaces server address, shard, player names, PC and Windows name and ids with “hidden” or placeholders such as ‹name›. This also applies when you copy a line from the Game.log.

- **Still visible:** region, last place, ship and balance.
- **Names of other players** are recognised only where the log marks them as player names. Take a quick look before you show the Game.log on air.
- **The files stay unchanged.** Anyone who gets your `Game.log` sees everything.
- The choice applies per browser. Online, the trade planner and the cockpit share the switch.

### Why do I have to load the log folder every time?

If Star Citizen is installed under `C:\Program Files` (the default), Chrome does not allow lasting access. If it is elsewhere, **Remember folder …** links the folder for good (Chrome and Edge only). Best pick the `StarCitizen` folder (it holds `LIVE` and `SC-Cockpit`): the tab then also finds the recorder's balance file by itself and reads logs and balance again every 15 to 30 seconds, without **Read again**. The tab reads the newest 25 log files.

### How much did a session really earn me?

1. Set up the balance recorder once: in the **Sessions** tab click **⬇ Balance recorder (Windows)**, unzip the folder and run `Set_up_telemetry.bat` in it once. Then quit the RSI Launcher from its tray icon and start it again. From Star Citizen 5.0, in the game set **Options → Comms, FOIP, VR & Head Tracking** → **Game Telemetry** to **Yes** and copy the **Game Telemetry Passphrase**; the recorder asks for it at its first start. Python 3.10 or newer must be installed. Everything step by step, with settings and troubleshooting, is in [TELEMETRY.md](https://github.com/Jaegerfeld/StarCitizen-Handels-Planer/blob/main/TELEMETRY.md), also in the package.
2. Before playing, start `Record_balance.bat` from that folder and keep its window open.
3. In the **Sessions** tab, click **💰 Load balance file …** and choose `kontostand.jsonl`. The recorder window shows where it is at start, usually next to the LIVE folder in `…\StarCitizen\SC-Cockpit\`. To use another folder, run `Choose_folder.bat` from that folder. Chrome and Edge remember the file. **Moved the game?** At its next start the recorder carries the history into the new file and shows it in its window; in the tab, pick it with **Other balance file …** and the log folder with **Remember other folder …**.
4. The **Last time** card then shows a line like "Balance 10,302,000 → 10,350,221 aUEC (+48,221)". Unfold it for the larger changes with their time and ship. In the table, the **Balance** column shows the amount for each session.

The figures include everything that moved your balance: mission rewards, fuel, repairs and purchases as well as trading.

### What did a run earn, and where did the money go?

1. In the **Sessions** tab, load the balance file and the log folder (see above).
2. Before the run, click **Measure from now** in the **⏱ Measurement** box. To start at an earlier balance change instead, unfold the changes under **Last time** and click **measure from here** on that change.
3. After the run, load the log folder again and click **Stop measuring**. In the SC Cockpit you can also start and stop it in the overview, in the “Balance changes” tile; it is the same measurement.
4. The measurement lists every balance change with the new balance, then the **delta** at the end. Buys and sales at a commodity terminal are labelled, e.g. "🛒 Buy 24 SCU Taranite · Samson & Son's Salvage Center". Changes without a label were not commodity trades, e.g. insurance, fuel or a reward.

### Why do the prices differ from the game?

The prices are reported by the community and may be days old. The **As of** column shows when. Check the price at the terminal before you buy.

### Where do I find the mission texts in the Reputation tab?

Switch on **Show mission texts** and click a title in the overview of missions by rank. Since 1.77.0 the English original is built in; you need no file. Details the game only fills in with the contract are shown in square brackets, for example `[Location]`.

### How do I move my ledger to another computer?

With **Export JSON** and **Import JSON**, with **Storage …** (Chrome and Edge) through a shared file, or with **To the phone …** to your phone.
