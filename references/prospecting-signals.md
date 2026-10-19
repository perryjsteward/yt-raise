# Prospecting signals

How to tell that a startup is about to raise and would hire an advisor to do it, where to look for
the evidence, and how to score a prospect against the practice's ICP. Used by `/prospect`,
`/research-prospect` and `/qualify`.

A signal here is **evidence with a date and a source**. "They're probably raising" is not a signal;
"Series A closed March 2025 (TechCrunch, 12 Mar 2025), 19 months ago" is.

## The signals

| # | Signal | What it suggests | Where to look | Weight |
| --- | --- | --- | --- | --- |
| 1 | **Last round 18–24 months ago** | Most companies raise every 18–24 months; they are inside the window now or will be within two quarters | Press release, Crunchbase/Dealroom page, investor portfolio pages, Companies House share allotments (UK, form SH01) | High |
| 2 | **Runway math** | Last round size ÷ estimated monthly burn (headcount × a loaded cost the user states) leaves under ~9 months | Last round size (signal 1) and headcount (LinkedIn company page, team page). Only with both numbers sourced; otherwise skip | High, only when both inputs are sourced |
| 3 | **Founder posting about the raise** | "Getting ready for our Series A", "talking to investors", asking for intros | Founders' LinkedIn and X posts, podcast appearances, newsletters | High |
| 4 | **Hiring a CFO or finance lead** | Companies hire finance leadership before a priced round, or to run diligence | Careers page, LinkedIn jobs, job boards | High |
| 5 | **Accelerator demo day** | A cohort about to pitch, or one that pitched in the last 3 months with no announced round | Accelerator cohort pages and demo-day announcements (Y Combinator, Techstars, Entrepreneur First, Seedcamp, sector accelerators) | Medium–high |
| 6 | **Revenue or customer milestone announced** | "Passed £1m ARR", a named enterprise customer, a big pilot: the traction story for the next round | Company blog, press, founder posts | Medium |
| 7 | **New senior hires** | A new COO, CRO, VP Sales: spending ahead of a raise, or building the team investors will diligence | LinkedIn "new position" posts, team page changes | Medium |
| 8 | **A direct competitor just raised** | Investors are pricing the category now; the company is under pressure to match | Funding news for the sector; Yellowtail signals tagged to the sector | Medium |
| 9 | **Bridge or extension** | A small extension or convertible since the last priced round usually precedes the real one | Press, Companies House filings, investor posts | Medium |
| 10 | **Fit for an advisor** | First-time founders, no in-house finance, no advisor or bank named on prior rounds, a round in the ICP's size band | Founder backgrounds, prior round announcements ("advised by …") | Gate, not a score |

**Counter-signals** (lower the score, and say why): a round announced in the last 9 months; an
advisor or bank already named on the current process; layoffs or a pivot (a different raise, often
not one an advisor is hired for); acquired or acquisition rumoured; a founder publicly saying they
are not raising.

## Finding them

Work from the ICP outward, never from a list of famous startups.

1. **The CRM first.** `crm/prospects.csv` in the practice folder (`practice-folder.md`) holds the
   startups the practice already has: don't re-propose them (match on website domain or name). A
   row's `round` and its `startups/<slug>/notes.md` may date their last round, which answers signal 1:
   keep those 15–27 months old as candidates to refresh. With Yellowtail connected,
   `search_signals` with the ICP's tag ids and a 90-day `from` date finds investors leading rounds in
   the ICP's stage and sector; their recent portfolio companies are prospects one round on.
2. **Funding news for the window.** Search for rounds in the ICP's stage, sector and geography
   that closed 15–27 months ago ("seed round" + sector + country + month/year). Each hit is a
   candidate for signal 1.
3. **Accelerator cohorts** in the ICP's sectors: the last two cohorts' company lists.
4. **Hiring.** Searches for "finance lead" / "CFO" / "head of finance" roles at startups in the
   sector and geography.
5. **Founder voice.** Searches for founders in the sector posting about fundraising in the last 60
   days.
6. For each candidate, confirm the basics (website, HQ country, what they do) before scoring. A
   candidate you can't identify precisely (two companies with the name, no website) is dropped or
   asked about, never guessed.

Enrichment connectors (Hunter, Apollo, Clay, Crunchbase), when connected, are a source like any
other: name them on the card. Hunter / Apollo / Clay are also step 2 of every founder's email search
(house rules §5). Paywalled pages you couldn't read are not sources.

## Scoring

Score each candidate out of 100 in two parts. Show both parts and every point's reason on the card.

**ICP fit (0–50).** Only the ICP fields the Yellowtail Raise profile fills in; each field present gets an
equal share of 50. A field scores full when the evidence matches, zero when it doesn't, and is
**unknown** (no points, listed) when there's no source. Deal-breakers or "must have" failures
disqualify regardless of score: list the candidate under **Not proposed** with the reason.

**Sector** is matched on industry tags, which cover every sector (not just climate): read the tree
with `list_tags { kind: "industry" }` and map the startup to the most specific tag that fits (an
agritech robot company is Farm robotics, under Food & agriculture). It matches an ICP sector that
is the same tag or the group above it. A sector the tree lacks is proposed as a new industry tag
under its group (house rules §12), not scored against a vaguer one.

**Timing (0–50).** From the signals above: High = 20, Medium–high = 15, Medium = 10, capped at 50.
Signals older than 6 months count half; counter-signals subtract their reason's weight. Signal 2
counts only with both inputs sourced.

**Bands.** 75+ **hot** (propose first), 55–74 **warm**, 40–54 **watch** (worth a list, not
outreach yet), under 40 not proposed. Where the profile names "signals we weight most", break ties
with those.

Never round a guess into a score. A candidate with three unknown ICP fields is shown with them
unknown, and its score says so: `58 (3 ICP fields unknown)`.
