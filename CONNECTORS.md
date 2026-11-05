# Connectors

The skills in this plugin name connector **categories** ("email", "docs", "meeting notes"), not
products, so any connector in a category works. **Nothing is required to start**: the practice's
CRM, profile and documents are files in its folder (`references/practice-folder.md`), and
Yellowtail, where each signed client gets a project, can be connected later. Every skill works
without what is missing and says what it did not have.

This plugin expects the **`yt`** plugin installed alongside it. Its `/yt:setup` checks
what this session has connected and tells you; the connection steps below are the same for both.

## Categories

| Category | Required? | Works with | Used by |
| --- | --- | --- | --- |
| Practice folder | **Required** | A folder opened in Claude Code or the desktop app (files: `practice.md`, `crm/*.csv`, `assets.csv`, `startups/`) | every skill; `/setup` lays it out |
| Client projects | Optional until a client signs | Yellowtail (this plugin's `.mcp.json`) | `/onboard-client` (makes the client's project), the delivery skills, `/investor-snapshot` (reads the investor catalog), the desk's `/yt-admin:signal-intake` and `/yt-admin:backfill-deal-signals` |
| Email | Optional | Gmail | `/setup` (your writing voice), `/qualify --inbox`, `/prospect-outreach`, `/onboard-client` (welcome email), `/client-update`, `/create-proposal`, `/create-contract` (cover email), `/tier-prospects`, `/client-health`, `/engagement-radar`, `/competitor-brief`, `/referrals` |
| Calendar | Optional | Google Calendar | `/client-health`; through `/yt:meetings prep` and `/yt:meetings schedule` |
| Booking links | Optional | Calendly, or Google Calendar appointment schedules (plain links) | `/setup` asks for the four links (Discovery 30m, Snapshot walkthrough 30m, Kickoff 90m, Close-out 30m) and, with Calendly, confirms the profile's **Booking links** event types with `event_types-list_event_types`); when a skill offers a founder a booking link (Discovery, Snapshot walkthrough, Kickoff, Close-out), it creates a single-use link with `scheduling_links-create_single_use_scheduling_link`, only after the card is approved |
| Meeting notes | Optional | Otter, Fireflies, Granola, Wispr Flow, or a paste | `/create-proposal`; `/yt:meetings summary` |
| Docs | Optional | Google Drive | Uploading finished documents (a filled .docx or .pptx from `yt-raise-assets/clients/`, e.g. the questionnaire shared instead of attached) and reading a client's own documents (their deck, data room, a signed letter): `/onboard-client`, `/create-asset`, `/client-health` (what was promised), `/engagement-radar`, `/competitor-brief`, `/export-assets`. **Not where templates live**: they are the plugin's assets (`references/assets.md`) |
| E-sign | Optional | DocuSeal, Docusign, SignNow, Jotform Sign | The engagement (the signed proposal or letter): `/create-contract` can send it for signature, after its card is approved; the signed copy is saved in `startups/<slug>/` |
| Enrichment and outreach | Optional, advised | Hunter inside Yellowtail (email finder + verifier, Leads lists) and Hunter Campaigns or lemlist for sending; Apollo, Clay (people, emails, phones); Crunchbase (rounds) | the contact search in `/prospect`, `/research-prospect`, `/qualify`, `/referrals --log` and the desk's `/yt-admin:signal-intake`: find a work email, then verify it; round history |
| Web | Optional, strongly advised | Claude's web search and fetch | `/prospect`, `/research-prospect`, `/qualify`, `/tier-prospects`, `/competitor-brief` |

What a missing connector means:

- **No email**: drafts come back as paste-ready text instead of Gmail drafts.
- **No Drive**: nothing is lost. Documents are filled from the plugin's templates into
  `yt-raise-assets/clients/<client>/` (HTML and markdown; .docx and .pptx on request) and attached or
  shared by you. In claude.ai each one is published once as your own private artifact and reused.
- **No e-sign connector**: `/create-contract` gives you the proposal or letter (its PDF export, or a
  .docx on request) to send through your own tool; save the signed copy back in the startup's folder.
- **No Calendly**: the booking links are the ones in your Yellowtail Raise profile (Google appointment pages
  or any link), or the meeting goes through `/yt:meetings schedule`.
- **No meeting notes**: paste or upload the notes. Nothing is written from a meeting's title alone.
- **No enrichment**: emails come from the company's site, a published address, or a pattern
  evidenced by a published address at the same domain, all marked unverified. With Hunter (or
  Apollo / Clay) connected, the skills find and verify addresses: one the tool reports deliverable
  is filed `verified`, naming the tool (house rules §5).
- **No Yellowtail**: nothing stops. The practice's own work runs from the folder; a skill that needs a
  client project (or the investor catalog) does what it can, lists what it skipped, and points here.
  Connect it, then run `/setup yellowtail` to pick the practice's workspace.

## Connect Yellowtail

Yellowtail is an MCP server you sign in to with your Yellowtail account. There is no key to copy.

The URL is your Yellowtail app's address plus the server path:

```
https://www.yellowtail.club/api/mcp/admin?toolsets=catalog,tenancy,pipelines,enrichment
```

This is **Yellowtail Admin**, the desk connector: it answers the Yellowtail team (platform admins)
only. Customers use Yellowtail Club (`/api/mcp`) and the `yt` plugin.
The first four groups are what a URL with no `?toolsets=` lists. If a group is missing, `whoami`
returns a `hint` with the URL to reconnect with. No account yet: request access at
https://www.yellowtail.club.

### Claude Code

1. Install the plugin (see `README.md`). Its `.mcp.json` already points at Yellowtail, so there is
   nothing to configure.
2. Run `/mcp`, pick **yellowtail**, and choose **Authenticate**. A browser opens on Yellowtail; sign
   in, select **Allow**, and you are back in Claude Code, connected.

### claude.ai and Claude Desktop

**Settings → Connectors → Add custom connector.** Name it "Yellowtail", paste the URL above, leave
the advanced settings empty, and select **Add**, then **Connect**. Sign in to Yellowtail and select
**Allow**. A connector added on claude.ai is in Claude Desktop too.

## Gmail, Google Calendar, Google Drive, Calendly and e-sign

These are claude.ai connectors, not part of this plugin's `.mcp.json`. Connect them once in
**Settings → Connectors** in claude.ai or Claude Desktop (they are then available in Claude Code too
when you are signed in to the same account). Meeting-notes tools and enrichment (Hunter, Apollo,
Clay, lemlist), Calendly and an e-sign tool (Docusign, SignNow, Jotform Sign) are connected the
same way, where they offer a connector; otherwise add the tool's own MCP
server as a custom connector.

## Permissions

What a connector may do is set on the connector: allow, ask or block for each tool. The skills never
go beyond it, and they never send an email, create a calendar event, create a booking link, share a
document or send a document for signature without you saying so.
