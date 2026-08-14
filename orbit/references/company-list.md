# Target company list

Last rebuilt: 2026-08-14 from `Projects/Personal/Mailer/Mailer/logs/companies/`. Source was 41 dirs; Apple + Amazon/AWS removed per orbit exclusion convention.

Read this before any `--connect` run. Update the targets list when the owner adds/drops companies.

## Exclusions (never contact)

- **Apple** — owners current employer / ex-employer (per file map: SWE @ Apple, 3.5 yrs). Skip even if it shows up in a search.
- **Amazon / AWS** — orbit convention; also candidate is wrapping up his Apple era. Do not cold-target his own org.

## Default flags

```
--per 4            # max per company per run
--cap 30           # hard cap, same-day burst protection
--region us,in     # default; loosen if owner asks
--degree 2,3       # second + third degree
```

If the owner passes companies inline on the command line, use those. The list below is the FALLBACK when none are passed.

## Targets (39)

Sorted by the owners most-recent activity in the Mailer project logs. Tags are short hints for tone/role-matching at scan time.

| # | Company | Tag |
|---|---------|-----|
| 1 | Stripe | payments infra |
| 2 | Databricks | spark / lakehouse |
| 3 | OpenAI | ai lab |
| 4 | Anthropic | ai lab |
| 5 | xAI | ai lab |
| 6 | Mistral AI | ai lab |
| 7 | Scale AI | data / evals |
| 8 | LangChain | llm framework |
| 9 | Mercor | ai recruiting |
| 10 | Meta | big tech |
| 11 | Google | big tech |
| 12 | Microsoft | big tech |
| 13 | Uber | big tech |
| 14 | Airbnb | marketplace |
| 15 | DoorDash | marketplace |
| 16 | TikTok | big tech |
| 17 | Reddit | social |
| 18 | Spotify | consumer |
| 19 | Twilio | infra / comms |
| 20 | Cloudflare | infra |
| 21 | Datadog | observability |
| 22 | GitLab | devtools |
| 23 | Glean | enterprise search / ai |
| 24 | HubSpot | saas |
| 25 | Notion | productivity |
| 26 | Miro | collab |
| 27 | Canva | design |
| 28 | Rippling | hr saas |
| 29 | Salesforce | crm / saas |
| 30 | The Trade Desk | adtech |
| 31 | Palantir | data / gov |
| 32 | Palantir Technologies | (dedup; collapse to Palantir) |
| 33 | DRW | trading |
| 34 | Bloomberg | fintech / data |
| 35 | DeepL | ml / nlp |
| 36 | Airwallex | fintech |
| 37 | Bloomreach | ecommerce saas |
| 38 | Bending Spoons | consumer apps |
| 39 | McKinsey | consulting (skip for eng outreach unless owner flips flag) |

## Notes for the run

- Two near-duplicates to dedup before any send: `Palantir` / `Palantir_Technologies` (same co). `Reddit_Inc_` is just LinkedIn url slug.
- `McKinsey` rarely has the right eng-manager signal for orbit; default to skip unless the owner adds a flag like `--include-consulting`.
- Mailer project data shows the owner has already messaged folks at Google + Microsoft; the connection-requests here should still go through (separate from past messages) but be aware the prior message thread may exist.
- For Anthropic / OpenAI / xAI / Mistral / Scale / Glean / Mercor, the role keywords should lean toward `Engineering Manager` and `Director Engineering`. Researcher / Member of Technical Staff roles are NOT in scope (different outreach lane).
- Region filter `--region us,in` is the safe default. Loosen to `--region us` only if the owner is targeting US-only roles that run.

## How to add / remove

- New company. add a row in the table above, keep the table sorted by Mailer recency if possible. Append-only — dont rewrite history.
- Removed. add a one-line note at the bottom with the date + reason. Keep the row in the table greyed out (commented) so the owner can see what dropped and why.
- Exclusion. move into the `## Exclusions` section with a one-line reason. Never silently delete.

## Backup source

If this file is lost again, regenerate by:
```
ls /Users/harshkashyap/Projects/Personal/Mailer/Mailer/logs/companies/
```
then dedup + drop `Amazon`. The Mailer log dirs are the owners own past outreach history, so its a good proxy for the live target list.
