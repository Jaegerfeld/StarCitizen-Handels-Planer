# Setting up the Stream Deck key FUND (find)

With the key **FUND** you mark a resource find on Nyx I with one press. The key first sends the recorder's find key (Ctrl+Alt+Shift+F) and then types `/showlocation` into the chat. The recorder saves the position as a **find**, and the resource map shows it.

## What you need

- Balance recorder **3.1.1 or later** with positions turned on, setting **find key** (`Capture_positions.bat`, answer `k`).
- Stream Deck software, current version (the profiles use the profile format 3.0 of today's software; older versions may not read it, then use way 2).
- Do **not** run Star Citizen as administrator, or the recorder cannot see the key.

## Way 1: import a profile (quickest)

1. Take the file for your device:

| Device | File |
|---|---|
| Stream Deck MK.2 (15 keys) | `SC_FUND_Stream_Deck_MK2.streamDeckProfile` |
| Stream Deck XL (32 keys) | `SC_FUND_Stream_Deck_XL.streamDeckProfile` |
| Stream Deck + (8 keys, 4 dials) | `SC_FUND_Stream_Deck_Plus.streamDeckProfile` |
| Stream Deck + XL | `SC_FUND_Stream_Deck_Plus_XL.streamDeckProfile` |
| Stream Deck Mini | `SC_FUND_Stream_Deck_Mini.streamDeckProfile` |
| Stream Deck Neo | `SC_FUND_Stream_Deck_Neo.streamDeckProfile` |
| Stream Deck Mobile | `SC_FUND_Stream_Deck_Mobile.streamDeckProfile` |
| Virtual Stream Deck | `SC_FUND_Stream_Deck_Virtual.streamDeckProfile` |

2. Double-click the file. The Stream Deck software asks whether to import the profile **"SC Nyx I – FUND"** → **Import**.
3. The profile has one page with the key FUND top left. To have the key in your own profile: open "SC Nyx I – FUND", copy the key with **Ctrl+C**, switch to your profile, click a free key, **Ctrl+V**. Then you can delete the profile "SC Nyx I – FUND".

## Way 2: build the key by hand (any device)

1. In the Stream Deck software drag **Multi Action** from **System** onto a free key.
2. Add these steps in this order:

| No. | Action | Setting |
|---|---|---|
| 1 | System → **Hotkey** | Ctrl+Alt+Shift+F |
| 2 | Multi Action → **Delay** | 200 ms |
| 3 | System → **Hotkey** | Enter |
| 4 | Multi Action → **Delay** | 1000 ms |
| 5 | System → **Text** | `/showlocation` (without "send Enter") |
| 6 | Multi Action → **Delay** | 300 ms |
| 7 | System → **Hotkey** | Enter |

3. Choose `FUND_Taste.png` from this folder as the icon (click the key's picture → **Select from file**).

## Try it

1. Start the recorder. The window says: `Find key: Ctrl+Alt+Shift+F, then /showlocation …`
2. In the game on Nyx I press **FUND**. The chat opens and `/showlocation` is sent.
3. The recorder window shows: `⌖ Find Nyx I <latitude>° / <longitude>° <height> m`.
4. The Nyx I resource map shows the find once you connect the file `positionen_nyx1.json` there (it sits next to `kontostand.jsonl`).

## If something does not work

- **Radial menu instead of the chat:** the recorder is not running or older than 3.1.1, so the game sees Alt+F. Update the recorder with `Update.bat` and start it.
- **The recorder says "Waypoint" instead of "Find":** positions are set to "all" or "off", or the find key is set differently. Run `Capture_positions.bat` and answer `k`.
- **The chat does not open:** make the delays a little longer (e.g. step 4 to 1500 ms).
- **Import fails:** update the Stream Deck software or use way 2.

The key uses only built-in Stream Deck actions (no plugin) and contains no data of yours.
