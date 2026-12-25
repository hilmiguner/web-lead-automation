# MVP acceptance — 2026-12-25

Source baseline: `b6e5a0d` (PR #18). Evidence below was reported by the operator during Windows acceptance. No real business names, phone numbers, notes, API keys, IDs, or public demo links are included in this public repository record.

| Check | Result |
| --- | --- |
| Clean working tree; Python 3.13.7; existing environment, CRM and demo files | PASS |
| Regression and smoke test | 150 passed; initialized |
| Real Places search, Gemlik / hairdresser, limit 20 | 16 eligible candidates returned |
| New AI demo, local content, theme, navigation and CTAs | 6/6 PASS |
| Netlify initial publication | FAIL: generic deploy error; read-only probes returned HTTP 401 |
| Token rotation, read-only identity and site probes | HTTP 200 / 200 |
| Public demo deployment, HTTPS incognito, phone and map CTAs | PASS (operator reported) |
| Sales assistant messages, demo link, phone opener, copy | 8/8 PASS |
| CRM isolated database, contact save, timestamp, follow-up, process stop | PASS on controlled repeat; initial attempt did not persist the test marker |
| Refresh and restart: accessing tracked leads without a new Places query | UX blocker: search session cleared; CRM contact data persisted |

No actual outreach or sale was performed in this acceptance. The isolated QA database is not the production CRM. Commercial validation remains pending.

## M5.3 resolution

- Use the existing SQLite schema; do not persist full Places search results, phone numbers, scores, addresses or new provider metadata.
- CRM lists saved records, filters by name/status, edits the existing CRM note/status, shows the latest contact and follow-up and links to saved demos.
- Outreach selects from saved records even without a dashboard search session. Fresh phone/sector context is only shown when the selected lead is in the current search result; no new external call is made automatically.
- Dashboard refreshes saved status and note if another page changes them.
- Tests exercise the actual Streamlit pages with synthetic SQLite data and fresh sessions, without live APIs.
- No schema migration, live deployment, automated messaging, or additional full contact-history table is included. Only the existing latest-contact fields are shown.

## Remaining operator acceptance

1. Confirm the CRM page lists existing records on a cold start without Places calls.
2. Search or filter by name/status; select a record and verify existing demo/notes.
3. Open Outreach from CRM; verify the saved demo, save a clearly marked contact only in an isolated test database.
4. Reload the browser and restart Streamlit, open CRM/Outreach without searching, verify the saved status/note/timestamps.
5. Confirm no real contact was created or modified in the production CRM. Then proceed to the first sales pilot.
