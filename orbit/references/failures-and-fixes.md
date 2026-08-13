# Failures and fixes

Every failure we actually hit, and the fix. Read this before the first action. Append new ones after each run.

## Browser / MCP setup

- "Extension connection timeout. Make sure the Playwright MCP Bridge extension is installed." (playwright-mcp server)
  Cause. the extension-bridge server needs the owners real Chrome OPEN with the Playwright MCP Bridge extension actively connected. Chrome was closed, or the extension lost its link after an MCP reconnect.
  Fix. either (a) open Chrome, click the Bridge extension, connect it to the LinkedIn tab, or (b) switch to the `npm:@playwright/mcp` server which launches its own browser. For long runs prefer npm. Token env var PLAYWRIGHT_MCP_EXTENSION_TOKEN is already set in config, pasting it to chat does nothing.

- "No clients are currently connected" shown by the extension.
  Cause. proxy and extension have not shaken hands. After an MCP server reconnect the extension holds a dead socket.
  Fix. reconnect the server (/mcp reconnect playwright-mcp) then click Connect in the extension, in that order. Or just use npm server.

- npm server lands on the LinkedIn login wall.
  Cause. it is a fresh browser with no cookies.
  Fix. ask the owner to log into LinkedIn once in that automation browser. Session persists with "keep me logged in". Do NOT try to log in for them (credentials, MFA, new-device checks).

- MCP servers show as "still connecting" / tools not found.
  Fix. ToolSearch again after a moment, it waits for connecting servers. Load the exact tools with `select:` before calling.

## browser_run_code gotchas

- `window is not defined` / `document is not defined` at top level.
  Cause. the code runs in the Playwright/node context where only `page` exists. `window`/`document` live inside `page.evaluate(() => ...)`.
  Fix. do all DOM/scroll work inside `page.evaluate`, use `page.waitForTimeout` for waits.

- "Output too large" persisted to a file.
  Cause. returning full snapshots or big innerText from a loop.
  Fix. return a small JSON log only (name + status + bubble count). Never return page HTML.

- Massive `chrome-extension://invalid/ ERR_FAILED` console spam.
  Harmless. it is the owners other Chrome extensions. Ignore it.

- An in-page click returns `true` but nothing happens (the action silently no-ops).
  Cause. the matched node is not the one with the handler (a text `<p>`/span inside a `[role=menuitem]`), or the label regex is wrong (LinkedIn uses "Remove connection", not "Remove"). Trial-and-error across attempts wastes a whole run and floods the console.
  Fix. STOP guessing after the first silent failure. Do ONE diagnostic dump of the visible candidates -- `[...document.querySelectorAll('button,[role=menuitem]')]` mapped to `{tag, role, txt:innerText, al:aria-label}`, filtered to the relevant keyword -- to read the real tag/role/label, THEN click precisely.

- Long scripts (over ~120s) move to background and finish there.
  Expected. multi-person loops with brakes will background and return via a task notification. Do not re-fire, wait for the notification. Do not touch the browser while one is running, concurrent actions collide.

- "Tool does not handle the modal state" + a beforeunload dialog blocks everything.
  Cause. a previous run left a compose with unsent text, navigating triggered beforeunload.
  Fix. call browser_handle_dialog(accept:true), or register `page.on('dialog', d => d.accept())` at the top of the script so it auto-clears.

## Connect flow

- Sends returning 0 / invite not found.
  Cause 1. the Connect control is an ANCHOR `<a aria-label="Invite ... to connect">`, not a `<button>`. A button-only selector matches nothing.
  Fix. selector `a[aria-label^="Invite <First>"][aria-label*="to connect"], button[aria-label^="Invite <First>"][aria-label*="to connect"]`.
  Cause 2. some cards show Follow or Message as the primary action (creators / already-pending), so there is no Connect. not-found is expected for those, skip.

- Stuck "Add a note to your invitation" modal, then a cascade of send-failed / click-failed.
  Cause. a modal left open blocks the next clicks. It looks like a weekly limit but is not.
  Fix. press Escape before AND after every send. Screenshot to confirm cause before assuming a limit.

- Wrong-company matches (keyword appears as a skill, not employer).
  Fix. read the card headline, only ALLOW people whose headline names the company. Skip vague ones.

- Two people share a first name (David, Justin, Sudeep).
  Cause. `.first()` grabs the first match.
  Fix. use distinct first names in ALLOW, or match on more of the name.

- Counting drift. in-code counters got out of sync with reality across many batches.
  Fix. the sent-invitations manager page is the source of truth. When unsure of totals, check it rather than trusting the loop log.

## Message flow

- Bubbles all pile into ONE message.
  Cause. pressing Enter in the LinkedIn compose inserts a newline, it does not send.
  Fix. click the Send button after each bubble. selector `button.msg-form__send-button, button.msg-form__send-btn`, fallback `getByRole('button',{name:/^Send$/}).last()`. Each click sends one bubble and clears the box.

- Compose box not found.
  Fix. `div.msg-form__contenteditable[contenteditable="true"], div[role="textbox"][contenteditable="true"]`, use `.last()` (newest overlay), `waitFor` it before typing.

- Profile Message button: `locator.click` times out at the actionability check on EVERY person (whole batch returns click-timeout, 0 sent), even though the anchor exists and is visible.
  Cause. the profile Message control is an `<a href*="/messaging/compose/">`. There are SEVERAL such anchors on a profile: the real top-card button (text "Message", aria-label EMPTY, visible ~104x48), plus hidden duplicates (w:0 h:0) and "people you may know" suggestions (aria-label "Message <OtherName>"). `.first()` grabs the right visible one, but Playwright `.click()` waits for it to "receive events" and the sticky top bar / an overlay intercepts the hit, so it times out. This is NOT the wrong element and NOT a weekly limit, it is an actionability block.
  Fix. open compose with an IN-PAGE click that bypasses actionability. Inside `page.evaluate`, pick the first anchor that is visible AND has text "Message" AND aria-label === '' (empty aria-label is how you tell the owners button apart from the "Message <name>" suggestion links), call `el.click()` on it, fall back to the first visible compose anchor. Confirmed working end to end (open:true, all bubbles sent). Do NOT use `locator.click()` for this button.

- Connections list scrape returns 0 after aggressive scrolling.
  Cause. the list is virtualized, scrolling too far unloads the top, and leftover tabs confuse selectors.
  Fix. scroll gently, collect after each step, stop when count stabilizes. Or just use the first page which already shows the most recent adds.

- Connections list caps at ~20 rendered and does NOT reliably page further on headless scrollTo.
  Cause. virtualization keeps ~20 in the DOM, and the infinite-scroll loader does not trigger from scripted scrollTo.
  Fix. accumulate name/headline/url into a Map across scroll steps (off-screen ones drop out). Even then ~20 per pass is common. A large --count may need several passes, or may simply be capped. Do not assume 30+ are reachable in one gather. Message who is reachable and report the cap.
  CONFIRMED. scrollTo, page.mouse.wheel, and the End key all fail to page past the first ~20 on this account. Treat ~20 recent connections as a hard automation ceiling per session. To go beyond, either the owner scrolls the connections page manually so more load, or pull from the paginated 1st-degree people search `/search/results/people/?network=["F"]`. Caveat, that search is relevance-sorted (closest connections first), so a canned rapport message there can read oddly to people the owner actually knows. Do not blast it without owner sign-off.

- Profile deep-extraction (#about / #experience / .text-body-medium.break-words) returns empty.
  Cause. profile sections lazy-load and class names vary, and document.title gives the name but not the body.
  Fix. the connection-card headline usually carries enough (past companies, school, focus). If deeper detail is needed, scroll the profile first, or read a slice of `document.querySelector('main').innerText` instead of specific section selectors.

## Cleanup / messaging-review flow (--cleanup)

- Messaging thread list is virtualized like connections. Same fix: scroll the inner `.msg-conversations-container__conversations-list` scrollable ancestor to scrollHeight + mouse.wheel + PageDown, accumulate name/preview/time into a Map across steps. One long run pulled ~1200 rows (1204 unique). Need many iterations (stable>=6) and it still may exit before the very bottom, re-run / scroll more if you need older.
- Triage from the LIST alone (no thread open needed for first pass):
  - preview starting `You:` = owners message is last (no reply after). `You:`-absent = the other person replied last (skip, they responded).
  - preview containing follow-up language (following up / reaching out again / circle back / check in again / earlier message) = the owner already sent a MULTIPLE outreach. Those + `You:` last = the real REMOVE candidates.
  - preview like `Hi X, thanks for connecting! I came across...` = a SINGLE cold outreach = FOLLOW-UP candidate per the matrix, NOT remove.
- Date reality check. This account has NO history older than the current year (earliest ~ 3-4 months back). If asked to go back "1 year / to last August" and nothing that old exists, say so, do not fabricate candidates.
- Timestamps in the list are relative (`10:02 AM`, `Aug 3`, `Jul 16`) with NO year for current-year threads. A year only shows for prior years. Zero year-stamped rows = everything is this year.
- Thread OPENING to verify reply-count / seen is FLAKY here. The conversation cards have NO href (`a[href*="/messaging/thread/"]` returns null), so you cannot navigate by URL. The `#search-conversations` box: a plain `locator.click()` times out (actionability), and setting value via the React setter OR page.keyboard.type did NOT reliably trigger the filtered results (kept showing 0 results / stayed on the top thread). Clicking a visible card DOES open its thread in the right pane (URL becomes the thread id) and the left list stays, so the reliable read path is: scroll the list to bring the target card into the DOM, then in-page `card.click()`, then read the right pane. Thread-pane parsing works: count `.msg-s-message-group__name` groups, any name != Harsh = they replied; seen marker = `[class*="seen-receipt"]`.
- "Seen" is usually NOT visible for cold outreach (recipient read-receipts off). Per the owners own rule, multiple-outreach + NOT visibly seen = FLAG not remove. Tell the owner this up front, it makes the strict remove set small. On 2026-08-12 the owner chose to REMOVE multi-outreach + no-reply regardless of seen (skip the seen gate), capped at 50, randomized pacing.
- REMOVAL via Connections page (WORKING, confirmed 2026-08-12). `/mynetwork/invite-connect/connections/` has `input[placeholder="Search by name"]` and per-row `button[aria-label="More actions for <Name>"]`. Steps that work:
  1. Load the page FRESH each person (a stale search value garbles the query -> 0 results).
  2. `locator(searchInput).click({force:true})` then `page.keyboard.type(name)` (the React value-setter alone does NOT trigger the filter; real keystrokes do). Wait ~3s.
  3. Match the row by FULL normalized name as a substring of the aria-label (`al.includes('more actions for '+normFullName)`), NOT per-token (a token like "d" from "Zoe D." substring-matches everyone). Require EXACTLY ONE match, else skip (not-found / ambiguous same-name) to avoid removing the wrong person.
  4. `page.getByRole('button',{name:<exactAriaLabel>}).click()` to open the row menu (real Playwright click).
  5. `page.getByRole('menuitem',{name:/Remove connection/i})` (fallback `getByText('Remove connection',{exact:true})`), real click.
  6. THERE IS A CONFIRM STEP, AND IT IS SOLVED (owner-verified 2026-08-13, "Trishant Shukla" confirmed gone). Two traps cost a whole prior batch (0 of 35 removed):
     TRAP A -- the menu item "Remove connection" is a `div[role="menuitem"]`, NOT a `<button>`. Its visible text lives in a nested `<p>`/span, so `getByText('Remove connection',{exact:true})` or clicking the text node does NOT fire the handler (menuItemClicked reported true but nothing opened). CLICK THE MENUITEM ELEMENT ITSELF: inside page.evaluate, find `[...document.querySelectorAll('[role="menuitem"]')].find(e=>/^remove connection$/i.test((e.innerText||'').trim()))` and call `it.click()`.
     TRAP B -- the confirm dialog's destructive button is labelled "Remove connection" (NOT "Remove"). A regex of `/^remove$/i` matches only the "Cancel" sibling and misses it, so the confirm never gets clicked. Also the confirm is NOT an `.artdeco-modal`/`[role=dialog]` here (querying those returns null); it lives as plain page buttons. CLICK IT PAGE-WIDE: `[...document.querySelectorAll('button')].find(x=>/^remove connection$/i.test((x.innerText||'').trim()))` then `.click()`. The menu item is a div and the confirm is a real `<button>`, so scoping to `button` hits only the confirm, never the (already-closed) menu.
     WORKING SEQUENCE per person: goto connections fresh -> type name in Search by name -> click `More actions for <Name>` (real Playwright click) -> in-page click the `[role=menuitem]` whose text is "Remove connection" -> wait ~1.5-2.2s -> in-page click the `<button>` whose text is "Remove connection". Confirmed end-to-end. Do NOT trust automated present/absent verification (still unreliable, see below); owner confirms by hand.
  VERIFICATION IS UNRELIABLE. Do NOT trust the connections "Search by name" present/absent check to confirm a removal: results load slowly (false "absent") and reconnect SUGGESTION cards with the same name/"More actions" button reappear (false "present") -- one contact read absent then present minutes later. Confirm removals only by the owner checking manually, or by scrolling the FULL connections list once and diffing against the target names. Never claim a destructive action succeeded based on the automation's own in-page check; get independent confirmation first.
- REMOVAL via profile (unreliable here). Do NOT try to remove from the thread. Go to the persons profile: `https://www.linkedin.com/search/results/people/?keywords=<name>` -> take the first `a[href*="/in/"]` whose result text contains `1st` (verify the first-name token matches to avoid wrong-person) -> goto that profile -> verify `1st` on the top card + h1 name match -> click the More button (`button[aria-label*="More actions"]`, fallback text `More`) -> click the dropdown item whose text is exactly `Remove connection` -> click the modal button whose text is exactly `Remove`. Confirmed the More menu contains `Remove connection` for 1st-degree. Skip (never guess) if not 1st or name mismatch. Pace odd intervals, `r<0.2 ? rnd(15000,24000) : rnd(7000,14000)`.

## Tone failures (the ones the owner rejected repeatedly)

- Every message opening the same way + reciting the same bio + a "no agenda / genuinely just curious" line. Reads as a template and as if there is an ask. This got rejected multiple times.
  Fix. vary openers, drop the bio recitation, drop the reassurance filler, one genuine specific question, split into bubbles, start with "hey X hows it going". See voice-and-messages.md.

- Too polished / written-not-typed.
  Fix. lowercase, dropped apostrophes, comma splices, occasional "lol", fragments. Match the voice profile, not clean prose.
