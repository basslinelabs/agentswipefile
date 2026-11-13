# Resource data and evidence contract

Verified against the local project on 2026-10-23. Public catalog schema was `2.0`; the assembled source contained 109 records. The live site could not be fetched during skill authoring. Inspect current schema and code on every run; counts here are historical observations, not constraints.

## Source of truth and public boundaries

`data/resources.json` is an array consumed directly by `scripts/build.py`. The build publishes a selected field set to `/catalog.json`, plus resource HTML and Markdown. Internal fields such as `discoveryUrl` and `sourceTitle` are present in assembled records but excluded from the current catalog field allowlist. Do not expand that public allowlist with private evidence, evaluation scores, source documents or social metrics. Private claim evidence and decisions belong in the run folder.

### Base record

| Field | Shape and meaning |
| --- | --- |
| `slug` | Unique stable lowercase hyphenated key; preserve existing keys even after a display-name change |
| `name` | Verified official display name |
| `url` | Official resource/library URL, with correct product scope |
| `outboundUrl` | Visitor URL with referral parameters, preserving required original query semantics |
| `description` | Original concise description of what it actually provides |
| `categories` | Array of valid primary asset keys |
| `kind` | Short human-readable type, such as Mobile screen & flow library |
| `bestFor` | Array of specific tasks grounded in inspected offerings |
| `editorialNote` | Practical fit guidance or an important limitation |
| `pricing` | Legacy compact access label, consistent with detailed pricing; never “Free” for a trial-only product |
| `access` | Array of `{label, url, status}`: Browser plus only scoped documented entry points; clarify what was reviewed/tested |
| `agentPrompt` | Complete reusable research brief; source URL, legitimate access, original item URLs, analysis and original adaptation |
| `checkedAt` | Actual fact review date, ISO `YYYY-MM-DD`; not a promise of perpetual freshness |
| `sourceStatus` | Honest scope, e.g. Public pages reviewed or Sign-in page reviewed |
| `sourceTitle` | Internal source-page title, when captured |
| `discoveryUrl` | Internal discovery link, when supplied; no invented X link |
| `image` | Local public path to saved source screenshot; current release checks expect usable media |
| `icon` | Local public path to reviewed vendor icon |
| `featured` | Boolean; false for additions unless placement change is requested |
| `subcategories` | Array of valid topic keys; empty when no evidenced topic fits |
| `collections` | Array of independently evidenced collection keys; no need to force a fit into a design collection for an unrelated asset |
| `sectionTypes` | Array of evidenced section reference types; empty for unknown/uncovered types |
| `workflow` | Reviewed workflow facts, below |

### Workflow

- `primaryJob`: short concrete job. Existing vocabulary includes Browse creative references, Save and organize references, Create or adapt creative work, Give an agent reusable context, Research competitors and creative patterns, Explore the source for fit.
- `included`: original concise description of the offering; plan-specific entitlements belong in pricing.
- `capabilities`: object keyed by `mcp`, `api`, `figmaPlugin`, `browserExtension`, `markdown`, `skills`. Include known capability states; old records may have fewer keys. Each value has `status`, `freeAccess` (true/false/null), and `checkedAt`.
- `integrations`: array of documented or qualified integration entries. Each has `kind`, `label`, `url` (actual human setup/docs/listing destination), `sourceUrl` (evidence source), `scope`, `status`, `connectionTested`, `checkedAt`, `evidenceSummary`, `requirements`. Preserve documented account/tier/quota/beta constraints. Do not put credentials or signed operational server tokens in URLs.
- `platforms`: array of explicitly documented clients/platforms with `platform`, `sourceUrl`, `scope`, `status`, `connectionTested`, `freeAccess`, `checkedAt`. Do not infer clients from generic protocol compatibility or gallery examples. Separate vendor-side free connector access from client-side subscription requirements.
- `pricing`: structured pricing evidence, below.
- `limitations`: array of concrete access and usage boundaries for the record. Keep verification limits here. Do not render method or disclaimer sentences on the page (“we did not sign in,” “not tested,” “not stated”). If a connector was actually tested, state the precise tested scope in the record.
- `reviewedAt`: actual review date.
- `screenshot`: `{url, kind, checkedAt}`; matches `image`, accurately labels source-page preview versus vendor social preview. A browser capture may also record `thumbnail`, `sourceUrl` (the official `url`, without referral parameters), `capturedAt`, `viewport`, and `method`. Those extras do not replace `url`, `kind`, or `checkedAt`.
- `reviewBeforeInstalling`: internal boolean for records whose install needs a closer read. Keep it on the source record. Do not render it as a badge, filter, visible label, Markdown sentence, or JSON-LD text, and do not prefix `editorialNote`, `limitations`, or `agentPrompt` with "Review before installing."
- Public voice: `sourceStatus`, `checkedAt`, and “connection not tested” stay on the record. Do not render them as a “Last checked” line, a method box, or a “Not stated” cell. The page states the fact or leaves the cell blank. See the Voice section in `SKILL.md`.

### Evidence states and scope

Use the current consuming code's supported values. Established main states are:

| State | Meaning |
| --- | --- |
| `documented` | Explicit applicable vendor evidence; does not imply an exercised connection |
| `not_established` | Evidence does not settle the fact; does not prove absence |
| `needs_review` | Ambiguous/conflicting evidence; cannot satisfy a hard requirement |

Some historical records support `planned` for announced features. Do not invent additional enum states or call announced/private-beta access generally available. Use requirements/limitations and the current renderer's supported state.

`scope: resource` means this library/tool; `vendor_product` means a broader separate vendor offering; `unclear` means unresolved. Pricing also uses `not_established` scope where appropriate. A vendor-product integration may be documented as context without setting the resource's capability to documented. Set `connectionTested: false` unless a real, authorized execution established it and has a receipt; successful documentation retrieval is not a connection test.

## Pricing: fields to capture together

`workflow.pricing` includes:

- `accessLabel`, `summary`: concise, qualified copy aligned with the facts.
- `freeAccess`: true for a demonstrated non-expiring free library option; false when evidence establishes payment/trial-only access; null when unknown.
- `freeAccessType`: e.g. `limited_preview` when that is all the free access provides. Use existing values supported by the current code; explain full access in summary/plans rather than inventing a new enum blindly.
- `paidPlansAvailable`: true/false only from evidence; omitted/unknown is not false.
- `model`: e.g. `freemium` when free and paid offerings are established.
- `display`: optional `{headline, detail}` for compact human presentation. The detailed plans remain authoritative for cost comparisons.
- `sourceUrl`, `checkedAt`, `status`, `scope`, `unknowns`: provenance and explicit gaps. Do not mark all pricing unknown when some tiers were verified; scope the unknowns precisely.
- `plans`: all tiers relevant to library and requested connector access, including separate licenses. Each has `name`, `price` (original displayed string), `billing`, `included` (array), `limits` (string), and where established `planType`, `billingCycle`, `sourceUrl`, `checkedAt`, `status`, `availability`.

For each tier capture actual monthly/yearly/one-time terms; annual total separately from monthly equivalent; currency only when identified; per-seat minimums; volume thresholds; usage/credit limits; free signup versus free preview versus expiring trial; sold-out/discontinued/beta conditions; separate API/plugin charges; connector tier and billing-cycle eligibility; material regional/tax uncertainty. Keep unsupported facts null/omitted with a limitation, not plausible defaults. A `$` sign does not identify a currency code. A “from” or minimum-volume offer is not a one-seat price.

Relevant contradictions to check: homepage “free” versus gated library; annual-plan-only MCP; a paid parent platform with a free reference gallery; a free preview plus paid full library plus separate integration license; sold-out lifetime tier. Read every relevant plan, not only the first `$0` option. Source examples' prices and vendor sponsorship fees are not subscription pricing for the listed library.

## Taxonomy

Read the actual maps before assigning values. Observed keys:

- Primary assets: `ads`, `ugc`, `emails`, `sms`, `websites`, `apps`, `social`, `presentations`, `context`, `design`.
- Topics: `design-context`, `agent-skills`, `prompts`, `video-motion`, `hooks`, `branding-type`, `sections-components`, `product-flows`.
- Collections: `landing-pages`, `website-sections`, `product-ui`, `design-systems`, `brand-identity`, `motion-interactions`, `design-context`, `agent-skills`, `prompts`.
- Section types: `hero`, `navigation`, `pricing`, `testimonials`, `forms`, `cta`, `footer`.

Collections have specific definitions in `data/collections.json`, not just labels. Membership can overlap. Section types require corresponding `website-sections` membership and evidence that the library itself offers those references. Motion hooks do not automatically mean UI interaction references. A screenshot library is not automatically structured design context. A general creative AI tool is not automatically a reusable prompt library. Missing tags mean not established, not definitive absence. If a good resource does not fit the nine design-oriented collections, valid primary assets still make it a legitimate listing; do not force false collection membership.

## Private run evidence schema

This is a **new recommended run format**, not a field contract already enforced by the site. Keep the following in `evidence.json`, with stable IDs and links from candidate evaluations:

```json
{
  "runId": "<actual-run-id>",
  "sources": [
    {
      "id": "source-001",
      "requestedUrl": "<actual-requested-url>",
      "finalUrl": "<observed-final-url>",
      "retrievedAt": "<actual-UTC-timestamp>",
      "status": 200,
      "method": "<actual-tool-or-public-fetch>",
      "path": "sources/<saved-extract-file>",
      "sha256": "<actual-content-hash>"
    }
  ],
  "claims": [
    {
      "id": "claim-001",
      "slug": "<candidate-slug>",
      "field": "workflow.capabilities.mcp",
      "sourceId": "source-001",
      "locator": "<heading, lines, page or extract ID>",
      "excerpt": "<short exact supporting extract>",
      "scope": "resource",
      "decision": "documented",
      "reviewedAt": "<actual-date>",
      "rationale": "<why this excerpt establishes this specific fact>"
    }
  ]
}
```

Every definitive price, free-entitlement, native capability, named-client and section-coverage claim needs evidence. Basic editorial fit can cite representative inspected items. Keep short necessary excerpts and source links rather than republishing vendor documents. Record conflicts, missing data, failed fetches and reviewer overrides alongside accepted claims. Null is unknown; empty arrays mean no reviewed entries, not proof no offerings exist.

For each candidate retain input origin, canonical identity, aliases, duplicate/update disposition, inspected sample URLs/count, observed versus vendor-reported inventory, freshness indicators, hard-requirement outcomes, quality scores with reasons, evidence completeness, claim confidence, acceptance/rejection/defer reason, new-record or update path, media IDs and final verification state. Optional X engagement and public repo stars/commit dates remain dated context; never convert them into proven user outcomes.

## Starter prompts

`data/starter-prompts.json` is a separate file, schema `data/starter-prompts.schema.json`, `schemaVersion` `1.0`. It is keyed by resource slug and is not a field of `data/resources.json`. The build copies each entry onto the public catalog as additive `starterPrompts` without changing catalog `schemaVersion` `2.0`. Resource HTML, Markdown, and `/prompts/` read this file. Do not put the prompt text into homepage search metadata.

Each resource entry has `directAnswer`, `intro`, and exactly three `prompts`. Each prompt has `title`, `prompt`, `howToUse`, and `bestFor`.

- The direct answer is one sentence beginning `The fastest way to use <resource> for your brand is`.
- The three prompts cover different jobs from that record: a first pass, one concrete workflow, and a repeating practice. Titles are short use-case names, 42 characters or fewer. The section intro carries the searchable phrases, such as `how to use <resource> for my brand` and `<resource> prompts`.
- Prompt copy is compact and first person. It names the resource, its official URL, and `https://agentswipefile.com/resources/<slug>/`, and includes visitor placeholders such as `[brand]`, `[product]`, `[audience]`, `[channel]`, and `[goal]`. It tells the agent to ask follow-up questions when that context is missing. Pages show each prompt in a card, with the title, one-line how-to-use note, audience, and copy button together.
- Ground every sentence only in the record. Do not imply features, integrations, prices, or results the record does not document. Keep unknown facts out.
- `howToUse` is one sentence about where to paste the prompt and what to expect.
- `python3 scripts/test_starter_prompts.py` checks that every current resource has exactly three well-formed prompts and that each prompt names its resource.
