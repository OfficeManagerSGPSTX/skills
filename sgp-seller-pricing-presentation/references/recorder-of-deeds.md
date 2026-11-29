# USVI Recorder of Deeds: the deed check

Site: https://countyfusion6.kofiletech.us/countyweb/loginDisplay.action?countyname=USVI
(CountyFusion by Kofile. One site for both districts: St. Croix, and St. Thomas / St. John.)
Tested November 2026 with the guest login.

## Access: guest login only
- Click **Login as Guest** (no password). Never use or ask for the office subscriber login.
- A disclaimer follows. Read it, then **Accept**. In short: everything online is for reference only,
  is not the official record, and indexes before 1999 may be incomplete or wrong. The deed check
  is a heads-up for pricing, never a title search or a clearance.
- Guests get the full index AND readable images of recorded documents (watermarked
  "UNOFFICIAL COPY"). That is enough for the deed check.
- Agents run it in their own browser through Claude in Chrome. If code execution can reach the
  site, `scripts/deeds.py` does the same searches headless.

## Searching
Menu: **Search Public Records**. Left column "Search Types":
- **Names**: one owner name, LAST FIRST (for example `BOTHNER`). Set Island. Finds every document
  with that party, including mortgages and, if any, liens and judgments.
- **Condo / Estate**: Island, Estate, Plot (also Parcel, Qtr Condo, Unit, Building).
  - **Estate must be picked from the site's own list**, spelled its way. Examples: `NORTH GRAPETREE BAY`
    (not "North Grapetree"), `SOUTH GRAPETREE BAY`, `NORTH SLOB`, `SOUTH SLOB`, `TEAGUE BAY`. Type part
    of the name and choose from the drop-down.
  - **Plots use dashes**: `2-HC`, `2-C`, `13`, `16,17`. The site adds a wildcard, so `2-H` finds 2-HA,
    2-HB, 2-HC and so on. Search the plot family (`2-H`), not just the one plot.
  - St. Thomas: plot data now lives in the **Parcel** field.
- Leave Document Types on "All". Results show Document #, Name (party 1), Other Name (party 2),
  Doc Type, Recorded date, Estate, Qtr, Plot, Island.
- Click a Document # to open it: "Document Info" (index entry and legal description) and the page
  images on the right (page arrows at the top of the viewer).

## The index is incomplete: read the deed
The index can list fewer plots than the deed conveys. Example (Bothner, Doc 2015004070): the index
showed plots 2-HB and 2-HC only; the deed itself conveys 2-HB (0.500 ac), 2-HC (1.193 ac), 2-HE
(0.550 ac) and road plot 2-HF (0.172 ac). Always open the latest deed and read its legal description.

## What to take from the latest deed (the vesting deed)
- Document number and recorded date
- Grantees exactly as written (the current owners) and how they hold title (husband and wife /
  tenants by the entirety, joint tenants, trustees, an LLC). Everyone named signs the listing.
- Every plot with its acreage, the estate, the quarter, and the OLG drawing number
- Road plots, rights of way or access easements named in the deed
- The "subject to" clause: easements, covenants and restrictions it names

## What the deed check does NOT cover
Liens, judgments, lis pendens, unreleased mortgages beyond noting the obvious, HOA documents and
unpaid property tax are the full records check at listing time, not the pricing deck. If a name
search happens to show a lien, judgment or lis pendens, tell the agent in chat; never put it in
the deck.
