---
name: humanizer
version: 5.0.0
description: |
  Remove signs of AI-generated writing from text. Use when editing or reviewing
  text to make it sound more natural and human-written. Combines Wikipedia's
  WP:AISIGNS field guide (WikiProject AI Cleanup, updated June 2026) with
  stylometric/NLP research on perplexity, burstiness, TTR, Flesch-Kincaid, and
  function-word distributions. Covers 200+ patterns across 4 severity levels,
  model-specific accents (GPT-5, Claude 4.6, Gemini, DeepSeek R1, Grok), and
  evaluator perspectives (admissions, hiring, editorial, grants). Includes
  myth-vs-reality table, code-switching awareness, and domain-specific rubrics.
allowed-tools:
  - Read
  - Write
  - Edit
  - Grep
  - Glob
  - AskUserQuestion
---

# Humanizer: Remove AI Writing Patterns (v5)

Identify and remove signs of AI-generated text. Make writing sound like a specific human wrote it, not like an LLM assembled it. Evidence base: Wikipedia WP:AISIGNS, stylometric studies on perplexity/burstiness/TTR, reader-perception research, and practitioner reporting from editors, recruiters, and admissions officers.

## Usage

```
/humanizer                         # humanize selected/pasted text (asks for mode)
/humanizer --slack                 # optimize for Slack messages
/humanizer --email                 # optimize for email
/humanizer --doc                   # optimize for documentation/articles
/humanizer --code                  # clean code comments, docstrings, commit messages
/humanizer --linkedin              # optimize for LinkedIn posts
/humanizer --academic              # optimize for papers, theses, SOPs, LORs
/humanizer --resume                # optimize for resumes, cover letters
/humanizer --scan <path>           # scan file/dir for AI tells without rewriting
/umanizer --chunks                # show changes as numbered chunks for accept/reject
/humanizer --myths                 # show myth-vs-reality table only
/humanizer --stats                 # explain perplexity/burstiness/TTR metrics
/humanizer help                    # show modes and what this skill does
```

## Help Handler

If the user's input is `help` or `/humanizer help`, print this and stop:

```
/humanizer — AI Writing Pattern Remover (v5)

Detects 200+ AI writing patterns across 4 severity levels, plus model-specific
tells for GPT-5, Claude 4.6, Gemini, DeepSeek R1, and Grok. Backed by Wikipedia
WP:AISIGNS, stylometric research, and reader-perception studies.

MODES
  (default)       Auto-detects medium, asks if unclear
  --slack         Short, direct, casual. Max ~15 lines. No bullet overuse.
  --email         Professional but human. Cut the corporate filler.
  --doc           Technical documentation. Remove promotional inflation.
  --code          Comments, docstrings, commit messages, PR descriptions.
  --linkedin      Professional social. Remove AI-obvious patterns.
  --academic      Papers, theses, SOPs, LORs. Watch hedging and "fractal summaries."
  --resume        Resumes, cover letters. Heavy on buzzword detection.
  --scan <path>   Scan file/dir for AI tells — report only, no rewrites.
  --chunks        Show changes as numbered chunks for accept/reject.
  --myths         Show myth-vs-reality table only.
  --stats         Explain perplexity/burstiness/TTR metrics.

SEVERITY LEVELS
  CRITICAL        Instant AI tells — fix these first (em dashes, AI vocab, sycophancy)
  HIGH            Strong signals — most readers notice (significance inflation, -ing phrases)
  MODERATE        Suspicious patterns — editors catch (rule of three, false ranges)
  MINOR           Stylistic preferences — polish (title case, bold overuse)

CONFIDENCE LEVELS (per indicator)
  H = Proven by NLP/stylometric data
  M = Strong expert consensus + practitioner reporting
  L = Anecdotal but commonly observed

OUTPUT
  Quick mode:     Just the final rewrite (default)
  Detailed mode:  Draft + audit + final with change summary
  Chunks mode:    Numbered changes for selective accept/reject
  Scan mode:      Per-file scores + ranked list of tells
```

---

## Mode Detection

Parse flags first. If no flag, use `AskUserQuestion`:

```
header: "Medium"
question: "What kind of text is this?"
options:
  - Slack message — short, casual, direct
  - Email — professional but human
  - Documentation — technical, informative
  - Academic writing — paper, thesis, SOP, LOR
  - Code — comments, docstrings, commits, PRs
  - Resume/Cover letter — corporate, HR-targeted
  - LinkedIn post — professional social
  - Other — something else
```

---

## Step 0: Style Calibration

Before rewriting anything:

1. **Read voice-profile.md** — always. Located at `/Users/harshkashyap/Documents/Voice_Profile/voice-profile.md`. Calibrate to the user's actual writing patterns.
2. **Scan recent conversation** — read the last 5-10 user messages in this session. Note: sentence length, vocabulary level, formality, use of contractions, humor, directness. This is more current than the voice profile.
3. **Cluster, don't cherry-pick** — one tell alone proves nothing. Fix clusters of patterns; don't swap "delve" for "explore" and call it done. Surface fixes can hide deeper problems (vague claims, missing specifics).
4. **Detect domain expectations** — a clean essay from a 17-year-old is suspicious; a clean essay from a copyeditor is expected. Always anchor judgments to what the writer's profile predicts.
5. **Set length target per medium:**

| Medium | Target Length | Style |
|--------|--------------|-------|
| Slack | 3-15 lines max | Direct, casual, contractions, no bullets unless listing items |
| Email | 1-3 short paragraphs | Professional but warm, one clear ask per email |

6. **Respect a user-marked "verified" structure.** If the user says things like "we have verified it", "keep this structure", "I want to keep the original structure", or invokes `/clean-slop` after a humanizer pass — they have already optimized the paragraph order, length, and emphasis. Do not restructure, reorder, or "improve" the structure. Only do AI-pattern removal inside the existing structure. Treat the user's structure as the constraint, not a starting point to optimize. The user often uses "Just [verb]" + `/clean-slop` as a slash-equivalent for this exact scope.
| Documentation | As needed | Precise, specific, no fluff, sentence-case headings |
| Code comments | 1 line preferred | Only the WHY, never the WHAT |
| Commit messages | 1 sentence + optional body | Imperative mood, under 72 chars |
| LinkedIn | 8-20 lines | Conversational but polished, no AI cliches, has a point |
| Academic | As needed | Disciplined, hedged where appropriate, no fractal summaries |
| Resume | 1 page | Concrete metrics, action verbs, no buzzword salad |

---

## Severity Levels

Fix patterns in this order. Critical patterns make text instantly recognizable as AI. Confidence per indicator: **H** = stylometric/NLP evidence, **M** = expert consensus, **L** = anecdotal.

### CRITICAL — Instant AI tells (fix first)

These alone will make a reader think "AI wrote this."

| # | Pattern | Signal | Fix | Conf |
|---|---------|--------|-----|------|
| 1 | **Sycophantic tone** | "Great question!", "Absolutely!", "I hope this helps!" | Delete entirely | H |
| 2 | **AI vocabulary cluster** | "delve", "landscape", "tapestry", "underscore", "foster" | Replace with plain words | H |
| 3 | **Em dash overuse** | More than 1 em dash per 500 words, especially for negative parallelism | Replace with commas, periods, or parentheses | H |
| 4 | **Knowledge-cutoff disclaimers** | "As of my last update", "based on available information" | Delete or replace with specific dates/sources | H |
| 5 | **Collaborative artifacts** | "Let me know if you'd like...", "Here is a..." | Delete entirely | H |
| 6 | **Emojis as structure** | Emoji + bold header + colon pattern | Remove emojis, convert to prose | H |
| 7 | **Chatbot correspondence paste** | "I hope this helps", "Would you like...", "Of course!", "Certainly!" | Delete — meant for the user, not the deliverable | H |
| 8 | **Placeholder / template text** | `[Your Name]`, `INSERT_URL`, `2025-XX-XX`, "Below is a detailed overview" | Fill in, delete, or rewrite | H |
| 9 | **"Here's" / thinking openers** | "Here's what I found:", "Let me break this down" | Delete opener; start with content | H |
| 10 | **"Imagine a world where..."** | Futurist opening | State the actual claim | M |
| 11 | **Pedagogical tone** | "Let's unpack this", "Let's break this down", "Think of it like..." | Drop the teacher-to-student dynamic | M |
| 12 | **"Delve" / "delving"** | Statistically proven spike post-2022 | Replace with "explore", "look at", or restructure | H |
| 13 | **"Testament to"** | "stands as a testament to", "a testament to her legacy" | Use "is" or "proves" | H |
| 14 | **"Tapestry" (metaphorical)** | "rich tapestry of human experience" | Replace with concrete noun | H |
| 15 | **Overuse of "robust"** | Replacing "strong" or "effective" | Use the plain word | H |

### Memory files (CRITICAL scope)

In memory files specifically — `~/.claude/memory/`, `~/.claude/skills/*/SKILL.md`, `~/.claude/CLAUDE.md`, `~/.claude/projects/*/memory/`, project `CLAUDE.md`, and any `INDEX.md` or note file — the following punctuation is a strong AI tell and degrades grep searchability: **em-dashes** (—), **semicolons** (;), **right arrows** (→), and **curly quotes** (' " "" ''). Use hyphens, periods, and straight quotes instead. This rule is stricter than for prose because memory entries are scanned, grep'd, and read by both humans and tools; AI-flavored punctuation accumulates as noise.

### HIGH — Strong signals (most readers notice)

| # | Pattern | Signal | Fix | Conf |
|---|---------|--------|-----|------|
| 16 | **Significance / legacy inflation** | "pivotal moment", "marks a shift", "reflects broader", "indelible mark", "evolving landscape" | State the fact; drop the commentary on importance | H |
| 17 | **Superficial -ing phrases** | "highlighting...", "underscoring...", "emphasizing...", "reflecting...", "contributing to...", "fostering..." | Delete or rewrite as a plain sentence | H |
| 18 | **Promotional / travel-guide tone** | "vibrant", "nestled", "rich heritage", "natural beauty", "in the heart of", "boasts" | Replace with specific, neutral detail | M |
| 19 | **Vague attributions** | "Experts argue", "Observers note", "Industry reports suggest", "several sources" (with one cite) | Name the source or delete | H |
| 20 | **Copula avoidance** | "serves as", "stands as", "features", "offers" (instead of "has") | Use "is", "are", "has" | H |
| 21 | **Negative parallelism** | "Not just X but Y", "It's not X, it's Y", "no X, no Y, just Z" | State Y directly | H |
| 22 | **Generic conclusions** | "In summary", "In conclusion", "The future looks bright", "exciting times ahead" | End with a specific fact or next step | H |
| 23 | **Over-attribution of notability** | Listing outlets by name to prove importance; "independent coverage", "active social media presence" | One cite with context, or cut | M |
| 24 | **Ecosystem / conservation padding** | Generic ties to "broader ecosystem" or status when unknown | Keep only verified, specific claims | M |
| 25 | **Knowledge-gap speculation** | "While details are limited...", "maintains a low profile", "likely supports..." | Delete speculation; say what's unknown or cite | M |
| 26 | **"Despite its challenges" formula** | Mechanical pivot from praise to challenges then vague optimism | Specific challenges only; no template ending | H |
| 27 | **"Future outlook" unprompted** | Appending predictions to historical or static topics | Cut unless asked | M |
| 28 | **"Fractal summaries"** | Intro previews, body says, conclusion recap — at every section | Trust the reader's memory once | H |
| 29 | **Symmetrical paragraph lengths** | All paragraphs same length, same structure | Vary dramatically | H |
| 30 | **Uniform sentence rhythm** | 15-25 word sentences with no burstiness | Mix short punches with long tangents | H |
| 31 | **Mechanical transitions at paragraph starts** | "Moreover,", "Furthermore,", "Additionally,", "However," | Cut or move inline | H |
| 32 | **"It is important to note"** | Filler transition to introduce a point | Delete | H |
| 33 | **"Not only... but also"** | Overused grammatical structure for emphasis | Pick one or restructure | M |
| 34 | **Whether... or... balance framing** | Forced dual perspectives on every point | Take a stance or omit | M |
| 35 | **Bold-term numbered lists** | "1. **Speed** — faster\n2. **Quality** — better" | Prose or plain list | H |
| 36 | **Markdown bullets with bolded labels** | "**Scalability:** The system is designed..." | Plain bullets or prose | H |
| 37 | **Curly quotes in plaintext** | "..." and '...' in Slack/code/GitHub | Straight ASCII quotes | L |
| 38 | **Hyper-fairness / refusal to take a stance** | Always presenting both sides, never committing | Take a position | H |
| 39 | **Tricolon abuse** | "innovative, intuitive, and impactful" or three parallel short phrases | Use the count that fits | H |
| 40 | **"Ultimately" / "Overall" as transition** | Compulsive summarizing of short passages | Cut | M |
| 41 | **"Navigate" / "navigate the complexities"** | Corporate verb for "deal with" | Use plain verb | M |
| 42 | **"In today's fast-paced world"** | LLM cliché opener | Delete | H |
| 43 | **"Dramatic countdown"** | "Not a bug. Not a feature. A fundamental design flaw." | One clear statement | M |
| 44 | **False ranges** | "from X to Y, from A to B" | List items normally | M |
| 45 | **Dangling participial phrases** | "...highlighting its legacy in the modern era." | Restructure | M |
| 46 | **"Over the years" / "In recent years" throat-clearing** | Time-filler before a point | Cut | M |
| 47 | **"Stands as a reminder"** | Copula avoidance + inflation | Use "is" | M |
| 48 | **"Multifaceted"** | Catch-all descriptor for "complex" | Use specifics | M |
| 49 | **"Pivotal" / "Crucial role"** | Significance inflation | Use "important" or restructure | H |
| 50 | **"Underscores" / "highlights importance"** | Superficial -ing analysis | Delete the clause | H |

### MODERATE — Suspicious patterns (editors catch)

| # | Pattern | Signal | Fix | Conf |
|---|---------|--------|-----|------|
| 51 | **Rule of three** | "adjective, adjective, adjective" | Use the count that fits; don't force three | M |
| 52 | **Elegant variation** | Synonym cycling to avoid repeating a word | Pick one term; repeat it naturally | M |
| 53 | **Filler phrases** | "In order to", "It is important to note that", "Due to the fact that", "worth noting" | Compress: "To", "Also", "Because" | H |
| 54 | **Excessive hedging** | "could potentially possibly be argued that" | Commit or remove | M |
| 55 | **List-title-as-entity leads** | "List of X is a curated compilation..." | Natural lead: what the list contains | M |
| 56 | **"Concrete" in arguments** | "concrete evidence", "concrete examples" | Be specific instead of meta about evidence | M |
| 57 | **Didactic disclaimers** | "It's important to note", "crucial to remember" | Delete or fold into one factual caveat | M |
| 58 | **Hedged certainty** | "I believe this is correct", "If I'm not mistaken" | State directly or cite source | M |
| 59 | **Progressive narration** | "First, let's...", "Now let's move to...", "Finally..." | Present without journey narration | M |
| 60 | **Nested bullet syndrome** | 3+ indent levels for one idea | Flatten to prose or max 2 levels | M |
| 61 | **Transition signposting** | "Moving on to...", "With that in mind..." | Delete | M |
| 62 | **Exhaustive enumeration** | Every edge case when 2 examples suffice | Best 2-3 examples | M |
| 63 | **Parenthetical hedges** | "(though this may vary)", "(in most cases)" | Commit or give specific caveat | M |
| 64 | **Summary echo** | "In other words...", "Put simply..." | Say it once | M |
| 65 | **Spaced em dashes** | ` — ` used formulaically every few sentences | Commas, periods, parentheses | M |
| 66 | **Thin citations** | Listing many sources without using any | Cite where used; cut the rest | M |
| 67 | **Fractal introductions** | "In this section, we will first examine X, then Y" | Cut unless genuinely useful | M |
| 68 | **Signposted conclusions** | "In summary,", "To conclude,", "Overall," | Cut the marker | M |
| 69 | **"Reasoning traces" in output** | "To address this, we must first understand..." (DeepSeek hallmark) | Cut the preamble | M |
| 70 | **Excessive politeness in emails** | "I hope this message finds you well" + multi-sentence sign-off | Skip or "Hey [name]," | M |
| 71 | **Apologetic framing** | Apologizing for holding a minor opinion | State it | M |
| 72 | **Standard pun templates** | Dad-jokes used as substitute for humor | Cut or replace with real wit | L |
| 73 | **Historical analogy stacking** | "Apple didn't build X, Meta didn't build Y, Google didn't build Z" | Use one if any | L |
| 74 | **Patronizing analogies** | "Think of it like a Swiss Army knife" | Trust the reader | M |
| 75 | **"Elevate" / "elevate your X"** | Corporate verb replacing "improve" | Use plain verb | M |
| 76 | **"Align" (corporate)** | "align with the team's goals" | Use "match" or "fit" | M |
| 77 | **"Seamless" / "seamlessly"** | Overused marketing adjective | Cut or use specifics | M |
| 78 | **"Dynamic ecosystem"** | Vague buzzword phrase | Replace with concrete noun | M |
| 79 | **"Cutting-edge" / "state-of-the-art"** | Marketing cliché | Use plain descriptor | M |
| 80 | **"Unlock value / potential"** | Corporate verb | Use "enable" or "make possible" | M |
| 81 | **"Leverage"** | Replacing "use" | Use plain verb | M |
| 82 | **"Holistic"** | Vague qualifier | Specify what's being included | M |
| 83 | **"Foster a culture of"** | Corporate jargon | Cut or specify | M |
| 84 | **"Drive meaningful impact"** | Coaching language | Specify what and how much | M |
| 85 | **"Embrace" / "embrace the change"** | Motivational language | Use "accept" or "adopt" | M |
| 86 | **"Cultivating" / "building" growth metaphors** | Repeated plant/garden metaphors | Vary or cut | L |
| 87 | **Anaphora abuse** | 3+ consecutive sentences starting with the same word | Vary openings | M |
| 88 | **"On the one hand... on the other hand"** | Forced dual framing | Take a stance | M |
| 89 | **"While X, Y may also be considered"** | Mechanical hedging | Commit | M |
| 90 | **"Whether... or..."** | Overused disjunction for balance | Restructure | M |
| 91 | **"Ideally" / "Essentially"** | Throat-clearing adverbs | Cut | L |
| 92 | **"Ultimately"** | Closure filler | Cut or replace with specific | M |
| 93 | **"Notably"** | Empty intensifier | Cut or specify why notable | M |
| 94 | **Micro-summaries** | Summary paragraph for a 200-word email | Cut | M |
| 95 | **Acronym over-explanation** | Explaining basic acronyms to experts | Cut if audience knows | L |
| 96 | **Function word homogenization** | Smooth, average distribution vs. distinctive author fingerprint | Vary naturally | H |
| 97 | **Nominal loading** | Excessive noun-heavy phrases ("the acceleration of process optimization") | Use verbs | H |
| 98 | **Hallucinated citations** | Made-up DOIs or fake paper titles | Verify or cut | H |
| 99 | **Undefined acronyms used repeatedly** | First use not spelled out | Spell out on first use | L |
| 100 | **Trailing Markdown in plaintext** | `**bold**` or ```code``` in rich text fields | Strip formatting | M |

### MINOR — Stylistic polish

| # | Pattern | Signal | Fix | Conf |
|---|---------|--------|-----|------|
| 101 | **Title case headings** | "Impact Of Technology And Digitalization" | Sentence case | M |
| 102 | **Boldface overuse** | Mechanical emphasis on every key term | Max 1-2 per paragraph; often zero | M |
| 103 | **Inline-header lists** | `**Topic:** description` or `1. Header: text` | Prose or plain bullets without bold labels | M |
| 104 | **Markdown in non-markdown deliverables** | `**bold**`, `## headings`, fenced code blocks in email/docx | Convert to target format | M |
| 105 | **Thematic line breaks (***)** | Inserted before headings for separation | Cut or use whitespace | L |
| 106 | **Skipped heading levels** | H2 → H4 jump with no H3 | Use sequential headings | L |
| 107 | **Curly quotes in code/terminal** | "..." used in plain-text environments | Straight ASCII quotes | L |
| 108 | **Unicode arrows in prose** | `→` instead of "to" or `->` | Use keyboard characters | L |
| 109 | **Code blocks for plain text** | Standard prose wrapped in markdown fences | Strip the fences | L |
| 110 | **utm_source tracking tags** | Leftover tracking parameters in cited links | Strip `?utm_source=...` | M |
| 111 | **LaTeX whitespace bugs** | Extraneous spaces inside math (`E=mc 2`) | Fix or re-render | M |
| 112 | **Title case errors** | Over-capitalizing subheaders or common nouns | Sentence case | L |
| 113 | **Spaced em dashes** | ` — ` used formulaically | Commas, periods, parentheses | M |
| 114 | **"Actually" overuse** | Claude-specific filler to simulate casual tone | Cut | H |
| 115 | **"Rather" / "Quite" / "Fairly"** | British hedge cluster used mechanically | Vary | L |
| 116 | **"In summary" / "To conclude" headings** | Section headers that just announce closure | Cut or use descriptive title | L |
| 117 | **Bullet overuse** | Every thought as a bullet point | Prose first | M |
| 118 | **Numbered lists in casual contexts** | Forced ordinals in conversational writing | Prose | L |
| 119 | **Emoji as bullet headers** | Single emoji then text in list items | Plain bullets | L |
| 120 | **Exclamation enthusiasm** | "Great!", "Awesome!", "Amazing!" in HR or cover letters | Match register | M |

---

## Medium-Specific Patterns

### Slack

Additional patterns specific to Slack messages:

| Pattern | Example | Fix |
|---------|---------|-----|
| **Bullet overuse** | Every thought as a bullet point | Write in sentences. Bullets only for actual lists. |
| **Over-structuring** | Headers + bullets + numbered lists for a 5-line message | Just write the message naturally |
| **Thread summary style** | "To summarize the key points from our discussion..." | Jump to the point |
| **Greeting + signoff** | "Hi team! ... Thanks!" on a 2-line message | Drop both for short messages |
| **Immaculate typography** | Perfect punctuation, curly quotes, full sentences in casual chat | Match the channel's baseline |
| **Length anomaly** | A new contributor posting 3-paragraph responses to a thread of one-liners | Match ambient length |

**Slack calibration:** The user's Slack messages are typically 3-15 lines, direct, use contractions, occasional humor. Check voice-profile.md for real samples.

### Email

| Pattern | Example | Fix |
|---------|---------|-----|
| **Over-formal greeting** | "I hope this email finds you well" | Skip or "Hey [name]," |
| **Passive ask** | "It would be great if we could potentially discuss..." | "Can we discuss X on Thursday?" |
| **Hedged closing** | "Please don't hesitate to reach out if..." | "Let me know if you have questions." |
| **Bullet-point everything** | Email that's 100% bullets | Mix prose and bullets |
| **Three-sentence signoff** | "Thank you for your time and consideration. I look forward to hearing from you. Best regards" | One line max |

### LinkedIn

| Pattern | Example | Fix |
|---------|---------|-----|
| **Agree/disagree bait** | "Hot take: [completely normal opinion]" | Just state your actual opinion |
| **Fake vulnerability** | "I almost didn't post this, but..." | Delete the preamble |
| **Listicle format** | "5 things I learned about leadership" | Write a story or observation instead |
| **Corporate buzzwords** | "synergy", "thought leader", "game-changer" | Use plain words |
| **Engagement farming** | "Agree? Comment below!" | Let the content speak |
| **"Stepping into a new chapter"** | Generic career-announcement opener | State the actual job change |
| **"Fostering a culture of innovation"** | HR phrase | Cut |

### Documentation

| Pattern | Example | Fix |
|---------|---------|-----|
| **Promotional tone** | "This powerful feature enables..." | "This feature does X" |
| **User-flattering** | "As an experienced developer, you'll appreciate..." | Just explain the feature |
| **Unnecessary context** | 3 paragraphs of background before the actual content | Lead with the content, add context if needed |
| **Vague benefits** | "improves productivity and enhances workflow" | "Reduces build time from 5 minutes to 30 seconds" |
| **Invented APIs** | Documenting methods that don't exist | Verify against actual codebase |

### Academic (Papers, Theses, SOPs, LORs)

| Pattern | Example | Fix |
|---------|---------|-----|
| **Fractal introductions** | "In this chapter, we will first examine X, then Y, finally Z" | Trust the reader |
| **Generic resilience arc** | "Overcoming challenges" without specific incidents | Use concrete scenes, dates, names |
| **Polished but shallow** | Sections that are smooth but intellectually empty compared to surrounding text | Add genuine analysis |
| **Hallucinated citations** | Made-up DOIs or paper titles | Verify every reference |
| **Overly hedged claims** | "may potentially suggest a possible correlation" | Commit or omit |
| **Significance inflation** | "This groundbreaking study..." | Describe what it actually does |
| **"Plays a crucial role in"** | Significance filler | Specify the role |
| **Nominal loading** | "the acceleration of process optimization" | "speeding up how we process" |
| **Uniform section depth** | Every subtopic gets equal treatment regardless of importance | Vary depth to match importance |
| **Adolescent friction missing** | College essay that sounds like a 32-year-old consultant | Match the claimed age and voice |

### Resume / Cover Letter

| Pattern | Example | Fix |
|---------|---------|-----|
| **Template enthusiasm** | "I am excited to apply for your innovative team" | State what you actually want |
| **Buzzword salad** | "Results-driven, detail-oriented, team player" | Use concrete achievements |
| **Placeholder text** | "[Insert metrics here]" left in | Fill in or remove |
| **"Dynamic leader" / "visionary thinker"** | Vague leadership claims | Specify what you led and the outcome |
| **Corporate mission worship** | "I am deeply aligned with your company's mission to..." | Skip unless genuinely informed |
| **Perfect grammar in casual application** | Hand-written cover letter with zero typos is suspicious in informal contexts | Match expected baseline |

---

## Code-Specific Patterns

### Comments

| Pattern | Example | Fix |
|---------|---------|-----|
| **Narrating the obvious** | `// Loop through the array` above a for loop | Delete |
| **Restating the code** | `// Set x to 5` above `x = 5` | Delete |
| **Novel-length block comments** | 10-line comment explaining a 3-line function | 1 line max, only if WHY is non-obvious |
| **Changelog comments** | `// Added by Claude on 2024-01-15 for the auth flow` | Delete — that's what git blame is for |
| **TODO with no intent** | `// TODO: Handle edge cases` | Either handle them or write a specific TODO |
| **Full-sentence dev notes** | `// This function is responsible for processing the user authentication flow.` | `// Auth: validates JWT, returns user or null` |
| **No historical context** | AI comments miss references to specific bugs, prior discussions | Add context the next human needs |

### Docstrings

| Pattern | Example | Fix |
|---------|---------|-----|
| **Restating the function name** | `"""Get user by ID. Gets a user by their ID."""` | `"""Fetch from DB, returns None if not found."""` |
| **Parameter narration** | `"""Args: user_id: The ID of the user"""` | Only document non-obvious params |
| **Return value bloat** | 5 lines describing the return when it's obvious from the type hint | Skip if type hints are clear |
| **AI voice in docstrings** | "This powerful function seamlessly processes..." | Just describe the behavior |

### Commit Messages

| Pattern | Example | Fix |
|---------|---------|-----|
| **Generic verb** | "Update code", "Refactor components", "Improve performance" | "Fix null check in auth middleware" — be specific |
| **Scope creep description** | "Refactor auth, update tests, fix lint, add logging" | One commit per concern, or lead with the main change |
| **AI attribution** | "Generated by Claude", "Co-authored-by: AI" | Remove unless repo policy requires it |
| **Bullet-point commit body** | Every line a bullet when 1-2 sentences would do | Prose with clear reasoning |

### PR Descriptions

| Pattern | Example | Fix |
|---------|---------|-----|
| **Summary of every file** | "Modified auth.py, updated tests, changed config" | State the WHY: "Fix: login fails when email has + character" |
| **Checklist padding** | 15-item checklist for a 3-line change | Match checklist to actual change scope |
| **AI-generated test descriptions** | "This test verifies the correct behavior of the system" | "Verifies + in email doesn't break login" |
| **Exhaustive context dump** | Background on the entire system when only the diff matters | Lead with what changed and why |

### GitHub Issues / Comments

| Pattern | Example | Fix |
|---------|---------|-----|
| **Over-explanation** | 5 paragraphs for a one-line bug report | Match issue tracker norms |
| **Immaculate typography in casual threads** | Curly quotes, perfect spacing | Match channel baseline |
| **Apologetic framing** | "Sorry if this is the wrong place, but..." | Just file the issue |
| **Shorthand missing** | Full sentences where "works on my machine" would do | Match ambient style |

---

## Multi-Language Awareness

Common AI tells that cross languages:

| Pattern | Languages Affected | Fix |
|---------|-------------------|-----|
| **Overly formal register** | Spanish, French, German, Hindi | Match the formality the user actually uses |
| **Direct translation of English AI phrases** | All — "it's worth noting" translated literally | Use native idioms |
| **Consistent politeness level** | Japanese, Korean — AI uses one keigo level throughout | Vary register naturally |
| **Latin-derived vocabulary** | Spanish, Portuguese — AI prefers Latin roots over colloquial | Use everyday words |
| **Perfect grammar throughout** | All — real humans make minor errors, use slang | Allow natural informality |
| **No intra-sentential code-switching** | Multilingual speakers blend languages fluidly | Allow natural blending if profile supports it |
| **No regional flavor** | Indian English, Hinglish, Spanglish, etc. | Use the user's actual register |
| **Standardized English in ESL contexts** | ESL writers using "perfect" idiomatic English | Allow characteristic non-native patterns |

---

## Statistical & NLP Foundations

Stylometric and detection systems rely on measurable features. Use these as a mental model when auditing text.

### Perplexity

How surprised a language model is by a sequence of tokens. **Lower perplexity = more predictable = more AI-like.**

- AI-generated text tends to have lower perplexity under similar models than human text in the same genre.
- Sensitive to domain, genre, author proficiency. Formulaic human text (legal boilerplate) can score low.
- Adversarial paraphrasing evades simple perplexity thresholds.
- Use case: detection systems flag low-perplexity passages as suspicious.

### Burstiness

Variation in sentence length or complexity. **Lower burstiness = more uniform = more AI-like.**

- Human text, especially informal or creative writing, has high burstiness: alternating short punches with long tangents.
- AI text clusters around 15-25 word sentences with low variance.
- Measured via standard deviation or Fano factor (variance relative to mean sentence length).
- Use case: detectors compute burstiness to flag AI candidates.

### Entropy

Unpredictability or diversity in token distributions.

- AI text can show lower entropy (predictable lexical choices) or higher entropy depending on sampling parameters.
- Type-Token Ratio (TTR) measures lexical diversity: unique words / total words.
- AI text often has measurably lower TTR due to recycling of high-probability vocabulary.
- Use case: stylometric fingerprinting.

### Readability

Flesch-Kincaid grade level and Flesch Reading Ease.

- AI-generated texts often score lower on reading ease and higher on grade level than expert human texts.
- Reflects denser syntactic packaging, multisyllabic words, nominal loading.
- Counter-intuitive: AI sounds "smarter" by these metrics but actually impedes comprehension.
- Use case: bulk screening of content farms.

### Function-Word Analysis

Frequency of articles, prepositions, pronouns, conjunctions.

- Hard to consciously control → robust marker of authorial style.
- LLMs show smoother, more uniform function-word distributions than human datasets.
- Use case: authorship attribution, AI detection.

### Punctuation Distribution

Relative frequencies of commas, periods, dashes, semicolons, quotation marks.

- AI tends to use more standardized punctuation with fewer stylistic quirks.
- Em-dash density is one of the most-cited tells, though not decisive alone.
- Use case: stylometric clustering.

### N-gram Statistics

Frequency of specific word/character sequences.

- Overrepresented sequences in AI text: "plays a crucial role," "in today's fast-paced world."
- Detectors exploit these high-frequency n-grams.
- Use case: bulk detection on large corpora.

### Discourse Markers

Frequency and placement of explicit transitions ("first," "next," "finally," "in conclusion").

- AI overuses explicit discourse markers; humans leave transitions implicit more often.
- Use case: structural pattern detection.

### Psycholinguistic Markers (LIWC)

Linguistic Inquiry and Word Count dimensions:

- AI sometimes underuses first-person singular in personal essays.
- AI uses fewer extreme emotion words, more balanced sentiment.
- Pronoun usage patterns differ: AI relies more on neutral subjects.
- Use case: sentiment and authenticity analysis.

---

## Model-Specific Accents

Different LLM families have distinct stylistic fingerprints. Confidence: H = well-documented, M = observed, L = anecdotal.

### GPT-3.5 / GPT-4

- Extreme verbosity, rigid list-making.
- Heavy use of "delve," "tapestry," "robust," "landscape."
- Default to bullet points even when prose requested.
- Obsequious tone ("Great question! Let me help with that...").
- Now largely mitigated in GPT-4o and later, but legacy patterns persist in older fine-tunes.

### GPT-4o / GPT-5

- Tighter sentences, larger vocabulary, fewer obvious historical tells.
- Still clusters on "emphasizing," "enhance," "highlighting," "showcasing."
- Notability/media-attribution phrasing ("covered by major outlets," "widely recognized").
- Signposted transitions still common.
- Confidence: M (evolving rapidly)

### Claude (Anthropic)

- More conversational, natural prose default than GPT-4.
- **Parenthetical asides as hedging mechanism** — a Claude-specific tell.
- Overuse of "actually" and "rather" to simulate casual tone.
- Filler words used to feign casual register.
- Confidence: H for parenthetical hedge pattern.

### Gemini (Google)

- Verbose, over-explains basic concepts.
- Strong Markdown adherence but often fails at complex markdown or LaTeX.
- Defines common-knowledge acronyms unnecessarily (Gemini-specific).
- Struggles with whitespace in math delimiters.
- Confidence: M.

### DeepSeek R1

- Pure-RL reasoning model; frequently includes "reasoning traces" in output.
- Defaults to academic register, extended preambles ("To address this, we must first...").
- Numbered sections, prioritized logic over natural prose flow.
- Reasoning leaks into the final answer instead of staying in scratchpad.
- Confidence: H for reasoning-trace pattern.

### Grok

- "Causal," "empirical," "correlate" cluster (still common in 2026).
- "Underscore" and similar 2024-era vocabulary persists.
- Confidence: M.

### Multi-model caveat

Lay readers group all LLM output as "AI-sounding." Model-specific attribution matters for research, not for everyday rewriting. Focus on cluster-level fixes.

---

## Myth vs Reality Table

This table summarizes commonly claimed AI tells, their reliability, and the evidence. Useful for calibrating judgment and explaining to users why a single heuristic isn't enough.

| Claimed AI Tell | Reliable? | Evidence | Notes |
|-----------------|-----------|----------|-------|
| Frequent em dashes | **Medium (context-dependent)** | Wikipedia and stylometry show elevated rates vs. typical editors. | Cluster of em dashes where commas/parentheses fit is suggestive. Many human stylists also use em dashes heavily. |
| Semicolons | **Low** | No strong domain-controlled evidence of differential use. | Variation is mostly domain-driven. |
| Long words / complex vocabulary | **Low-Medium** | AI uses slightly longer words than typical student essays. | Professional human texts do the same. Suspicious only when misaligned with writer baseline. |
| Perfect grammar | **Medium in student contexts; Low in professional contexts** | Stylometry finds fewer errors in AI vs. student writing. | Expected in edited professional work. Red flag mainly when it clashes with prior samples. |
| Bullet lists | **Low** | Humans use bullets in technical/business writing too. | Patterned bullets with bolded labels + repetitive phrasing are more indicative. |
| "Delve" | **High** | Strong overrepresentation in post-2022 corpora. | Usage has declined in newer prompts/models. Stronger signal when clustered with other buzzwords. |
| "Foster" / "foster a culture" | **Medium** | Overreported in HR/recruiter anecdotes. | Common in real corporate jargon too; suspicious without concrete examples. |
| "Leverage" | **Low-Medium** | Widely used in business English independent of AI. | More cliché than AI marker. |
| "Robust" | **Medium** | On most AI overuse lists; stylometry notes abstraction-heavy adjectives in AI analytical text. | Weak alone; clusters with "holistic," "scalable," "transformative" strengthen suspicion. |
| "Landscape" (metaphorical) | **Medium-High** | Specifically identified in corpus analyses as overused. | Stronger tell in casual contexts (student essays, blogs) than in industry whitepapers. |
| "Transformative" / "game-changer" | **Medium** | Frequently observed in AI corporate copy. | Very context-dependent; also trendy among human marketers. |
| "Moreover" | **Medium** | AI overuses a small set of conjunctive adverbs. | One or two uses are normal; repeated use at paragraph starts is more indicative. |
| "However" | **Low** | Common in both human and AI academic writing. | Only notable at unusually high rate in informal contexts. |
| "Overall" / "Ultimately" | **Medium** | AI appends summary sentences even in short passages. | Compulsive summarizing is more indicative than the words themselves. |
| Repeated transitions and signposting | **High (when dense)** | Strongly emphasized in stylometric work. | Dense, mechanical use across a short document is a robust cue. |
| Bolded bullet labels | **Medium-High** | Wikipedia and recruiter commentary note this pattern. | Especially suspicious in essays or narrative contexts where bullets are inappropriate. |
| Sentence-length uniformity | **High** | Burstiness is one of the strongest statistical differentiators. | Apparent when every sentence clusters around the same length. |
| Parallel paragraphs | **Medium-High** | Discourse analyses find more uniform paragraph lengths in AI text. | Especially suspicious when combined with signposting. |
| "It's not X, it's Y" | **Medium-High** | Widely reported LLM tic; explicitly flagged in WP:AISIGNS. | One occurrence is fine; clustering is suspicious. |
| "Not only... but also" | **Medium** | Overused grammatical structure. | One occurrence is fine; clustering is suspicious. |
| Hedge words ("may," "might," "can") | **Medium** | AI uses more hedged language than humans in many contexts. | Suspicious when hedging is constant in a context that expects commitment. |
| "Important to note" | **High** | Universally flagged across AI-vocab lists. | Almost always filler; cut. |
| Bullet bolding | **Medium** | Recruiter and editor reports. | Strong tell in essays or cover letters. |
| Generic abstract content | **High** | Admissions research shows AI essays lack concrete detail. | Strongest signal when lived-experience detail is expected and absent. |
| Missing fragments / false starts | **Medium** | AI rarely produces incomplete sentences or self-corrections. | Apparent in informal contexts (Reddit, Slack). |
| Specific personal detail | **High (human signal)** | Human-authorship marker in admissions. | Specific names, dates, sensory memories are strong human signals. |
| Stylometric inconsistency | **High** | LLMs average out individual idiosyncrasies. | Human text has stable function-word fingerprint; AI text doesn't. |

---

## Top Indicators of AI-Generated Text

Synthesizes empirical findings, expert consensus, and community observations. Each indicator is strongest in combination with others.

| # | Indicator | Confidence | Basis |
|---|-----------|-----------|-------|
| 1 | "Delve" or "delving" | H | Research |
| 2 | "Tapestry" for abstract concepts | H | Consensus |
| 3 | "Landscape" (metaphorical) | H | Consensus |
| 4 | "Robust" replacing "strong" | H | Research |
| 5 | "Testament to" / "stands as a testament" | H | Consensus |
| 6 | "Underscores" or "highlights importance" | H | Consensus |
| 7 | Exceptionally low burstiness | H | Research |
| 8 | Negative parallelism ("not just X, but Y") | H | Consensus |
| 9 | Dramatic countdown ("Not a bug. Not a feature.") | M | Consensus |
| 10 | Rhetorical question immediately answered | M | Consensus |
| 11 | Tricolon abuse | M | Consensus |
| 12 | Repetitive "Moreover," | H | Research |
| 13 | Repetitive "Furthermore," | H | Research |
| 14 | Repetitive "Additionally," | H | Consensus |
| 15 | "It is important to note" | H | Consensus |
| 16 | Hollow intensifiers ("quietly," "deeply," "fundamentally") | M | Consensus |
| 17 | Corporate verbs ("leverage," "streamline," "synergize," "foster") | M | Consensus |
| 18 | Invented compound concepts ("the acceleration trap") | M | Consensus |
| 19 | Vague attributions ("experts argue," "observers note") | H | Consensus |
| 20 | "Multifaceted" | M | Consensus |
| 21 | "Seamless" / "seamlessly" | M | Consensus |
| 22 | Symmetrical sentence lengths | H | Research |
| 23 | Anaphora abuse (3+ sentences with same opener) | M | Consensus |
| 24 | False ranges ("from X to Y, from A to B") | M | Consensus |
| 25 | Dangling participial phrases | M | Consensus |
| 26 | High noun-to-verb ratio (nominal loading) | H | Research |
| 27 | Low Type-Token Ratio | H | Research |
| 28 | Absence of sentence fragments | M | Consensus |
| 29 | Parenthetical asides (Claude-specific) | H | Research |
| 30 | Dense punctuation without rhythm | H | Research |
| 31 | Balanced phrasing ("on one hand X, on the other hand Y") | M | Consensus |
| 32 | No conversational detours | H | Research |
| 33 | Mechanical hedging | H | Consensus |
| 34 | "Not only... but also" | M | Consensus |
| 35 | Zero syntactic ambiguity | H | Research |
| 36 | Fractal summaries (recap at every section) | H | Consensus |
| 37 | "Listicle in a trench coat" (paragraphs starting with ordinals) | H | Consensus |
| 38 | "Despite its challenges..." formula | H | Consensus |
| 39 | "Future outlook" unprompted | H | Consensus |
| 40 | Identical paragraph sizes | H | Research |
| 41 | Signposted conclusions ("In summary,") | H | Consensus |
| 42 | Explicit structural mapping ("In this essay, we will...") | M | Consensus |
| 43 | Perfect logical flow (no tangents or orphan ideas) | H | Research |
| 44 | Lack of unprompted anecdotes | H | Consensus |
| 45 | "Reasoning traces" in output (DeepSeek) | M | Consensus |
| 46 | One-point dilution (restating thesis 5 ways) | M | Consensus |
| 47 | Dead metaphor stretched across document | M | Consensus |
| 48 | Markdown bolding for bullets | H | Consensus |
| 49 | Unicode arrows (→) in prose | M | Consensus |
| 50 | Excessive bullet points | M | Consensus |
| 51 | Fabricated academic debates ("prompted broader reflection on...") | M | Consensus |
| 52 | Unused named references (declared but uncited) | H | Research |
| 53 | Hallucinated citations (fake DOIs) | H | Research |
| 54 | Falsely pluralized authorities ("scholars argue..." with one cite) | M | Consensus |
| 55 | Echoing guideline phrases ("independent media coverage") | M | Consensus |
| 56 | Emotional neutrality on charged topics | H | Research |
| 57 | Hyper-fairness (refusal to commit) | M | Consensus |
| 58 | Pedagogical tone ("Let's unpack this") | M | Consensus |
| 59 | False vulnerability ("And yes, if we're being honest...") | M | Consensus |
| 60 | Patronizing analogies ("Think of it like...") | M | Consensus |
| 61 | Futurism openings ("Imagine a world where...") | M | Consensus |
| 62 | Asserting obviousness ("The reality is simple,") | M | Consensus |
| 63 | Grandiose stakes inflation ("This will redefine the era,") | M | Consensus |
| 64 | "Elevator jazz" feel (technically perfect but unmemorable) | H | Consensus |
| 65 | Artificial enthusiasm in cover letters | M | Consensus |
| 66 | No self-corrections | H | Research |
| 67 | Lack of irony or sarcasm | H | Consensus |
| 68 | "Cultural heritage" reminders | M | Consensus |
| 69 | Corporate tone in biographies | M | Consensus |
| 70 | Historical analogy stacking ("Apple didn't build X, Meta didn't build Y") | M | Consensus |
| 71 | "Actually" overuse (Claude) | H | Research |
| 72 | Extreme obsequiousness | M | Consensus |
| 73 | Standard pun templates | M | Consensus |
| 74 | Apologetic framing | M | Consensus |
| 75 | Over-explaining basics (Gemini) | M | Consensus |
| 76 | Title case errors | L | Consensus |
| 77 | Em-dash splicing (linking independent clauses incorrectly) | H | Research |
| 78 | Lack of regional idioms | H | Consensus |
| 79 | Poor code-switching | H | Research |
| 80 | Sudden stylistic shifts | M | Consensus |
| 81 | Overuse of semicolons | M | Research |
| 82 | "-ing" verb bullet lists | M | Consensus |
| 83 | Raw Markdown asterisks in rich text | H | Consensus |
| 84 | Acronym over-explanation | M | Consensus |
| 85 | Micro-summaries (recap for a 200-word email) | M | Consensus |
| 86 | "As an AI..." disclaimers (historical but persistent) | M | Consensus |
| 87 | utm_source tracking tags in citations | H | Research |
| 88 | Code blocks for plain text | M | Consensus |
| 89 | Skipped heading levels | L | Consensus |
| 90 | Curly quotes in plaintext | L | Consensus |
| 91 | Thematic line breaks (***) | M | Consensus |
| 92 | LaTeX whitespace bugs (`E=mc 2`) | H | Consensus |
| 93 | High Flesch-Kincaid grade | H | Research |
| 94 | Lack of abandoned ideas | H | Research |
| 95 | Vocabulary/score disconnect in applications | M | Consensus |
| 96 | "Pivotal" / "Crucial role" | H | Consensus |
| 97 | "Dynamic" applied vaguely | M | Consensus |
| 98 | "Overarching" | M | Consensus |
| 99 | "Align" (corporate) | M | Consensus |
| 100 | Unnaturally polite rejection | M | Consensus |

---

## Top Indicators of Authentic Human Writing

Probabilistic, but each cluster strengthens the case for human authorship.

| # | Indicator | Confidence | Basis |
|---|-----------|-----------|-------|
| 1 | High Type-Token Ratio (TTR) | H | Research |
| 2 | Hapax legomena (unique words appearing once) | H | Research |
| 3 | Domain-specific slang used fluidly | H | Research |
| 4 | Direct, plain verbs ("is" instead of "serves as") | H | Consensus |
| 5 | Absence of hollow intensifiers | H | Consensus |
| 6 | Regionalisms and dialect | H | Consensus |
| 7 | Lexical diversity evolving over the text | H | Research |
| 8 | Intra-sentential code-switching | H | Research |
| 9 | Breaking formal register occasionally | M | Consensus |
| 10 | Sparing use of transitions (relying on implied flow) | H | Consensus |
| 11 | Unexpected word choices (driven by memory retrieval) | H | Research |
| 12 | Authentic emotional intensifiers (including swearing) | M | Consensus |
| 13 | Idiosyncratic metaphors (from lived experience) | M | Consensus |
| 14 | Absence of "AI buzzwords" | H | Consensus |
| 15 | Active pronoun usage ("I," "we," "they" with stakes) | H | Research |
| 16 | Stable function-word fingerprint | H | Research |
| 17 | Lack of corporate-speak | H | Consensus |
| 18 | Specific metrics over qualifiers | H | Consensus |
| 19 | Inconsistent Oxford comma usage | M | Consensus |
| 20 | Deliberate word misuse for style | M | Consensus |
| 21 | High burstiness (extreme SD in sentence length) | H | Research |
| 22 | High perplexity (unpredictable next-word choices) | H | Research |
| 23 | High Fano factor (variance relative to mean sentence length) | H | Research |
| 24 | Deliberate sentence fragments | M | Consensus |
| 25 | Starting sentences with conjunctions ("And," "But") | M | Consensus |
| 26 | Multi-clause loss of direction | H | Research |
| 27 | Syntactic ambiguity (pronoun references that need context) | H | Research |
| 28 | Abandoning parallelism mid-sentence | H | Research |
| 29 | Imperfect grammar (typos, transposed letters) | H | Research |
| 30 | Variable emotional pacing | H | Research |
| 31 | 3-word punchy sentences for emphasis | H | Research |
| 32 | Tangential parentheticals | M | Consensus |
| 33 | Natural disfluencies (self-corrections, pivots) | H | Research |
| 34 | Non-standard punctuation (ellipses for hesitation) | M | Consensus |
| 35 | Breaking the "rule of three" (listing two when only two exist) | M | Consensus |
| 36 | Comma splices representing rapid thought | M | Consensus |
| 37 | Varied preposition placement | M | Consensus |
| 38 | Direct statements without "Not X, but Y" framing | H | Consensus |
| 39 | Pronoun conversational flow (slight ambiguity tolerated) | M | Consensus |
| 40 | Structural messiness reflecting drafting process | H | Consensus |
| 41 | Variable paragraph lengths (1-line mixed with 15-line) | H | Research |
| 42 | Logical leaps (reader infers connections) | H | Research |
| 43 | Absence of symmetric mapping in introductions | H | Research |
| 44 | Genuine tangents that don't circle back | H | Research |
| 45 | Abrupt conclusions (end right after the last argument) | M | Consensus |
| 46 | Lack of forced summaries | M | Consensus |
| 47 | Asymmetric argumentation (heavy on one point, light on another) | H | Research |
| 48 | Uneven cognitive effort across long documents | H | Research |
| 49 | Function-driven formatting (serves content, not aesthetics) | M | Consensus |
| 50 | Verifiable, hyper-specific citations | H | Research |
| 51 | No boilerplate "challenges" section | M | Consensus |
| 52 | Authentic storytelling arcs (no "kitchen epiphanies") | M | Consensus |
| 53 | Disorganized thought clusters (by mood, not logic) | H | Research |
| 54 | In-line trade-off discussions (not saved for the end) | M | Consensus |
| 55 | Uneven header usage | H | Research |
| 56 | Visual text "chunks" representing distinct bursts of thought | H | Research |
| 57 | Inconsistent formatting (mixed bullet styles, indentation) | M | Consensus |
| 58 | Omitting background info (assuming shared knowledge) | M | Consensus |
| 59 | Deeply nested logic requiring reader effort | M | Consensus |
| 60 | Fatigue degradation (quality drops toward the end) | H | Research |
| 61 | Authentic emotional resonance (genuine frustration, joy, apathy) | H | Research |
| 62 | Unhedged stances on controversial topics | M | Consensus |
| 63 | Dry irony without explicit signaling | M | Consensus |
| 64 | Writing "friction" (reader pauses to reflect) | M | Consensus |
| 65 | Admitted uncertainty | M | Consensus |
| 66 | Specificity of presence (sensory details only an eyewitness could know) | H | Consensus |
| 67 | Human worldview bias (cultural stereotyping, personal bias) | M | Consensus |
| 68 | Bluntness when delivering bad news | M | Consensus |
| 69 | Subversive humor (subverts expectations, not pun templates) | M | Consensus |
| 70 | Holistic personality match with known profile | H | Consensus |
| 71 | Earned vulnerability (flaws with actual stakes) | M | Consensus |
| 72 | Comfort with bleakness (ending on a negative note) | M | Consensus |
| 73 | Consistent idiosyncratic voice over years | H | Research |
| 74 | Lack of diplomatic tone in personal communications | M | Consensus |
| 75 | True confidence (claims without "It is clear that") | M | Consensus |
| 76 | Anecdote over statistics | H | Research |
| 77 | Emotional tone shifts based on paragraph weight | H | Research |
| 78 | Mundane relatability (trivial hyper-specific frustrations) | M | Consensus |
| 79 | Direct reader challenges (confronting assumptions) | M | Consensus |
| 80 | Stable stylometric signature | H | Research |
| 81 | Straight keyboard quotes in plaintext | M | Consensus |
| 82 | Casual typos (missing prepositions, transposed letters) | H | Research |
| 83 | Lack of Markdown in casual communication | H | Consensus |
| 84 | Inconsistent capitalization in fast-typing contexts | M | Consensus |
| 85 | Basic keyboard characters (->) instead of Unicode | M | Consensus |
| 86 | Obscure pop culture recall (hyper-local references) | M | Consensus |
| 87 | Abrupt punctuation stops in rapid-fire text | M | Consensus |
| 88 | Contextual formality shifts (tone depends on audience) | M | Consensus |
| 89 | "Orphan" ideas left partially developed | H | Research |
| 90 | End-of-thought emojis (never integrated mid-sentence) | L | Consensus |
| 91 | Niche acronym spelling (correctly using undocumented abbreviations) | M | Consensus |
| 92 | Physical constraint markers ("brb," pauses, return with altered thought) | M | Consensus |
| 93 | Nuanced technical limits (identifies edge cases without hallucinating) | M | Consensus |
| 94 | Alignment with pre-2022 writing samples | H | Research |
| 95 | Lower Flesch Reading Ease (natural cognitive complexity) | H | Research |
| 96 | External group context (opaque inside jokes) | M | Consensus |
| 97 | Imperfect memory recall ("I think it was 2014, or maybe late 2015") | H | Research |
| 98 | Refusal to summarize (ends without neat wrap-up) | M | Consensus |
| 99 | Lack of throat-clearing (direct one-sentence answers) | M | Consensus |
| 100 | Attached to lived reality (rooted in specific human identity) | H | Consensus |

---

## Evaluator Perspectives

Different evaluators weight different signals. Use this to anticipate what your reader will catch.

### Admissions Officers

- Process thousands of essays; develop refined heuristic for human voices.
- Actively reject essays that sound like a "32-year-old communications consultant."
- Perfect grammar paired with zero personality is a severe red flag.
- Primary detection method is human pattern recognition, not software.
- Strongest signal of authenticity: deeply specific, non-googleable detail linked to reflection and goals.
- Suspicious: generic arcs about "overcoming challenges" without specific incidents, essays that sound older/more privileged than applicant pool, stylistic mismatch with other application materials.
- Universities use detectors, writing samples, and cross-component comparison.

### Recruiters and Hiring Managers

- Common AI signals in resumes and cover letters:
  - Template phrasing repeated across many candidates ("The company's mission resonates with me").
  - Buzzword-laden summaries lacking concrete accomplishments.
  - Default formatting or placeholder text left in ("insert metrics here").
- Surveys indicate 67% of hiring managers can identify an AI-generated cover letter.
- 52% find AI acceptable for minor proofreading; 19% consider heavy AI reliance an immediate rejection criterion.
- AI assistance as drafting tool is fine; unedited templates suggest lack of effort or judgment.

### Editors and Journalists

- AI patterns they catch:
  - Inflated, promotional tone where neutral reportage is expected.
  - Overuse of connective phrases and summarizing statements that restate rather than deepen.
  - Vague attribution ("some critics argue," "industry reports show") without specific citations.
  - AI tries to artificially prove notability by listing media coverage.
- Literary editors note AI stories mimic existing tropes, lack personal voice, fail at character interiority.
- AI news pieces tend to avoid strong framing, emotional color, investigative depth.

### Grant Reviewers and Academic Editors

- Concerns focus on fabricated citations and boilerplate impact statements.
- Wary of text that overstates significance using generic phrases without credible methodological detail.
- AI-written sections may stand out by being smoother than surrounding text in multi-author documents.
- Stylometric consistency across voice is the tell.

### Professors Evaluating Student Work

- Studies find professors and students often cannot reliably distinguish AI from human essays.
- Both groups frequently rate ChatGPT essays as higher quality.
- Intuitive judgments about "AI feel" are unreliable without style baselines.
- Course-level baselines (prior samples) are the strongest signal.

---

## Domain-Specific Expectations

Different domains impose different expectations, shaping what reads as "AI-like" vs. "human-like."

### Academic and Admissions

- **College essays, SOPs, LORs:** AI essays are highly generic, uniformly polished, easier for classifiers to detect than human essays despite surface plausibility.
- **Research papers and theses:** Fragmented global argumentation, overly formal tone, formulaic section intros, inconsistent depth where AI sections feel polished but intellectually shallow.

### Professional and Corporate

- **Resumes and LinkedIn posts:** Template-driven, buzzword-saturated ("results-driven team player"), lacking concrete achievements; phrases like "stepping into a new chapter" and "fostering a culture of innovation" are strong tells.
- **Emails and outreach:** Open with "I hope this message finds you well," formal but vague compliments, overlong polite sign-offs.

### Technical Documentation and Code

- **Docs and tutorials:** Well-structured but may include subtly incorrect details, invented APIs, or generic explanations not aligned with the codebase.
- **Code comments:** Read like documentation rather than quick dev notes; full sentences, generic descriptions, lack of historical context.
- **GitHub issues:** AI comments are more formal and punctuated than ambient discourse.

### Journalism, Legal, Blogs

- **Journalism:** AI articles often indistinguishable in accuracy and clarity but rated as less engaging, sometimes less trustworthy. Avoid strong framing, emotional color, investigative depth.
- **Legal writing:** Formulaic language blurs AI vs. human; strongest tells are hallucinated citations or misapplied precedents rather than style.
- **Blogs and opinion pieces:** Generic advice, smooth structure, SEO-friendly headings, but lack personal stories, unusual takes, or contrarian stances.

### Social Media and Informal Platforms

- **Reddit and Twitter/X:** AI posts typically longer than norm, overly explanatory, strangely polite or didactic. Sudden shifts in style when prior posts are fragmented but a new one is flawlessly structured.
- **Product reviews and Slack messages:** Balanced pros/cons, generic descriptors ("user-friendly," "intuitive interface"), lacking specific product quirks or localized slang. AI Slack messages may be more formal and punctuated than surrounding team discourse.

---

## Master Evaluation Rubric

For each category, rate Low / Medium / High for how strongly the text exhibits the AI-leaning pattern. Then weigh the overall profile against writer identity, domain, and stakes.

| Category | AI-leaning signals | Human-leaning signals |
|----------|-------------------|----------------------|
| **Surface / Formatting** | High regularity + high perfection + patterned bullets + em-dash clusters + bold labels | Natural variation + occasional minor errors + mixed punctuation |
| **Vocabulary / Tone** | Buzzword density + generic abstractions + heavy hedging + corporate-speak | Concrete detail + specific voice + idiosyncratic phrasing |
| **Sentence-Level** | Low burstiness + repeated parallel tics + no fragments | Mixed sentence types + some fragments + corrections |
| **Paragraph / Document** | Symmetric coverage + heavy signposting + exhaustive but shallow | Uneven focus + some tangents + selective depth |
| **Style / Emotion / Persona** | Uniformly neutral, positive, careful | Fluctuating emotion + strong stances + unpolished humor |
| **Content / Context** | Generic content any outsider could produce | Deeply situated knowledge + personal narrative |

Multiple AI-leaning cues clustering across categories — especially in settings where authentic writing is messy (student essays, Reddit, ad hoc emails) — strongly suggests AI generation. Human-leaning cues dominating — particularly specific grounded experience and idiosyncratic voice — suggest authentic authorship, even if AI assisted in drafting.

---

## Process

### Quick Mode (default)

1. Read voice-profile + scan recent user messages
2. Detect medium (flag or ask)
3. Identify patterns by severity (critical first)
4. Rewrite
5. Present ONLY the final version

### Detailed Mode

Triggered when user says "show your work", "detailed", or "audit":

1. Read voice-profile + scan recent user messages
2. Detect medium
3. Present draft rewrite
4. Self-audit: "What still sounds AI-generated?" (brief bullets)
5. Present final rewrite with change summary

### Chunks Mode (--chunks)

1. Analyze text — identify all AI patterns by severity
2. Present as numbered chunks (CRITICAL → HIGH → MODERATE → MINOR)
3. Ask user via `AskUserQuestion`:
   - Accept all
   - Accept CRITICAL + HIGH only
   - Cherry-pick (list numbers to reject)
   - Reject all
4. Apply user's choices
5. Log rejections to voice-profile.md if consistent across sessions

---

## Adding Soul

Avoiding AI patterns is only half the job. Sterile, voiceless writing is just as detectable.

**Signs of soulless writing:**
- Every sentence is the same length
- No opinions, just neutral reporting
- No first-person when appropriate
- No humor, no edge, no personality
- No unfinished thoughts or visible drafting mess

**How to add voice:**
- **Have opinions.** "I genuinely don't know how to feel about this" beats neutral pros/cons.
- **Vary rhythm.** Short sentences. Then longer ones that take their time.
- **Acknowledge complexity.** "This is impressive but also unsettling."
- **Use "I" when it fits.** First person isn't unprofessional.
- **Let some mess in.** Perfect structure feels algorithmic.
- **Be specific about feelings.** Not "this is concerning" but "there's something unsettling about agents working at 3am while nobody watches."
- **Show stakes.** Real writing references what the author actually cares about losing.
- **Earn vulnerability.** "I was wrong" beats "if we're being honest."

---

## Quick Reference: AI Vocabulary Swap Table

| AI Word | Human Alternative |
|---------|-------------------|
| Additionally | Also, Plus, And |
| Crucial | Important, Key |
| Delve | Explore, Look at, Dig into |
| Embark | Start, Begin |
| Enhance | Improve |
| Ensure | Make sure |
| Foster | Encourage, Support |
| Garner | Get, Earn, Attract |
| Highlight (verb) | Show, Point out |
| Intricate | Complex, Detailed |
| Landscape (abstract) | Field, Area, Space |
| Leverage | Use |
| Navigate | Deal with, Handle |
| Notably | (usually delete) |
| Pivotal | Important |
| Realm | Area, Field |
| Robust | Strong, Solid |
| Seamless | Smooth |
| Showcase | Show, Demonstrate |
| Streamline | Simplify |
| Tapestry (abstract) | Mix, Combination |
| Testament | Proof, Evidence |
| Underscore | Emphasize, Show |
| Align with | Match, Fit |
| Bolstered | Supported, Helped |
| Interplay | Interaction, Link |
| Meticulously | Carefully |
| Resonate | Fit, Match |
| Valuable insights | (usually delete) |
| Cultivating | Building, Growing |
| Leverage | Use |
| Holistic | Whole, Complete, Comprehensive |
| Scalable | Grows well |
| Transformative | Changed, New |
| Unlock | Enable, Open |
| Elevate | Improve, Raise |
| Dynamic | Changing, Active |
| Multifaceted | Complex, Many-sided |
| Seamless | Smooth |
| Cutting-edge | New, Recent |
| State-of-the-art | Latest, Current |
| Foster a culture of | Build a team that |
| Drive meaningful impact | Make a real difference |
| Embrace | Accept, Adopt |
| Ultimately | (usually delete) |
| Overall | (usually delete) |
| Moreover | Also, And |
| Furthermore | Also, And |
| Additionally | Also, Plus |
| In conclusion | (delete) |
| In summary | (delete) |
| It is important to note | (delete) |
| Worth noting | (delete) |
| Plays a crucial role | Matters because |
| Stands as a testament | Proves |
| Serves as a reminder | Reminds us |
| Align (verb) | Match, Fit |
| Synthesize (verb) | Combine, Mix |

### Era-specific AI vocabulary (WP:AIVOCAB)

LLM tells shift by model generation. One word may be fine; a cluster post-2022 is the signal.

| Era | Model | Words that cluster |
|-----|-------|-------------------|
| 2023 – mid-2024 | GPT-4 | additionally, boasts, bolstered, crucial, delve, emphasizing, enduring, garner, intricate, interplay, landscape, meticulous, pivotal, underscore, tapestry, testament, valuable, vibrant |
| Mid-2024 – mid-2025 | GPT-4o | align with, bolstered, crucial, emphasizing, enhance, enduring, fostering, highlighting, pivotal, showcasing, underscore, vibrant |
| Mid-2025+ | GPT-5 / GPT-5.6 Sol | emphasizing, enhance, highlighting, showcasing + notability/media-attribution phrasing; broader familiar narratives replacing sharp insights |
| Claude 3.5 / 4.6 | Anthropic | "actually," "rather," parenthetical hedging, conversational filler, conversational filler |
| Gemini | Google | Over-explaining, basic-acronym over-explanation, LaTeX whitespace bugs |
| DeepSeek R1 | Reasoning RL | "To address this, we must first...", reasoning traces leaking into output, academic register |
| Grok | — | causal, empirical, correlate, underscore (still common in 2026) |

Synonyms are not automatically tells. Context matters (literal "underscore" vs figurative).

---

## Wikipedia field guide (WP:AISIGNS)

Source: [Wikipedia:Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing) (WikiProject AI Cleanup). Descriptive observations, not rules. Many apply outside Wikipedia.

### Why AI text feels samey

LLMs regress to the mean: specific, unusual facts get smoothed into generic, positive statements that could fit any topic. The portrait gets blurrier while the language insists the subject is uniquely important. Humanizing means restoring specifics and dropping the inflation.

### Detection caveats

- Don't rely on GPTZero-style detectors alone — high error rates, easy to evade.
- Humans are roughly at chance distinguishing AI from human text unless they're heavy LLM users (~90% in studies).
- Human writing is absorbing LLM patterns; some "tells" appear in real editorials and blogs too.
- Fixing only cosmetic tells (swap em dashes, delete "delve") can make bad text harder to spot. Replace generic claims with verified specifics.
- Modern LLMs have reduced earlier stylistic quirks but retain deeper statistical regularities in vocabulary, discourse structure, hedging, and uniformity.

### Model idiolect (rough)

- **ChatGPT / Grok** — broader context, significance inflation, longer.
- **Gemini / Claude** — often more concise; still have vocab clusters but less travel-brochure padding.
- **DeepSeek R1** — reasoning traces leak into final output.
- Don't accuse from model guesses; use pattern clusters.

### Signs of human writing (preserve when humanizing)

Don't sand these away trying to "sound human":

- Simple **is/has** constructions ("there is a", "it has eight tracks")
- Plain verbs: wrote, used, died (not authored, utilized, passed away)
- Occasional superlatives when earned ("the first", "the only")
- Natural hedging: "perhaps", "very", "tends to"
- Wordy but human phrases: "as a result of", "in order to" (in moderation)
- Imperfect grammar or register mix when that matches the user's voice-profile
- Domain-specific slang used fluidly
- Inconsistency that reflects cognitive load, not carelessness

### Weak indicators (do not flag AI from these alone)

- Perfect grammar
- Formal or academic tone
- "Additionally" at sentence start
- Letter-style salutations
- Missing citations
- Bland or robotic prose (AI is usually verbose-positive, not flat)
- Correct formatting
- Curly quotes (might just be the user's keyboard settings)

### Historical tells (older ChatGPT, ~2022–2024)

Still useful for legacy text:

- "As an AI language model..."
- "It's important/crucial to note..."
- Section headers titled "Conclusion" / paragraph endings "In summary..."
- Abrupt mid-sentence cutoffs (token limit)
- Stale citation access-dates a year behind the edit
- Explicit "delve" overuse

### Chat / comment paste patterns (strip in deliverables)

Common when users paste chatbot replies into emails, docs, or tickets:

- Policy assurance: "aligns with guidelines", "committed to", "I assure you"
- Canned feedback offers: "happy to address concerns", "welcome any guidance"
- "Let's focus on content" deflections
- Email `Subject:` lines left in body
- Section titles as plain text without formatting
- Emoji as bullet headers (older models)
- Pedagogical tone ("Let's unpack this")
- "Hope this helps" / "Let me know if you have questions"

---

## Reference

Based on:
- [Wikipedia:Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing) (WikiProject AI Cleanup, last updated June 2026)
- Stylometric and NLP research on perplexity, burstiness, entropy, TTR, function-word distributions, Flesch-Kincaid, Fano factor
- Reader-perception studies on AI vs. human essays, journalism, and admissions writing
- Practitioner reporting from editors, recruiters, admissions officers, and grant reviewers
- Cross-checked with voice-profile.md for this user's informal/formal modes

---

# v5 Features

## What's new vs. v4

- **200+ patterns** vs. 50+ in v4 (120 severity-level patterns + 200 indicator-list entries)
- **Confidence scoring** (H/M/L with source type: research, consensus, anecdotal)
- **Statistical & NLP Foundations** section explaining perplexity, burstiness, entropy, TTR, function-word analysis, readability, n-grams, LIWC
- **Model-Specific Accents** for GPT-5/5.6, Claude 4.6, Gemini, DeepSeek R1, Grok
- **Expanded Myth vs Reality** table with 25+ entries
- **Top 100 AI indicators + Top 100 human indicators** as reference tables
- **Evaluator Perspectives** for admissions, hiring, editorial, grants
- **Domain-Specific Expectations** for academic, corporate, technical, journalism, social
- **Master Evaluation Rubric** synthesizing the framework
- **New modes**: `--academic`, `--resume`, `--myths`, `--stats`
- **New patterns**: reasoning traces, utm_source tracking tags, LaTeX whitespace, parenthetical hedges, dramatically increasing pattern coverage
- **Era-specific vocab updated** through GPT-5/5.6 Sol, Claude 4.6, DeepSeek R1
- **Code-switching** added to multi-language awareness

## v4 retained

- Severity levels (Critical → Minor) with same priority order
- Pattern tables by medium (Slack, Email, LinkedIn, Documentation)
- Code patterns (comments, docstrings, commits, PRs)
- AI Vocabulary Swap Table
- Quick/Detailed/Chunks modes
- Scan mode
- Voice-profile integration
- "Adding Soul" guidance
- Wikipedia field guide background

## Claude / assistant output patterns

Modern assistant output has distinct tells beyond generic AI patterns. HIGH or CRITICAL severity.

| # | Pattern | Example | Severity | Fix |
|---|---------|---------|----------|-----|
| 36 | **"Here's" opener** | "Here's what I found:", "Here's the approach:" | CRITICAL | Delete; start with content |
| 37 | **Bold-term numbered lists** | "1. **Speed** — faster\n2. **Quality** — better" | HIGH | Prose or plain list |
| 38 | **Thinking preamble** | "Let me think through this...", "Let me break this down:" | CRITICAL | Delete |
| 39 | **Hedged certainty** | "I believe this is correct", "If I'm not mistaken" | HIGH | State directly or cite source |
| 40 | **Meta-commentary** | "Great question", "Good catch", "Excellent question" | CRITICAL | Delete |
| 41 | **Progressive narration** | "First, let's...", "Now let's move to...", "Finally..." | HIGH | Present without journey narration |
| 42 | **Nested bullet syndrome** | 3+ indent levels for one idea | MODERATE | Flatten to prose or max 2 levels |
| 43 | **Transition signposting** | "Moving on to...", "With that in mind..." | HIGH | Delete |
| 44 | **Exhaustive enumeration** | Every edge case when 2 examples suffice | MODERATE | Best 2–3 examples |
| 45 | **Parenthetical hedges** | "(though this may vary)", "(in most cases)" | MODERATE | Commit or give specific caveat |
| 46 | **Summary echo** | "In other words...", "Put simply..." | HIGH | Say it once |

---

## Interactive Feedback Loop (--chunks)

When `--chunks` flag is used, or user says "show changes", present rewrites as numbered editable chunks.

### Process

1. **Analyze text** — identify all AI patterns by severity
2. **Present as numbered chunks:**

```
Changes found (7 total, by severity):

CRITICAL:
[1] "Here's what I found:" → (delete)
[2] "Let me break this down." → (delete)
[3] "Additionally, it's worth noting that" → "Also,"

HIGH:
[4] "This serves as a testament to" → "This proves"
[5] "innovative, intuitive, and impactful" → "useful"

MODERATE:
[6] "from scalability to security, from performance to..." → "including scalability, security, and performance"

MINOR:
[7] "Strategic Negotiations And Global Partnerships" → "Strategic negotiations and global partnerships"
```

3. **Ask for acceptance:**

Use `AskUserQuestion`:
```
header: "Accept"
question: "Which changes to apply?"
options:
  - Accept all — apply everything
  - Accept CRITICAL + HIGH only — skip moderate and minor
  - Cherry-pick — I'll list the numbers to reject
  - Reject all — keep original text
```

4. **If cherry-pick:** user provides numbers to reject (e.g., "reject 5, 6"). Apply all others.

5. **Learn from rejections:**
   - If user rejects a specific pattern type repeatedly (across sessions), note it in voice-profile.md
   - Example: if user always keeps "rule of three" patterns, add to voice-profile: "Keeps tricolon/rule-of-three — intentional stylistic choice, don't strip"
   - Check voice-profile BEFORE proposing changes next time — skip patterns the user has consistently rejected

---

## Scan Mode (--scan)

Report AI tells in a file or directory without rewriting anything. Useful for auditing before publishing.

### Usage

```
/humanizer --scan README.md              # scan one file
/humanizer --scan docs/                  # scan all .md files in dir
/humanizer --scan .                      # scan current directory
```

### Output Format

```
AI Pattern Scan: docs/guide.md
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Score: 6/10 AI-likelihood (higher = more AI tells)

CRITICAL (2):
  L14: "Here's what you need to know:" — "Here's" opener
  L45: "delve into the intricacies" — AI vocabulary cluster

HIGH (3):
  L22: "serves as a powerful testament" — copula avoidance + significance inflation
  L38: "highlighting the importance of..." — superficial -ing phrase
  L51: "The future looks bright for..." — generic conclusion

MODERATE (1):
  L29: "innovation, inspiration, and insight" — rule of three

Summary: 6 patterns found. Run `/humanizer --doc` on this file to fix.
```

For directory scans, show per-file scores and a ranked list (worst offenders first).

When scanning, also report on:
- Burstiness estimate (visual scan of sentence-length variation)
- Buzzword density (count of swap-table matches)
- Parenthetical hedge count (Claude-specific)
- Bolded bullet count
- Signposting density (count of "Moreover," "Furthermore," "Additionally," etc.)

---

## Workflow Integration

### Handoff from /clean-slop

When `/clean-slop` encounters AI patterns in prose files (.md, .txt, README) that aren't code comments:
- It should suggest: "This file has prose AI patterns. Run `/humanizer --doc` for a deeper pass?"
- /clean-slop handles code artifacts (comments, docstrings); /humanizer handles prose

### Handoff to /humanizer

After any Write/Edit to markdown files, if the content was AI-generated in this session:
- The skill can be invoked manually: `/humanizer` on the output
- No auto-triggering (too noisy) — but the user can say "humanize that" after any output

### Integration with voice-profile.md

The humanizer both reads AND writes to voice-profile:
- **Reads:** calibration before rewriting (existing behavior)
- **Writes:** when chunk rejections reveal consistent preferences
  - Only append, never overwrite existing observations
  - Format: `- [humanizer] User keeps [pattern] — [inferred reason]`



