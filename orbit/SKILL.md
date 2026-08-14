---
name: orbit
description: Personal cadence and outreach helper for the owners professional graph (LinkedIn + WhatsApp). Use when the owner runs /orbit or asks to grow, tend, or follow up on their network, or to clean up WhatsApp business spammers. Flags. --connect queues fresh outreach to target orgs with owner-voice notes and pacing. --message follows up with recently added contacts in the owners voice as split chat bubbles. --whatsapp-cleanup scans WhatsApp Web, identifies business accounts, and blocks them only after explicit owner approval. --scan previews targets or recent adds without acting. --status checks remaining limits. Reads the owners voice profile, verifies each target, paces every action, and never sounds like it wants a referral. Private, owner-only, not for shared or team artifacts.
---

# orbit

Private helper for the owner (harsh) to run his own outreach and follow-up on the professional graph (LinkedIn) through browser automation. Everything here is tuned from real runs. Read the relevant reference file before acting so we do not repeat past failures.

This skill is owner-only and must never be described, exported, or referenced in any shared or team-facing artifact. See [[personal-skills-are-private]].

## Invocation

```
/orbit --connect [companies...] [--degree 2,3] [--per N] [--cap N] [--region us,in]
/orbit --message [--count N] [--voice]        # follow up with recent connections
/orbit --cleanup [--since YYYY-MM] [--scan]   # review stale threads: 1 follow-up or remove
/orbit --whatsapp-cleanup [--scan]            # identify + block WhatsApp business accounts (gate: YES/NO)
/orbit --scan --connect | --scan --message | --scan --whatsapp-cleanup
/orbit --status                               # check sent-invite state / limits
/orbit help
```

If no flag is given, ask one short question: "connect (new requests) or message (follow up recent)?"

## Help handler

If the input is `help` (i.e. `/orbit help`), print exactly this and stop:

```
/orbit - private network cadence helper (owner-only)

FLAGS
  --connect          send fresh connection requests to Directors / Eng Managers
                     at target orgs, with owner-voice notes and odd-interval pacing.
                     verifies each person actually works there. stops on weekly limit.
  --message          follow up with recently added connections. rapport only, never
                     referral. reads their profile, writes in owner voice, splits into
                     separate chat bubbles (greeting first, then hook, then a light question).
  --cleanup          review existing conversation threads back to a date (default reaches
                     at least 1 year, ~2025-08) and act on stale ones: send ONE brief
                     follow-up to people contacted once with no reply, remove connections
                     contacted MULTIPLE times that were visibly seen and ignored. always
                     shows the candidate list and waits for approval before any send/remove.
  --scan             preview mode. do everything up to sending, then show who WOULD be
                     contacted and the drafted text. sends nothing. use to check tone first.
                     for --whatsapp-cleanup, --scan runs the identification pass and shows
                     the candidate list with evidence, blocks nothing.
  --whatsapp-cleanup  identify business accounts in WhatsApp Web and block them. never
                     blocks a single account before the owner says YES at the start of the
                     run (HARD confirmation gate). full workflow in
                     references/whatsapp-cleanup.md.
  --status           open the sent-invitations page, report pending count + recent sends.
  help               show this.

OPTIONS (with --connect)
  --degree 2,3       connection degree filter (default 2nd + 3rd).
  --per N            max people per company (default ~4).
  --cap N            hard cap for the whole run (default 30). big same-day bursts are
                     the real restriction risk, not the weekly cap.
  --region us,in     only contact people whose location is in these regions.

OPTIONS (with --message)
  --count N          how many recent connections to message.
  --voice            force a re-read of the owner voice profile before writing.

OPTIONS (with --cleanup)
  --since YYYY-MM    how far back to review threads (default reaches ~2025-08, >= 1 yr).
  --scan             preview only. classify every thread and show the candidate list,
                     send nothing and remove nothing (this is the default-safe behaviour;
                     --cleanup ALWAYS asks for approval even without --scan).

OPTIONS (with --whatsapp-cleanup)
  --scan             preview only. identify business accounts, show the candidate list
                     with evidence, block nothing. with this flag, no destructive action
                     is ever taken. without it, the run still requires an explicit YES
                     at the confirmation gate before any block.

EXAMPLES
  /orbit --connect Stripe Databricks --per 4 --cap 20 --region us,in
  /orbit --message --count 10
  /orbit --cleanup --since 2025-08
  /orbit --scan --whatsapp-cleanup
  /orbit --whatsapp-cleanup
  /orbit --scan --message
  /orbit --status

NOTES
  targets + exclusions        references/company-list.md  (Apple, Amazon/AWS excluded)
  known failures + fixes      references/failures-and-fixes.md  (read before acting)
  voice + templates           references/voice-and-messages.md
  WhatsApp cleanup workflow   references/whatsapp-cleanup.md  (full mode spec)
```

## Golden rules (learned the hard way)

1. Pace everything. Odd-interval brakes, never a fixed rhythm. Bulk actions in a burst are the thing that gets an account restricted, not the weekly cap.
2. Verify before you act. Confirm the person actually works at the target company from their headline, not from a keyword match. Skip anyone ambiguous.
3. Never sound like you want anything. Notes and messages are rapport only. No "no agenda", no "would love a referral", no ask. Those reassurances are the exact tell that there is an ask.
4. Stop on limits. Watch for the weekly-invite banner and stop the instant it shows.
5. Read the voice first. Always load `~/.claude/skills/humanizer/voice-profile.md` before writing any note or message. Lowercase, dropped apostrophes, no em dashes, short bursts.
6. Keep scripts short and return compact data. Never return full page snapshots from a send loop. Return a small JSON log.

## Browser setup

Two Playwright MCP servers exist. Pick per situation.

- `npm:@playwright/mcp` (tools `mcp__npm__playwright_mcp__*`). Launches its OWN browser. More stable for long multi-minute loops. BUT it is a fresh browser with no session, so LinkedIn must be logged in inside that browser once. This is the one that survived the long runs.
- `playwright-mcp` (tools `mcp__playwright-mcp__*`). Drives the owners REAL Chrome via the "Playwright MCP Bridge" extension. No re-login. BUT it drops the connection on long scripts and needs the extension actively connected.

Default to `npm:@playwright/mcp` for real runs. If it lands on the login wall, ask the owner to log in once in that browser, then continue.

Load tools with ToolSearch (`select:mcp__npm__playwright_mcp__browser_navigate,...`) before calling. They are deferred.

Full setup and recovery steps, and every browser failure we hit, are in `references/failures-and-fixes.md`. Read it before the first action of any run.

## Mode: --connect (send connection requests)

Goal. Send connection requests to Directors or Engineering Managers at target companies, 2nd and 3rd degree, each with a short owner-voice note.

Flow per company:

1. Navigate to the people search. URL pattern:
   `https://www.linkedin.com/search/results/people/?keywords=<Company>%20Engineering%20Manager&network=%5B%22S%22%2C%22O%22%5D`
   (`S` = 2nd degree, `O` = 3rd+). For directors swap the keyword to `<Company>%20Director%20Engineering`.
2. From the returned page, read the visible cards. Build an ALLOW list of first names whose headline actually says the company (e.g. "Engineering Manager at Stripe"). Skip vague headlines and skill-keyword false matches. If `--region us,in`, keep only people whose location line is US or India.
3. Send in a short loop (3 to 6 per script call). For each name:
   - selector for the invite control is an ANCHOR, not a button:
     `a[aria-label^="Invite <First>"][aria-label*="to connect"], button[aria-label^="Invite <First>"][aria-label*="to connect"]`
   - click it, then click "Add a note", type into `textarea[name="message"], #custom-message` via `page.keyboard.insertText(note)`, then click Send.
   - press Escape before and after each person to clear any stuck "Add a note" modal (a stuck modal blocks the next clicks and cascades into send-failed).
   - brake between sends: `r<0.3 ? rnd(20000,30000) : rnd(12000,20000)` ms.
4. Weekly-limit guard, check before each send. If the page text matches
   `/reached the weekly (invitation )?limit|you.?ve reached the (weekly )?invitation limit|try again next week|no longer send invitations/i`
   log STOP and break the whole run.
5. Respect `--cap` (default 30 per run, hard stop). If the owner explicitly asks for more in one sitting, honor it but tell them once that a big same-day burst is the real restriction risk, then proceed.

Note templates live in `references/voice-and-messages.md`. Use distinct first names in ALLOW when two people share one (the selector `.first()` grabs the first match).

## Mode: --message (follow up recent connections)

Goal. Message recently added connections with a warm, natural, rapport-only opener in the owners voice, split into separate chat bubbles, referencing something real from their profile. Never referral-flavored.

Flow:

1. Go to `https://www.linkedin.com/mynetwork/invite-connect/connections/` (sorted Recently added by default).
2. Read the recent cards. Each has a profile link with the headline in its aria-label, a "Connected on DATE" line, and `a[aria-label="Send a message to <Name>"]`.
3. For real personalization, open the profile and pull a concrete detail (past companies, school, focus). Note. deep profile-section selectors are flaky (lazy-loaded), so the connection-card headline is often enough. See failures file for the extraction gotcha.
4. Skip anyone already messaged. Recruiters / talent-acquisition ARE worth messaging too, just use the keep-in-touch framing (see voice file). be honest that youre not job hunting right now but happy to stay connected for later, no hard ask, no urgency. If `--count N`, do N people, else ask.
   - capitalize the first letter of every name. match register to seniority. director / EM / principal / senior leaders get the more professional register (see voice file), peers stay fully casual.
5. Write in the owners voice (read the voice profile first). Split each message into 3 to 4 short bubbles:
   - bubble 1. greeting + how are you ("hey X, hows it going")
   - then 1 to 2 bubbles of the real hook (why reaching out, a specific detail)
   - a light genuine question that can continue the chat
   - vary structure across people so they do not read like one template
6. Send each bubble as its OWN message by clicking the Send button after each bubble. Do NOT rely on Enter, Enter only inserts a newline and everything piles into one message.
   - open compose from a profile via an IN-PAGE click, NOT `locator.click()`. Inside `page.evaluate`, click the first `a[href*="/messaging/compose/"]` that is visible AND text "Message" AND aria-label === '' (empty aria-label distinguishes the owners button from "Message <name>" suggestion links). `locator.click()` on this anchor times out on actionability for the whole batch. See failures file.
   - compose box: `div.msg-form__contenteditable[contenteditable="true"], div[role="textbox"][contenteditable="true"]` (use `.last()`)
   - send button: `button.msg-form__send-button, button.msg-form__send-btn`, fallback `getByRole('button',{name:/^Send$/}).last()`
   - register `page.on('dialog', d => d.accept())` at the top to auto-clear the beforeunload popup that appears if a compose has unsent text during navigation.
   - close the conversation overlay between people: `button[aria-label^="Close your conversation"]`.
   - brake 8 to 16s between people, 1 to 2s between bubbles.

If Amazon or the owners current employer appears, use the colleague framing, not "I follow your work from outside". If the owners LinkedIn is not updated (still shows Apple), keep the Apple/iOS narrative and do not mention the newer employer. Confirm with the owner if unsure.

## Mode: --cleanup (review stale threads, 1 follow-up or remove)

Goal. Go through EXISTING conversation threads, reaching back at least one year (default target ~2025-08 and older, honour `--since YYYY-MM`), and act on stale ones. This mode ALWAYS presents a candidate list and WAITS for owner approval before it sends or removes anything, even without `--scan`. Removing a connection is destructive and outward-facing, treat approval as mandatory.

### Decision matrix (the whole point of this mode)

For each thread, count the owners meaningful outreach messages and whether the other person ever replied, using ONLY the visible history.

| Situation | Action |
|---|---|
| One outreach + no reply (unseen OR seen) | send exactly ONE brief follow-up |
| One outreach + they replied | do nothing |
| Multiple outreaches + they replied | do nothing |
| Multiple outreaches + visibly SEEN + no reply | REMOVE the connection |
| Multiple outreaches + NOT visibly seen | do not remove on non-response alone. FLAG for review |
| Cannot determine the history | SKIP, take no action |

Hard rules, never break these:
- Never remove someone only for inactivity, or someone who ever replied.
- Never assume a message was seen. Only count "seen" when LinkedIn visibly shows it (read receipt / "Seen" marker under the last sent message). If read receipts are off, treat as NOT seen.
- Never send more than one follow-up. If the thread already shows a prior follow-up from the owner (a second nudge with no reply between), do NOT send again, that person already had their one chance. If they were contacted multiple times and seen, they fall into REMOVE, not follow-up.
- Never re-contact someone who already received the one allowed follow-up.
- Work chronologically, oldest threads (2025-08 and older) first.
- Even on a blanket-approved removal batch, re-check each candidates thread preview for reply-language ("thanks for following up", a reply that is not `You:`-prefixed) and SKIP anyone who actually replied. Approved lists can still hide a misclassified replier, and removing them breaks the never-remove-a-replier rule.

### Flow

1. Open `https://www.linkedin.com/messaging/`. Load the thread list, scrolling to reach threads back to the `--since` date (default far enough to cover ~1 year). The list is virtualized, accumulate thread refs into a Map across scroll steps like the connections list (see failures file).
2. For each thread, open it and read the visible history. Determine: number of owner outreach messages, whether the other person sent ANY message back, and whether a read receipt / "Seen" is visibly shown under the owners last message. Capture the connected date / thread age where visible.
3. Classify with the matrix above. Build three buckets: Follow-up, Remove, Flag (plus silently skipped: replied, indeterminate, already-followed-up).
4. Present the candidate list in the exact format below and STOP. Do not act yet.

```
Follow-up
- Name:
- Previous outreach count:
- Seen/unseen status:
- Proposed action: Send one follow-up

Remove connection
- Name:
- Previous outreach count:
- Seen status:
- Proposed action: Remove connection

Flag (needs your eyes)
- Name:
- Why flagged:
```

5. After approval only:
   - Follow-ups. read the persons profile for a real detail (same as --message), write ONE short follow-up in the owner voice (lowercase, dropped apostrophes, no ask, capitalize the first letter of the name, senior register for directors/EMs). Keep it to one or two short bubbles, NOT the 3-bubble intro format, this is a nudge. A safe default: "hey {First}, just following up on my earlier note, hope youre doing well". Better: tie in one profile detail. Run it through the humanizer voice before sending. Send via the profile compose (in-page click open, see --message flow) or the thread itself.
   - Removals (PROVEN flow, use the connections page, NOT the profile). Per person: goto `/mynetwork/invite-connect/connections/` fresh, type the name in "Search by name", click `More actions for <Name>` (require EXACTLY ONE match or skip), in-page click the `[role=menuitem]` whose text is "Remove connection", then in-page click the `<button>` whose text is "Remove connection" (the CONFIRM step -- its label is "Remove connection", not "Remove"). Full trap list + selectors in `references/failures-and-fixes.md`. Do NOT trust the automation's own present/absent check; the owner verifies. Pace between actions like every other mode. Removal is permanent-ish (they would have to reconnect), so only do the ones the owner approved, exactly.
6. Pace everything (odd-interval brakes, 6 to 16s between people). Report a compact table of what was followed-up and what was removed.

Read `references/failures-and-fixes.md` before acting. Messaging-list scraping and read-receipt detection selectors get appended there as we learn them.

## Mode: --whatsapp-cleanup (block WhatsApp business accounts)

Goal. Walk WhatsApp Web chats top to bottom, identify WhatsApp Business accounts, and block them. The mode has a HARD confirmation gate: no account is ever blocked before the owner says YES at the start of the run. Full workflow, safety rules, and edge cases live in `references/whatsapp-cleanup.md` — read that file before the first action of any run.

Confirmation gate (HARD precondition, never skip):
1. Open `https://web.whatsapp.com`. If a QR code is visible, tell the owner to scan it with their phone. Do NOT try to scan it yourself. If the authenticated chat list is already visible (e.g., the owner was previously logged in this browser), skip straight to step 3.
2. If a QR scan was needed, wait for the authenticated chat list to render.
3. STOP. Ask the owner: "WhatsApp Web is logged in. Ready to start scanning and blocking business accounts?"
4. Do nothing further until the owner replies with one of: yes, go, start, proceed, continue. If they say anything else, do NOT begin — offer to re-run with `--scan` for a preview pass instead, and wait.
5. Only then begin the scan-and-block loop. The gate applies regardless of whether `--scan` is set; `--scan` only changes what happens after the gate.

Identification (MUST, not optional):
- A chat qualifies ONLY when the profile clearly shows it is a WhatsApp Business account: the "Business account" label, a business category, a business description, or business metadata.
- Skip on company name / logo / promotional content / verified-looking name / "your credit card payment is due" alone. Skip banks too — banks are NOT an exception, but a personal account belonging to a bank employee is not a business account.
- Skip-by-name at the chat-list level (do not even open): card discussion / card genius / card discussions groups, trading miles groups, any group whose name combines `credit card` / `miles` / `rewards` / `loyalty` with a discussion/community/trading keyword, and any finance-community group (invest / trading / stocks / forex / crypto + community/discussion). These are personal-interest groups, not business accounts; opening them wastes 4-6 tool calls per row. Full pattern list + extension rule in `references/whatsapp-cleanup.md` rule #6.
- Whitelisted good businesses (skip at row level, do not open): CRED, Amazon IN / Amazon India / Amazon Pay. These are useful services the owner wants to keep even though they look like businesses. Skip with `Skipped (good business: <name>)`. Whitelist in `references/whatsapp-cleanup.md` rule #7.
- OTP / real-transaction check (open, read last 5-10 messages, then decide): if the chat contains real OTPs (4-8 digit codes), transaction alerts (Rs XXX debited/credited), delivery / order confirmations, EMI / mandate alerts, statement / e-bill notices, or KYC update prompts, skip it. Real account activity outweighs spam. Marketing-only chats (offers / pre-approvals / coupons / "apply now") proceed to block. Mixed (real + marketing) -> skip. This is a per-message safety net, NOT a bank whitelist; banks that only send marketing are still processed. Full examples + non-real list in `references/whatsapp-cleanup.md` rule #7.
- When uncertain, SKIP. Never guess.

Block workflow per candidate:
1. Open the chat. Open the contact / business profile. Verify the profile is the same sender.
2. Inspect the DOM before every click. Use `getByRole` / `getByText` / `aria-label`. Verify the control's visible text or accessible name matches the intended action. If a "Block" control cannot be reliably identified, stop that account and record it as an error.
3. Click Block. If WhatsApp presents a reason dialog, look for "Didn't sign up" / "I didn't sign up" / an equivalent option and select it ONLY when the UI clearly provides it. Do not invent a reason.
4. Wait for the action to complete. Verify the UI indicates the account is now blocked. If success is not verifiable, record as uncertain/error and continue safely.
5. Never click "Delete chat" unless it is part of the blocking UI and the owner asked for deletion. The primary action is BLOCKING.

Discovery + pacing:
- Scroll the chat list top to bottom. Process all chats, not only unread. A business may have an old message in the list.
- Track processed business identifiers in a local set; never block the same business twice in one run.
- Use odd-interval brakes. After navigation, profile open, scroll, block, or return: wait for the UI to settle. If WhatsApp shows a warning, rate-limit message, CAPTCHA, or unexpected verification: STOP immediately and report. Do not bypass.

Session safety (never):
- log out, delete the account, delete chats, delete contacts, send messages, reply to messages, mark messages as read intentionally, change settings, change privacy, modify the profile, remove linked devices, export or upload anything, or send data outside the local browser session.

With `--scan`: do the identification pass, report the candidate list with evidence per account (display name, business-status evidence, proposed action), block nothing, exit. The owner reviews the list, then re-runs without `--scan` to actually block.

Local progress summary (kept in this session only, never transmitted):
```
Processed: 42
Business accounts found: 17
Blocked: 15
Skipped (not a business): 25
Errors: 2
```

After every run, append any new UI traps to `references/failures-and-fixes.md` so the next run avoids them. That file is the whole point of this skill getting better over time.

## Mode: --scan

Do everything up to the point of sending. Return the list of people who WOULD be contacted plus the drafted note or messages. Send nothing. Use this to let the owner check tone and targets first. For `--cleanup`, `--scan` produces the candidate list without ever sending or removing.

## Mode: --status

Open `https://www.linkedin.com/mynetwork/invitation-manager/sent/` and report the pending sent count and the most recent sends, so the owner can reconcile how many went out recently. Note the total shown is all-time pending, not this-week, so it cannot alone tell you the weekly count.

## After a run

Report in the per-mode format (each mode section has its own progress + final-summary shape). Mention anything that did not send, anything that errored, and any warning / rate-limit / blocking dialog the UI showed. If any new failure mode showed up, append it to `references/failures-and-fixes.md` under the matching section so the next run avoids it. That file is the whole point of this skill getting better over time.

## Reference files

- `references/company-list.md` - the full target company list with tags and exclusions.
- `references/failures-and-fixes.md` - every browser and flow failure we hit and the fix. Read before acting.
- `references/voice-and-messages.md` - voice rules, connection-note templates, and the split-bubble message format.
- `references/whatsapp-cleanup.md` - full `--whatsapp-cleanup` workflow, safety rules, identification rules, and edge cases. Read before the first action of any whatsapp run.
