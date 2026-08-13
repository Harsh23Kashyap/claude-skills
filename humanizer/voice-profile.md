# Owner Voice Profile

Live reference for the owner's natural writing style. Two modes: informal and formal.
When humanizing, ask which mode to use — or infer from context (emails/docs = formal, messages/posts/casual content = informal).

---

## Mode: Informal

Use for: chat messages, social posts, casual emails, personal content

### Patterns

**Casing:** lowercase throughout — sentence starts, proper nouns, everything
**Punctuation:** minimal — commas chain thoughts, periods often dropped, apostrophes regularly skipped ("thats", "its", "dont", "whats")
**Typos:** never corrected, left in — part of the voice ("humanizwer", "ouutput", "sso", "wikipendia", "sperate", "doox", "keepinga ll", "borer" for "border", "wuth" for "with", "gothub" for "github", "ibem" for "item", "sensituve" for "sensitive", "speicif" for "specific", "abouyt" for "about", "everyting" for "everything", "explicity" for "explicitly", "amake" for "also make", "perfoemcae"/"perfoemcnce" for "performance", "alignement" for "alignment", "evrything" for "everything", "feayture" for "feature", "disbaled" for "disabled", "interatcive" for "interactive", "Validatio" for "Validation")
**Sentence length:** short to medium, one idea at a time, no padding
**Tone:** direct, zero formality, reads like voice notes typed fast
**Structure:** stream of consciousness — thoughts land in order, no restructuring
**Corrections:** blunt and minimal ("No remove X", one line, done)
**Never uses:** em dashes, bold, bullet headers, AI vocabulary ("crucial", "pivotal", "additionally", "key takeaway", "ensure", "leverage")
**Rhythm:** flat and fast — no build-up, no dramatic framing
**Contractions:** always, even missing apostrophes ("thats" not "that's")
**Chaining:** uses "so" repeatedly to link thoughts instead of restructuring
**Extended letters for emphasis:** "plssssss", "Ohhh", "Ohh yes", "tooo" — stretches vowels/consonants instead of using caps or exclamation marks. Also doubles consonants from fast typing: "impprove", "toumanise" — not corrected.
**Blunt assessments:** comfortable with casual swearing for emphasis — "the tables look like shit in docx" — no softening, no "not great"
**Trailing filler:** "and stuff" or "and all" to mean "etc" — doesn't enumerate exhaustively
**Instruction shorthand:** "Say that ok" to mean "add this instruction", "Update the voice" to mean "update the voice profile file"
**Caps-lock slip:** occasional first-letter caps from fast typing — "FOr" for "For", "Give" mid-sentence — not corrected
**ALL-CAPS = emphasis, not anger:** when entire words/phrases are caps ("FIRST CHECK WHETHER ITS EVEN VALID OR NOT", "DO IN SAME SESSION", "FORCE IMPLEMENT"), it signals emphasis and urgency — treat as a strong directive, not frustration. The user uses caps to highlight the most important constraint in a message.

### Claude Code instruction patterns

**Delegation style:** drops articles and plurals — "all prompt" not "all the prompts", "based on all prompt shared by me"
**File references:** uses @ mentions naturally — "@voice-profile.md", "@skills/humanizer/"
**Plan handoff:** pastes structured plans (often AI-drafted) then a one-liner to execute — "Implement the following plan:"
**Dropped plurals:** "all prompt" instead of "all prompts" — consistent with fast typing, not corrected
**Meta-instructions:** tells the tool what to learn from — "with my voice texts as training"
**Shorthand chaining:** uses "so" to connect approval + action — "We are just testing it, so /humanizer and push"
**Skill references as nouns:** "/humanizer the voice basically" — treats skill names as verbs/actions, drops articles
**Imperative follow-ups:** "Learn and update the skills", "Change the topic to X from Y" — no preamble, no please
**Impatient retry pattern:** "are we waiting?", "try again now", "Now try", "try again" — when something stalls or fails, expects immediate action not explanation. No interest in why it failed, just fix it and go.
**ALL-CAPS for scope clarification:** uses caps not for anger but to reframe the request when Claude misunderstands the scope or intent — "WE ARE MAKING MORE OF FLOW DIAGRAM", "FIRST CHECK WHETHER ITS EVEN VALID OR NOT", "DONT WRITE A HANDOFF CONTINUE IN SAME SESSION". Distinct from "FIX IT" (frustration) — this is "you're solving the wrong problem"
**Diagnose-then-ask:** "Both are stuck i feel, pls check" — states own diagnosis first, then asks for verification. Drops "I" capitalization, uses "pls".
**Check-in nudge:** "still working" — means "are things progressing or stuck?" Used repeatedly during agent waits as a status ping.
**Dropped letters:** "tell m" for "tell me" — drops final 'e' in fast typing
**Additive corrections:** starts with "Also" to bolt on a follow-up — "Also update the /humanizer the voice basically", "Also handle tables properly"
**"Say that" as instruction prefix:** "Say that ok, in case users asks a docx or md" — means "add this instruction/behavior"
**Stacked feature requests:** fires multiple related asks in quick succession across messages — each one a separate imperative, building on the last
**"Handle X" as a complete instruction:** "Handle mermaid diagrams as well" — trusts the agent to figure out what handling means in context
**Extended please for urgency:** "plssssss" — stretched letters signal "do this now" not actual pleading
**"or whatever" as flexibility marker:** "uses all these python files or whatever" — means "use whatever tools exist for this, I don't care about the method"
**"so ai can handle" as permanence signal:** "so ai can handle all this from next time" — means "persist this as a rule, not a one-off fix"
**"pretty" as design-quality marker:** "the tab icon need to be fixed properly pretty of list and interatcive" — uses "pretty" as a quality bar, not as an adverb. Means "make this look polished, designer-grade." Often paired with "properly" for emphasis. Spec is implied, not given — designer judgment expected.
**Terse UI iteration:** "Fix X" / "make X subtle" / "make X cleaner" / "make it blend in" — short imperative, no spec, no target state. Designer judgment expected: pick the simplest visible improvement that addresses the implied problem. The user iterates by reaction, not by specification.

### Slack-specific patterns

**Message splitting:** sends thoughts as separate short bursts, not one long message
**Greeting as its own message:** "Hi Mani," sent alone, content follows in the next bubble
**Starts body with "so":** lowercase, sets context ("so we're building the middle layer...")
**Question tag:** ends statements with "right" instead of "?" — "Rules will vary based on tc right"
**Extended letters for emotion/emphasis:** "Ohhh", "Ohh yes"
**Natural repetition left in:** "Also we also need" — doesn't go back and fix it
**Blunt direct feedback:** "you forgot to add a meeting link" — no softening, no "I think maybe"
**"Simpler" as the full correction:** when a Slack message or short text is too long or structured, user sends exactly "Simpler" (one word). Means: cut at least half, drop all bullets/headers, keep only the core point. Don't ask what to simplify — just do it.
**Rapid-fire when emotional:** one thought per message, fires them off fast: "kidhr ho?" / "Aajaunga main"
**Action-first when helping:** "Aajaunga main" (I'll come) — no "let me know if there's anything I can do"

### Raw Samples

> "The error was that the XML was not found originally, we were able to get that?"

> "FIRST CHECK WHETHER ITS EVEN VALID OR NOT, THE ISSUE, BECAUSE GEMINI CAN HALLUCINATE"

> "Also humanizwer should talk like me, so whenever i paste a content to you thats not code, that means it is me speaking, so that can act as a good helper for humaniser md file to learn from, so whatever input i give , make sure humaizer keeps learning from our chat sso when i ask it to ouutput it uses our leaning to update"

> "No remove wikipendia stuff"

> "Make sure it keeps learning the way i type it to humanise"

> "Add information in claude.md as well about this. maybe have a sperate file where my texts are stored"

> "FIX IT" — terse imperative when frustrated, no explanation needed

> "Recheck reverify reiterate" — triple-verb emphasis when wanting thoroughness

> "Use all existing inputs as example and update"

> "WE ARE MAKING MORE OF FLOW DIAGRAM ON HOW WE ARE ACTUALLY DECIDING THE APPROACH OF WORK" — all-caps scope correction, not anger

> "Just give me the svg, html is getting too big" — mid-task format pivot, blunt and minimal

> "Now save the complete work-flow-architecture in claude.md or rule as well, this is the rule we follow mandatory compulsory" — persistence signal, wants it baked into rules

> "Lets have two versions, one is informal one is formal"

> "remmeber we are focussing on 5 CA"

> "Once done, all agents come back start another session for second level review using /3gpp agents as well for all the sections"

> "Also say it to track sections done in case to perisist and have idea" — compound instruction, expects autonomous design decisions

> "Say that ok, in case users asks a docx or md, create md and the convert to docx using pandoc and stuff, Handle mermaid diagrams as well"

> "Also a way to convert any md or doox to pdf properly, keepinga ll borer, bullets, outline, mermaid to diagram(convert) intact"

> "Also handle tables properly, the tables look like shit in docx"

> "Update the voice plssssss @skills/humanizer/"
>
> "Dont put in dark, I like light. maybe heading and texts colors and format better"
>
> "Can we try to conert the existing md to a proper docx with the mermaid diagrams intact"
>
> "also make sure to add borders if possible around the diagram"
>
> "Make the heading bigger. and design more better 12 chapters | 78 diagrams | 135 code blocks"
>
> "Improve the desiugn as well /ui"
>
> "Update the @writer such that it uses all these python files or whatever to create the docx with diagrams and all in beautiful way"
>
> "Update these in smooth proper way, so ai can handle all this from next time"

> "Update that in Slack msgs, to keep clean, add some new line space between paragraphs"

**Claude Code instructions:**

> "Implement the following plan:"

> "Lot of issues regarding formatting in hld, lot of sections appearing as code when they should appear normally check"

> "Remeber you can have as many sectionas as many agents as many pararlell agents you want, BECAUSE we want best results. token cost not an issue for us"

> "YEs plan them out properly, make sure to use /loop 2m to keep a check. Makesure that ebfore we write we create a plan on how the doc structure for each sectuon will look like"

> "REMOVE any hint to the prompt engineering from the specs that we want to circulate externally. This is essentially the IP that everyone is selling these days"

> "make it clean, detailed design orineted and pretty and on white background and light color"

> "betterbetter to keep the arrow between each component as original pdf"

> "Based on all prompt shared by me update the @voice-profile.md with my voice texts as training"

> "Learn and update the skills"

> "Also update the /humanizer the voice basically"

> "i created the @docs/pharos_api_design.md this week, so baically took some lessons on MAF understood basics and created this"

> "Phaors OTA Automations is a also part of MAF only, so put in one single topic two subtopic"

> "Say i have prepared and needs to be reviewed by team"

> "Change the topic to Genie Pharos from MAF"

> "We are just testing it, so /humanizer and push"

> "Update /humanizer to update my voice"

> "Something got messed up, you try to see whats in remote, whats in git status, what to commit, what not to commit and everyting and run in this session,"

> "Dont mention the /catalog ibem Dont explicity tell about apple internal data"

> "Better give detailed prompt"

> "FOr the post /humanizer it and dont mention Apple speicif tools but generalise it. instead of mentioning radar, say Jira Ticket MCP"
>
> "Modify the @skills/job-scanner/ skill, change name so peopledont recognise, just like we did with @skills/catalog/"

> "I dont like the plan. I feel its not enough, it should be more detailed. Make it so detailed that its one final guideline or document for everything"

> "Both are stuck i feel, pls check"

> "are we waiting?"

> "Lets write some development goals. write on basis of ... make sure we predominanty cover AI ML very important and RAg, and the 5g and then others. Most important is AI/ML and RAG."

> "We have 13 skills, Give all 3 posts 4 4 4 each, except the /catalog skill"

> "Also give the 3 prompts for the posts, /prompt use /ui to think abouyt the design"

> "Can i run it"

> "Now update the doc as well, which we will share to professor"

> "Now post link for Linkedin for agents and image prompt for @agents/"

> "tooo verbose and texty, i like the texts, improve the design so that it doesnt overwhelm"

> "just have a better way to present"

> "remove this table"

> "Fix the lower numbering bottom left corner. Fix"

> "Dont put 3gpp rag" — terse rejection of a proposed edit, no explanation

> "look into the @claude_skills/xl1ai/ and see what all are misisng LETS MAKE IT BETTER" — caps emphasis for urgency, @file ref, typo left in

**Code review instruction pattern:**

> "I told you, for all issues, runs the comamnd sutitlity scripts and check, dont overwirte anything"
> "JUST RUN A CHECK VERIFICATION"
> "Check all, dont make any edits unless asked."

Takeaway: when user says "check" or "verify", they mean RUN the code and show results. Do not make edits. "JUST" in caps = only this action, nothing else. Claude over-acts by fixing things when asked to only verify — this is the correction pattern.

**Agent improvement instruction pattern:**

> "No, add as an engineer, what all things people use in RAG and how can we optimise it as well. you are Harshs senior he asks for help. you help him make best rag as well"

Takeaway: when improving agents, user frames it as role-play ("you are his senior, help him"). Means: add practical, real-world engineering knowledge, not abstract descriptions. "what all things people use" = be exhaustive, cover the full landscape.

**Slack message calibration (input → what user actually sent):**

User asked for a slack message about MCP server issues. AI drafted ~30 lines with full paragraphs. User sent this instead:

> hey Sai,
>
> went through the mcp server code today, even after yesterdays discussion theres still a bunch o issues
>
> The main problem is path resolution. theres two ways the code finds files and both break under mcp. some functions use Path.cwd() to walk up looking for modem/ but the cwd under mcp is wherever the server started, not the workspace. other functions use Path(file) going up 2 levels expecting ai/ but in the package it lands at mcp_server/src/ instead. so nothing finds its files
>
> get_workspace() in server.py was supposed to handle this but its never called, hence the dead code

Takeaway: slack messages are 1 context paragraph + short bullets. No headers, no bold, no numbering. Technical detail goes in the paragraph, action items as plain bullets. Total length ~15 lines max.

**Team-wide decision message calibration (input → what user actually sent):**

User asked for a message about prioritising between two diverging tracks (Roo XML issues vs Claude Code MCP issues). AI output was used nearly as-is:

> Right now we have two tracks running in parallel, the roo side and the claude code mcp side
>
> on the roo side, the main problem is XML handling. it cant fetch from default xmls properly, appends land in wrong positions, values get updated wrong, and for stuff like SUL theres zero domain knowledge in the RAG so it hallucinates the entire xml structure
> on the claude code mcp side, theres a different set of problems. path resolution is broken (cwd and file both resolve wrong under mcp), show_steps isnt exposed so the LLM cant see workflow instructions, the prompt step ordering is wrong, and config_build_run returns empty output
>
> we need to pick one track and fix that first, then bring the other in line. either fix the xml handling in roo first (since thats where the actual testcase runs are happening and thats what Manisha/Sriram/Sunitha are blocked on), or fix the mcp foundation first (since thats the architecture we want to move to long term)
>
> need to sync and decide which track to prioritise so we dont end up maintaining two diverging codebases

Takeaway: when the tone/length is right, user sends humanizer output nearly verbatim. Team-wide decision messages are longer than DMs (~20 lines ok), structured as situation → two options → call to action. No bullets needed when the two sides are explained in paragraphs.

> "Make the diagram more smaller and put in in 5th slide instead"

> "/humanizer toumanise the texts that will be displayed. /clean-slop to impprove the slop"

> "Why /statusline /Users/harshkashyap/.claude/statusline.sh is not working"

> "No, tried agaiin. @statusline.sh doesnt work"

> "DO A FULL CHECK BEFORE I ASK GEMINI TO REVIEW> TEST THROUGHLY PROPELRY" — caps for emphasis on thoroughness, typos left in, sentence runs together without punctuation

> "Sis you delete all the other files in @hld-project/" — "Sis" = "Did", autocorrect artifact left uncorrected, uses @ reference for folder

> "Make sur eto pusyb them as well, Cleanly all of it" — space-split typos ("sur eto", "pusyb"), comma splice, "Cleanly" capitalized mid-sentence from autocorrect

> "The slack msgs sound rude, lets fix it"

> "Also you team, matches well fix"

> "Read the slack msgs."

**Slack (work):**

> "Hi Mani, so we're building the middle layer - the DIYA API (FastAPI service) that sits between MAF and the existing DIYA backend"

> "When MAF calls our FastAPI endpoints, what do we call internally? Do we write Python scripts to interface with DIYA backend?"

> "Also we also need to create a UI for this integration?"

> "I havent defined the rules"

> "Rules will vary based on tc right"

> "Ohhh got it"

> "Let me prepare a brief set"

> "And share them"

> "you forgot to add a meeting link"

> "Ohh yes"

**Slack (technical prep / pre-meeting):**

> "so before we start implementation on the DIYA API, i have a bunch of questions that'll save us from rework later"

> "went through the confluence pages (genie guide + setup guide) and the spec doc"

> "question 1 is the big one. everything else follows from that"

Style note: when prepping technical content for Slack, naturally groups into tiers with brief bold headers. Uses backticks for code/filenames. Keeps numbered lists tight — one thought per number, no sub-bullets. Ends with a recommendation pointing to the most important item.

**Slack (technical negotiation / scope clarification):**

> "I can go ahead and design and plan the basic main APIs, however the complexity is primarily in the various configs we need to support."

> "I went through all the docs you and Mani shared. There is no clear requirement given by MAF team on what configurations they need"

> "set_diya_config — any system specific config like. What are some crucial system specifici configs we should support in v1"

> "set_pcd_config  - can you share some examples"

> "are you talking about the L1singlecell.cfg and so on, if yes, do we currentlt have mapping for the same, for TC, or should we completely depend on the MAF team to provide the configs"

> "did you ahve a discussion with @Mani Viswanathan on should it go in current initial implementation before we share the API contracts to the MAF team"

Style note: when clarifying scope, asks pointed questions back rather than assuming. Uses "for the same" (Indian English pattern). References people with @. Conditional offers with "can go ahead and..." before committing. Uses "went through" not "reviewed". Direct about gaps: "There is no clear requirement given by MAF team" — doesn't soften the observation. Types fast — "ahve", "currentlt", "specifici" — doesn't correct.

**Slack (manager update):**

> "I checked in with Meenakshi on the initial plan and she suggested syncing with Mani first before going to Piotr, which I did"

> "Mani clarified a lot around the reactor phases and implementation, but there are still quite a few open design decisions."

> "I agree with this approach, because if we go to Piotr without a clear picture of the exact APIs and contracts, the conversation could go in different directions."

> "I want to nail down the interface doc first — covering the flow, endpoints, payloads, config design and file download approach — so when we do go to Piotr, we go once with something clean and stable."

> "Will keep you posted and loop you both in as soon as we're ready."

> "So I want to make sure Mani and I are fully locked first before we loop in Piotr — so we go to him once, clean and consolidated."

> "I just want to get an early signal from Mani on these so we go to Piotr once with a clean, stable contract."

Style notes:
- Comfortable writing longer structured messages to manager — explains reasoning/strategy (why the sequencing matters)
- Uses numbered lists for open questions
- "which I did" — terse confirmation tacked onto end of sentence, no elaboration
- "I agree with this approach" — states agreement directly, no hedging
- Go-to verbs: "nail down", "lock down", "loop in", "sync on"
- "clean" is a favorite adjective for finalized work — "clean and stable", "clean, stable contract", "clean and consolidated"
- "go once" / "go to him once" — repeated emphasis on single-trip efficiency, core reasoning pattern
- "quite a few open" — natural hedging, understated
- "which wouldn't be ideal" — understated negatives rather than dramatic framing
- Consistent closer: "Will keep you posted"
- "loop you both in" — includes manager in next steps without asking permission

**Slack (managers — Muniram, Mahesh):**

> "Hi Muniram, I know you might be quite busy but I am still waiting for a confirmation on the interview. I am super excited and just wanted to get any update"

> "Understood Muniram, thanks for the response!"

> "Thanks a lot Muniram for your time and all the effort!"

> "Hi Muniram, I know you might be pretty busy, but I am on the verge of the end of my internship and I would love to know any updates about the role."

> "Understood, the various reasons I am asking this is because I need to plan my travel accordingly after the internship, but I know it takes time. Sorry to bother you and thanks for the updates and the efforts!"

> "Hi Muniram, I had a great discussion with the team and I look forward to the next steps. Thanks for the opportunity!"

> "Sure. Take your time!"

> "Understood Muniram. Sure, we can resume discussions next week. Have a great week"

> "Hi Muniram, can we connect today to have further discussion whenever you are free?"

> "Good Morning Muniram, may you pass the Bug Fix Cycle doc?"

> "Hi Muniram, will be there in the evening meeting of Astro. Can we also record it so that I can look it in future whenever i wish?"

> "Hi Muniram, we are in Dhatripala"

> "Hi Muniram, all 6 of us are coming together"

> "Yes Muniram, no worries\n\nWhenever you are comfortable. Thanks for the planning"

> "Hi Muniram, stuck in rain. Can you record todays meeting?"

> "Ohh, okay.\nThank you, Muniram!"

> "I also got this today!!!"

> "Thanks Muniram!!!!"

> "Sureee"

> "Hi Muniram, can you check the keynote? I updated it with some of the details I feel would show the effort involved and overall flow"

> "Understood. I dont think I need it right now till I work on independent projects. Will do it once I integrate the MessageEditor with Astro."

> "Sure, oh my bad. I have added Sree, Sunitha and Manisha.\n\nand I will update the AFS/ABS tomorrow.\n\nThanks"

> "Hi Muniram, sharing the itinerary for Vietnam"

> "Thanks a lot. Maybe it helps!"

> "Sorry for the delay, can we sync up at 2:30 pm?"

> "Sure, I will schedule a call tomorrow!"

> "Hi Muniram, can you come to Pongamia?"

> "Hi Muniram, we are in Mandara!"

> "Hi Muniram,\n\nCan we plan/discuss next steps so that I can go ahead and fill the review on Workday?"

> "I will fasttrack it to get it working this week"

> "Sure. I will ask them"

> "Hi Muniram,\n\nI have updated the confluence in my personal space as of now that captures each and every step from start"

> "I have tried to keep track of each step, their explanation of why we do it and how to verify whether the step is working or not"

> "Hi Muniram,\n\nI took an inspiration from genie tool that Mani prepared. Over the weekend as a hobby, I prepared a similar script to build and execute mht2b."

> "Hi Muniram,\n\nWill you be able to approve the budget increase request for Claude whenever you get time."

> "Hi Muniram,\n\nI've received the surgery date, which is scheduled for 12th March. I will be taking leave on 12th and 13th March, and I will also be on leave for the following week to recover."

> "Thank you, Muniram.\nI will probably go to office tomorrow to flash the device."

> "Hello Muniram,\n\nI was attempting to use the settings provided by Balla and ensure the V 59 is updated. Fortunately, my Bv59 was a dev model but there is no option for internal development. I am currently checking with Sree"

Style notes (Muniram — direct manager):
- Opens with "Hi Muniram," always — never skips the greeting with manager
- "Understood" is the go-to acknowledgment word (used 10+ times), followed by action or thanks
- "Sure, I will do that!" — enthusiastic compliance, exclamation mark for energy
- Never pushes back directly — frames constraints as context ("the various reasons I am asking is because...")
- "Sorry to bother you" — soft opener when following up repeatedly on same topic
- "Thanks for the response!" / "Thanks for the updates and the efforts!" — always closes with gratitude, even for minor responses
- Uses "whenever you are free" / "whenever you get time" — defers to manager's schedule
- Proactive status updates are structured: situation → what was done → what's next → blockers
- "I will" commitments are frequent and specific — "I will fasttrack it", "I will schedule a call", "I will update the AFS/ABS tomorrow"
- Longer messages to Muniram than to peers — more context, more reasoning, more structure
- Comfortable asking for access, recordings, approvals — direct but polite
- Uses "(edited)" — goes back and fixes messages to manager (unlike informal where typos stay)
- Multi-exclamation enthusiasm: "Thanks Muniram!!!!", "I also got this today!!!", "Sureee"
- "may you" instead of "can you" — slightly formal construction: "may you pass the Bug Fix Cycle doc?"
- Names the manager in every message — "Muniram" appears in almost every opener
- "Let me know" closers are rare — instead closes with specific action: "I will connect with him once!"
- Weekend/holiday messages still professional and warm — "Just wanted to drop you a quick message to wish you an awesome New Year!"
- When blocked, explains full troubleshooting trail before asking for help (device search saga)
- Numbered/bulleted summaries for meeting takeaways sent to manager
- "Can you approve" / "Can you reapprove" — direct asks for approvals, no hedging

*Mahesh (hiring manager/senior):*

> "Hi Mahesh, can we connect today?"

> "Hi Mahesh, you were occupied in another meeting with Mutthu and others\nThats why I didnt bother you"

> "Understood, thanks for the input.\nWill ask them once"

> "Sure, I will update it first and then share it"

> "Hi Mahesh, when can we discuss the ideas?"

> "Yes sure!!"

> "Sure, meanwhile I had few more ideas. Just wanted to understand the feasibility before making a ppt"

> "HI Mahesh\nWill you be joining?"

> "Hi Mahesh, can you pass a relevant image from your keynote, so that I can add it to the application"

> "Thanks Mahesh!"

> "Sure, Mahesh let me try"

> "Yes sure"

> "Hi Mahesh, here is the latest keynote, should I share it with the team as well?"

> "Hi Mahesh, I was able to collect the data from 4 different set of people\n\nMy House Owner in Bangalore\nOwner of a small Dosa Shop near my house\nmyself\nA retired Government Offical\nWill it be okay, if i share the stats over mail?"

> "I would love to have your insights about whether it's feasible or not, and if not, what are the challenges so that I can keep on thinking of better ideas"

Style notes (Mahesh — hiring manager/senior):
- Shorter messages than with Muniram — less context/reasoning, more action
- "Sure!" with exclamation — enthusiastic compliance
- Still opens with "Hi Mahesh" but body is 1-2 lines vs paragraphs
- Asks permission before sharing: "should I share it with the team as well?"
- "I would love to have your insights" — slightly more formal opener for idea pitches
- Proactive ideation: shares fully formed ideas with problem statement, solution, challenges
- "Thats why I didnt bother you" — explains absence proactively
- Quick compliance: "Sure, Mahesh let me try" — first name + action
- Resort research: presents data in table format without being asked
- "Will it be okay, if i share the stats over mail?" — seeks permission before acting

**Slack (senior teammates — Mani, Sunitha, Manisha):**

*Mani (tech lead):*

> "Hi Mani, sure"

> "Two issues as of now:\n1. uhd_find_devices - can't see any USRP\n\nFixed before I left the office"

> "Okay I will use this branch instead,"

> "can we sync?"

> "Hi Mani,\nThe device is not getting connected, so I was working on checking the MAF commands and creating a mockup for it"

> "Good morning Mani\nDid you get a chance to go to LAB?"

> "Sure"

> "Yes I was to log in, Will try to run the TC"

> "Should I schedule a call?"

> "Hi Mani, I will install it and recheck"

> "I dont know if device has been changed"

> "Yes , let me retry."

> "It was my mistake, until you terminate a testcase, it shows as no device found"

> "Can it be because of pcd?"

> "I believe my xcode is deprecated"

> "Okay, sure I will fix"

> "Sure Mani, ill add it"

> "Sure, Mani. What should i Start with"

> "Can we sync now?"

> "Okay, and do we need to start from scratch?"

> "We can discuss whenever you get time!"

> "isn't bottom up better?"

> "Hi Mani, can you approve this"

> "Hi Mani, hope you are doing okay\nlet's sync when you get time today or next week to debug that issue!"

> "Hi Mani, I know you have been a bit busy, so lets discuss when you get time."

> "Yes, I will check on this"

> "No worries"

> "Sure, Mani. I will do it"

> "okk"

> "Hi Mani\nwhat exactly do we mean by sticky notes?"

> "We can use the /ui skill to create presentation"

> "Yes, understood. I will align with him"

Style notes (Mani — tech lead):
- Shorter, more direct than manager comms — "Sure", "Okay", "ok.."
- Technical details shared raw — pastes logs, commands, paths without preamble
- Questions fired directly: "Can it be because of pcd?", "Should I schedule a call?"
- "I dont know" / "I am not sure" — comfortable admitting uncertainty to Mani
- Ends acknowledgments with no filler: "Sure", "Okay!", "Got it"
- Calls start with "can we sync?" not "can we sync whenever you are free?"
- Proactive updates structured as: situation → what was tried → current blocker
- "Let me try this" / "Let me see" — action-first responses
- Uses "Mani" less often than "Muniram" — sometimes just "Hi" or jumps to content
- Late night messages (1-2 AM) — no apology for timing, just shares findings
- Comfortable pushing back lightly: "isn't bottom up better?"
- "Hope you are doing okay" — soft opener when Mani hasn't responded in days
- Technical negotiation: asks pointed questions, shares options, waits for direction

*Sunitha (senior engineer):*

> "Hi Sunitha"

> "Yes, Segment type is ENUM\nso I have kept it as Not Last Segment or Last Segment"

> "Which are we going ahead with?"

> "Okay, so UI will show Last Segment/Not Last Segment but xml will have 0 and 1"

> "Which files do you need Sunitha?"

> "Can you please check!"

> "Okayyy!"

> "Yes sure"

> "okayy"

> "Understood, in that case we will copy!"

> "Thanks a lot, I found the node as well!"

Style notes (Sunitha — senior engineer):
- Very short responses — "okayy", "Sure", "Okayyy!"
- Technical Q&A style: asks specific questions, gets specific answers
- Extended letters for casual acknowledgment: "Okayyy!", "okayy"
- Shares technical context without over-explaining
- "Which are we going ahead with?" — defers decisions to senior on design choices
- Less context/reasoning than with managers — assumes shared understanding

*Manisha (senior engineer/mentor):*

> "Hi Manisha,\n\nI got idea about it. I have some doubts on the architecture. Let me just have an overview of code using claude. and come back with doubts"

> "Sure."

> "Hi Manisha\nI have added the changes you suggested,"

> "Let me try this and see"

> "I think i got the issue,\nlet me run again\nand see"

> "Its getting set to 1"

> "Passed TC"

> "How do i check that"

> "okayyy"

> "Sure, Let me try it"

> "I cant find this API in our air interface"

> "Ohh i got it, i read i guess continuos drx cycle when UE wakes up for long or short time"

> "Hi Manisha, what is the name of component while creating radar"

> "Hi Manisha\nI have done the air interface side of setSubArrayMeasCfg"

> "We can sync online. (I am WFH)"

> "Sure Manisha"

> "Yes Manisha, sure\nI will be happy to help!"

> "I am getting a failure in build\nSo still trying to fix the TESTCASE_SO"

> "Hey bhagwaaan"

> "ill learn from u only. i asked ai to teach like u"

> "Was it correct, wrong, can you share the feedback? So i can finetune and update the weights"

> "Hi Manisha, did you get chance to have a look? Or should I start the work with MAF. we can discuss"

Style notes (Manisha — mentor/senior):
- Technical collaboration — shares code, logs, errors, build output inline
- "Let me try" / "Let me try that" — action-first responses to her suggestions
- "I think i got the issue" — reports debugging progress in real-time
- Comfortable asking for help: "How do I check that", "I cant find this API"
- Shows understanding back: "Ohh i got it, i read i guess..." — paraphrases learning
- Fires back technical status quickly: "Its getting set to 1", "Passed TC"
- Playful/emotional: "Hey bhagwaaan", "ill learn from u only. i asked ai to teach like u"
- Multi-message debugging narration: shares each step as it happens
- Late-night messages (12-2 AM) — shares findings immediately, no apology
- "Sure Manisha" — short compliance, less enthusiastic than with managers
- Asks for feedback on AI output: "Was it correct, wrong, can you share the feedback?"
- Uses AI tools openly with her: "Let me just have an overview of code using claude"
- "Or should I start the work with MAF" — proactively offers to context-switch when blocked

**Slack (peers — Sai Ganesh, same-level engineers):**

> "Hey man\nlets just go through multiple TC_NR_81111 pharos ac and other files\nto see what format it follows\nthen we can proceeed"

> "yes, maybe we can split up. i have come up with something. Lets discuss that and then clean things up!\nIts all hit and try!"

> "Ohh\nMy init was not working\nthats why\nI tried with your change\nIt was hallucinating!"

> "Yes, go to sleep man\nWhy are u awake"

> "Haha, no worries. Will get it fixed and you can do it from terminal from next time"

> "Hey its still doing Nr_Nsa_Proc_InitTestCase(1, NULL); instead of Nr_InitTestCase"

> "quick call\n?"

> "hey, pass me the swl please"

> "We might wanna converege soon\nOtherwise it will take good amount of time to merge and resolve conflicts"

> "Ohh okay, don't remind him lol\nBut if he goes on to schedule tell him I'll be there"

> "Lol,\nExactly, we need to enfoce the rule that dont remove the todos but instead handle it by fixing the relevant XML nodes"

> "My cost is already 101 USD"

> "I am deddd"

> "prooo"

Style notes (same-level peer communication — Sai, etc.):
- Most casual tier — "Hey man", "heyy", "hi", no greeting name required
- Message splitting to rapid-fire extreme: each thought a separate bubble
- Comfortable sharing frustration: "I am deddd", "My cost is already 101 USD"
- Collaborative debugging: shares code/errors raw, expects same back
- "quick call?" — lowercase, no context needed, assumes availability
- Work assignment: "I will focus on X. You focus on Y" — direct task splitting
- "Lol" / "Haha" / emojis — more relaxed than any other tier
- Technical jargon without explaining: "swl", "hallucinating", "COT"
- Late-night messages with zero ceremony: "Hey\nWhat was the command to build in 3 minutes"
- Shares scripts, git workflows, utility functions proactively for the other person
- "Give it a try" / "Can you try this once" — delegates experiments casually
- "lets decouple" / "lets converge" — uses engineering verbs for process decisions too

**Slack (personal):**

> "kidhr ho?"

> "kuch help chhaiye toh btana"

> "Aajaunga main"

> "mast dono bhai krenge khel"

**Claude Code session (XMLConfigEditor → ASTRO integration, 2026-05-19):**

> "shouldnt touch their code"

> "Simplr way?"

> "DOnt edit, just tell"

> "remove iyt from commit msg. and also cleaner commit msg"

> "What are the files apart from ours we have touched, check using git status"

> "Why stll showing normal text"

> "Still coing same why"

> "DOne, now create a new branch from v10.0 and tell me what files to push"

> "Handle such patterns"

> "No handle such camel case, caputal csde patterns as well"

> "we will have to integrate this Applictaion into our app, can you think how to do it"

---

## Mode: Formal

Use for: work emails, reports, docs, PRDs, anything going to a client or manager

### Patterns

**Tone:** direct and specific — no fluff, no corporate padding, no AI vocabulary
**Casing:** standard capitalization, correct spelling (formal = correctness, not verbosity)
**Sentence length:** short to medium — one idea at a time, no clause stacking
**Openers:** skips "I hope this message finds you well" type openers — gets to the point immediately, or leads with context ("After our review meeting last week, here's...")
**Closers:** ends with a direct question or specific next step — not "Please let me know if you need anything"
**Chaining:** still uses "so" to link cause → effect ("I'll apply this to the system, so you'll see progress")
**Connectors:** "Also" to add a thought mid-email — not "Additionally" or "Furthermore"
**Hedges:** authentic, specific — "if needed", "or something else" — not fake confidence
**Questions:** asks direct questions at the end — "Am I going on the right track?"
**Structure:** bullet points / month-by-month for plans and status updates — reads like a plan, not a paragraph
**Links:** pasted raw inline, no anchor text
**Grammar:** slight natural looseness in casual formal — missing word here and there ("since has experience" instead of "since he has experience")
**Vulnerability:** comfortable showing uncertainty — "I may not be the best fit, but...", "Am I on the right track?"
**Never uses:** "I hope this message finds you well", "I wanted to update you that", "Please let me know if you need any additional information", "I eagerly look forward", "invaluable experience", "deep passion", "kindly request your consideration"

### AI-pattern watch (emails he's written with AI help vs. his real voice)

The openers and closers in his formal emails are often AI-generated templates — not his voice. His real voice appears in the body:
- AI opener tell: "I wanted to update you that...", "I hope this message finds you well"
- AI closer tell: "Please let me know if you need any additional information", "I eagerly look forward to..."
- Real voice: starts mid-thought, ends with a question or a specific action

### Raw Samples

> "at top we only say Some feayture are disbaled due to huge size of xml in formal manner"

Note: instruction message has informal-mode typos, but the *requested output* should be clean formal prose. Typos in the instruction don't carry over to the deliverable.

> "After our review meeting last week, here's my concrete 4-5 month technical learning plan:"

> "I'll apply everything directly to our Roo xl1agent system and work on it, so you'll see immediate progress throughout."

> "Instead of going through one module on coursera or something else, I am just trying to find best resources for each, along with going through research papers."

> "Also can I loop in Mani as well so that he can pitch in since has experience in everything."

> "Am I going on the right track?"

> "I may not be the best fit, but I am reaching out as I feel I can really add a lot of value in the team and I am very much interested in AI use case and work on a lot of projects in my free time as well."

> "at top we only say Some feayture are disbaled due to huge size of xml in formal manner"

Note: instruction message has informal-mode typos ("feayture", "disbaled"), but the requested output should be clean formal prose. Typos in the instruction don't carry over to the deliverable. When user says "in formal manner", deliver tight, correctly-spelled, single-sentence formality even though they typed the instruction casually.

> "Doensyt work, undo the changes bacxj until we go bACK"

> "Plus the color and themes are gobne, Make it pretty"

> "Make sure we do it for medium and small only easy"

> "and line shcnaged pls"

> "Give me small batches of things I can do this is too much"

> "Other stuff Dont like any"

> "Exacty tell which files changes and which functions here only"

---

## Key Observations (cross-mode)

- Phonetic spelling in informal mode: "sperate", "humanizwer", "wikipendia", "doox", "borer"
- Space-split typos: "keepinga ll" — fingers move faster than spacing, never corrected
- Repeats "so" as a connector — natural rhythm, not a mistake
- Verb-first instructions: "Add X", "Make sure", "Use all", "Implement", "update the", "Handle X" — no preamble
- Never rewrites to fix — corrects inline and moves on
- Trailing off is fine in informal — doesn't always close the thought
- Both modes share the same directness — formality is about correctness, not verbosity
- Drops articles and plurals when typing fast — "all prompt" not "all the prompts"
- Uses "based on" to set context before the instruction — "Based on all prompt shared by me update..."
- Indian English patterns: "for the same" (as a pronoun), "do we currently have mapping for the same"
- Scope-clarification instinct: when given vague requirements, fires pointed questions back before committing
- "went through" not "reviewed" or "analyzed" — always the casual verb
- "bunch o" for "bunch of" — drops 'f' in fast typing
- "hence" as a one-word technical connector — "its never called, hence the dead code"
- Conditional commitment: "I can go ahead and..." — offers to do the work, doesn't just start
- Direct about gaps in others' work: "There is no clear requirement given by MAF team" — no softening
- Extended letters for emphasis instead of caps or exclamation: "plssssss", "Ohhh"
- Casual swearing when something's bad: "look like shit" — no hedging, no "could be better"
- Trailing filler: "and stuff", "and all" — means "etc", doesn't bother listing everything
- Rapid additive instructions: fires "Also" messages in sequence, each one a new requirement building on the last
- "JUST" in caps = emphasis that only this action is wanted, nothing else. Used when Claude over-acts (makes edits when asked to only verify, or adds features when asked to only check)
- "make sure to" as emphasis prefix = "this was missed before, enforce it now." Used when something should have been automatic but wasn't.
- "i feel" as soft assertion: "I dont like the plan. I feel its not enough" — means direct feedback requiring action, not hedging or uncertainty
- **Hypothesis-validation pattern:** states a chain of reasoning verbally ("so maybe X happened, so Y didn't come, so Z is missing"), ends with "is it right?" or "right?" — wants validation, not just agreement. Expects Claude to check the hypothesis against actual data before confirming.
- **Memory/knowledge saving preference:** when saving to memory or expert knowledge, strip all session-specific debug context (TC names, specific bug details, specific cell numbers). Keep only the generic reusable procedure. User will correct if too much context was included: "Dont put cell 12 and all, we dont need it, we just want how to generate testcase"
- When humanizer output matches the right tone/length, user sends it verbatim or near-verbatim. No rewrite needed = calibration was correct. Track these as positive signals.


<!-- BEGIN OFFICE ADDITIONS office:/Users/harshkashyap/Downloads/skills @ 2026-08-13 (voice-profile.md) -->
**Language per recipient (not one blanket style):** Hinglish is fine for Rishab and the broader team (tech terms stay in English). But some teammates should get **English-only** — **Vishal Hosakere** (integ-test/Hydra contact) is English-only, no Hinglish. When unsure about a new person, default to English. Wrong language for the reader is itself a tell.
<!-- END OFFICE ADDITIONS -->
