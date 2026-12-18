# Pillar-Based Portfolio Restructure Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the online-CV page flow with a responsive, evidence-led portfolio organised around four filterable skill pillars while preserving every current sample and GitHub Pages compatibility.

**Architecture:** Continue using the single static `index.html` file for markup, CSS and JavaScript. Recompose its existing sections, reuse its visual tokens and lightbox, add a small accessible filter controller, and add dependency-free Python regression tests for content and asset preservation.

**Tech Stack:** HTML5, CSS3, vanilla JavaScript, Python 3 standard library, GitHub Pages

**Spec:** `docs/superpowers/specs/2026-12-18-pillar-portfolio-restructure-design.md`

## Global Constraints

- Use only facts in the approved brief or current site; missing details use `[TO CONFIRM]` and missing outcomes use `[RESULT TO CONFIRM]`.
- Preserve every currently linked image, video and PDF; keep their existing paths and targets valid.
- Keep the current colours, fonts, profile photograph, introduction video and lightbox behaviour.
- Keep the implementation static with no framework, dependency install or build step.
- Use British spelling, short concrete sentences, no exclamation marks, no rhetorical questions and none of: `passionate`, `dynamic`, `leverage`, `results-driven`, `synergy`.
- The hero secondary action is `Contact me` linking to `#contact`; do not render a CV download control.
- The testimonial placeholders exist in source but the section remains hidden.

## Review Focus

- Filtering with an unknown or malformed pillar must fail safely by showing all cards rather than leaving an empty page.
- A direct URL to a case-study anchor must still reveal and focus the target even if a different filter was previously active.
- Hidden testimonial placeholders must not be visible, focusable or announced to assistive technology.
- Reused samples must remain discoverable exactly once or in an intentional case-study/archive context; no current link may silently disappear.
- Very narrow mobile widths must not create horizontal scrolling from filters, metrics, flow arrows, galleries or long placeholder text.

---

### Task 1: Establish preservation and structure regression tests

**Files:**
- Create: `tests/test_portfolio.py`
- Modify: `index.html`

**Interfaces:**
- Consumes: Current `index.html` at commit `5151669` and all 28 current local asset references.
- Produces: Dependency-free test helpers that later tasks extend; new hero, metrics and How I Work sections.

- [x] **Step 1: Write failing tests for the new opening structure**

Create `unittest` cases that parse `index.html` and assert:

- hero positioning and practical lines are exact;
- hero actions link to `#selected-work` and `#contact`;
- no `Download CV` text exists;
- the three exact headline numbers and labels exist;
- Audience, Insight, Content and Measure appear in that order;
- the exact thesis proof sentence exists;
- profile image and video references remain unchanged.

- [x] **Step 2: Run tests and verify RED**

Run: `python3 -m unittest tests.test_portfolio -v`

Expected: FAIL on missing new hero, metrics and flow content while preservation assertions pass.

- [x] **Step 3: Replace the hero copy and actions**

Modify the existing hero markup with the exact approved positioning/practical lines, retain `images/profile.jpg`, link `View my work` to `#selected-work`, and link `Contact me` to `#contact`.

- [x] **Step 4: Add headline numbers and How I Work**

Insert semantic sections after the existing introduction video. Add only short method descriptions that explain the four named steps without introducing new factual claims. Add the exact thesis proof sentence.

- [x] **Step 5: Add responsive styles for the opening sections**

Reuse existing design tokens. Metrics use a three-column desktop grid; the method uses a four-step desktop flow and a stacked mobile layout without horizontal overflow.

- [x] **Step 6: Run tests and verify GREEN**

Run: `python3 -m unittest tests.test_portfolio -v`

Expected: PASS.

- [x] **Step 7: Commit**

```bash
git add index.html tests/test_portfolio.py
git commit -m "Restructure portfolio introduction"
```

### Task 2: Build the selected-work case studies

**Files:**
- Modify: `index.html`
- Modify: `tests/test_portfolio.py`

**Interfaces:**
- Consumes: Opening structure from Task 1 and existing evidence blocks from the chronological Experience section.
- Produces: `#selected-work`, five `.case-study` elements, stable IDs and pillar data attributes consumed by Task 3 filtering.

- [x] **Step 1: Add failing case-study tests**

Assert the five exact IDs, their title/organisation/year/tag metadata, required context/action/result copy, correct placeholders, ordered template headings, and evidence references. Assert each case study has one or two valid pillar values.

- [x] **Step 2: Run tests and verify RED**

Run: `python3 -m unittest tests.test_portfolio -v`

Expected: FAIL because `#selected-work` and the case-study IDs do not exist.

- [x] **Step 3: Replace the chronological Experience section with Selected Work**

Create the five cards exactly from the spec:

- `skyteam-analysis`
- `skyteam-25th-anniversary`
- `skyteam-communications`
- `occam-content`
- `techpanda-content`

Use the shared template order and explicit placeholder copy. Preserve the two newsletter images, relevant Occam PDF URLs and two Techpanda screenshots inside their assigned cards.

- [x] **Step 4: Add filter controls and case-study styling**

Add the five buttons with `data-filter`, `aria-pressed`, and the existing visual language. Add tag styles, evidence grids and target offset styles for direct anchor links. Do not add filter behaviour yet.

- [x] **Step 5: Run tests and verify GREEN**

Run: `python3 -m unittest tests.test_portfolio -v`

Expected: PASS for content, structure, IDs and assigned samples.

- [x] **Step 6: Commit**

```bash
git add index.html tests/test_portfolio.py
git commit -m "Add pillar-based case studies"
```

### Task 3: Implement accessible case-study filtering and deep links

**Files:**
- Modify: `index.html`
- Modify: `tests/test_portfolio.py`

**Interfaces:**
- Consumes: Buttons with `data-filter` and cards with `data-pillars` from Task 2.
- Produces: `applyCaseStudyFilter(filter)` and hash-aware filter restoration.

- [x] **Step 1: Add failing interaction-contract tests**

Assert source-level contracts for:

- one delegated or per-button click handler;
- `aria-pressed` update;
- `.hidden` or equivalent card visibility state;
- `All` reset;
- unknown filter fallback to `all`;
- hash handling that reveals a matching case study before scrolling/focusing it;
- filter buttons are native `<button type="button">` controls.

- [x] **Step 2: Run tests and verify RED**

Run: `python3 -m unittest tests.test_portfolio -v`

Expected: FAIL because filter behaviour is absent.

- [x] **Step 3: Implement `applyCaseStudyFilter(filter)`**

Normalise the requested value against the four allowed pillar slugs plus `all`. Show matching cards, hide the rest, update `aria-pressed`, and default unknown values to `all`.

- [x] **Step 4: Implement hash-aware behaviour**

On initial load and `hashchange`, if the hash targets a case study, activate `all`, reveal the card, and move focus only when navigation originated from a user action so normal page loading remains non-disruptive.

- [x] **Step 5: Run tests and verify GREEN**

Run: `python3 -m unittest tests.test_portfolio -v`

Expected: PASS.

- [x] **Step 6: Browser-test the interaction**

Verify all five filters, keyboard activation, active states, an unknown-filter fallback through the function, `All` reset, and direct navigation to each of the five anchors.

- [x] **Step 7: Commit**

```bash
git add index.html tests/test_portfolio.py
git commit -m "Add accessible portfolio filtering"
```

### Task 4: Build More Work and consolidate remaining sections

**Files:**
- Modify: `index.html`
- Modify: `tests/test_portfolio.py`

**Interfaces:**
- Consumes: Evidence moved into full case studies in Task 2.
- Produces: compact archive, two education cards, one skills/tools section, hidden testimonials and preserved contact section.

- [ ] **Step 1: Add failing archive and preservation tests**

Capture the pre-restructure multiset of all current local `src` values and PDF `href` values in test fixtures. Assert after restructuring:

- every baseline reference remains present;
- no local reference points to a missing file;
- archive contains the specified SkyTeam, Jajanan, Occam and priscillatells items;
- duplicate evidence is intentional and bounded;
- MA content and three thesis images remain;
- BA programme, institution and dates exist without invented grade or description;
- exactly one visible Skills & Tools section exists;
- testimonial section contains two placeholder pairs and has `hidden`;
- existing contact values and targets remain unchanged.

- [ ] **Step 2: Run tests and verify RED**

Run: `python3 -m unittest tests.test_portfolio -v`

Expected: FAIL on the missing archive, BA card, consolidated skills section and testimonials.

- [ ] **Step 3: Add the More Work archive**

Create compact cards for the remaining SkyTeam, Jajanan and Occam evidence plus priscillatells.com. Preserve captions and direct links. Avoid long role narratives.

- [ ] **Step 4: Consolidate Education and Skills & Tools**

Keep the MA evidence and quantitative findings, add the fact-only BA card, merge the two existing skills sections and remove duplicate visible skill content.

- [ ] **Step 5: Add hidden testimonials and preserve Contact**

Insert two placeholder quote/name pairs inside `<section id="testimonials" hidden>`. Keep the current contact copy and links unchanged.

- [ ] **Step 6: Add archive and consolidated-section responsive styles**

Use existing card treatments. Ensure grids collapse cleanly and long PDF titles wrap.

- [ ] **Step 7: Run tests and verify GREEN**

Run: `python3 -m unittest tests.test_portfolio -v`

Expected: PASS for all content and preservation checks.

- [ ] **Step 8: Commit**

```bash
git add index.html tests/test_portfolio.py
git commit -m "Complete portfolio archive and profile sections"
```

### Task 5: Audit content, responsive rendering and production behaviour

**Files:**
- Modify: `index.html` only if a failing audit requires a fix
- Modify: `tests/test_portfolio.py` for each discovered regression before fixing it

**Interfaces:**
- Consumes: Complete static page from Tasks 1–4.
- Produces: verified production candidate with no unsupported copy, broken assets or responsive overflow.

- [ ] **Step 1: Add and run final content-policy tests**

Assert visible copy contains none of the forbidden buzzwords, exclamation marks or unsupported numeric results. Assert placeholders use only the approved forms. Run the full suite.

Run: `python3 -m unittest discover -s tests -v`

Expected: PASS.

- [ ] **Step 2: Validate HTML and repository references**

Run HTML parser validation, `git diff --check`, and a local-reference existence scan.

Expected: no structural errors, whitespace errors or missing files.

- [ ] **Step 3: Inspect desktop rendering**

At a desktop viewport, inspect section order, hero balance, metric hierarchy, method flow, all case-study cards, archive density, education, compact skills, hidden testimonials and contact. Exercise representative image lightboxes and every PDF/external link target.

- [ ] **Step 4: Inspect mobile rendering**

At a narrow mobile viewport, verify no horizontal overflow; filters wrap; flow becomes stacked; cards and galleries remain readable; contact details do not clip.

- [ ] **Step 5: Test reduced motion and keyboard use**

Verify focus visibility, logical tab order, button activation, filter state announcement, direct anchors and existing lightbox close behaviour. Honour the current reduced-motion rules or add them where new transitions require coverage.

- [ ] **Step 6: Fix each discovered issue test-first**

For every defect, add a regression assertion or reproducible browser check, observe failure, apply the minimal fix, and rerun the full suite.

- [ ] **Step 7: Commit**

```bash
git add index.html tests/test_portfolio.py
git commit -m "Polish responsive portfolio experience"
```

### Task 6: Deliver, publish and verify GitHub Pages

**Files:**
- Create: `/Users/priscilla/Documents/Codex/2026-10-22/i-x20/outputs/index.html`

**Interfaces:**
- Consumes: Verified production candidate from Task 5.
- Produces: downloadable complete file and live GitHub Pages deployment.

- [ ] **Step 1: Copy the complete verified `index.html` to outputs**

Verify source and deliverable SHA-256 hashes match.

- [ ] **Step 2: Run the final suite immediately before publication**

Run: `python3 -m unittest discover -s tests -v`

Expected: PASS with zero failures.

- [ ] **Step 3: Push `main`**

Run: `git push origin main`.

Expected: local `HEAD` equals `origin/main`.

- [ ] **Step 4: Wait for GitHub Pages deployment**

Verify the workflow for the pushed commit completes successfully.

- [ ] **Step 5: Verify the live page**

Fetch the cache-busted live HTML, rerun content/reference assertions against it, confirm representative images/PDFs return HTTP 200, and repeat filter/deep-link smoke tests in the browser.

- [ ] **Step 6: Report delivery**

Provide the complete downloadable `index.html`, live URL, exact changed-file list, commit hashes, verification evidence and every remaining `[TO CONFIRM]`/`[RESULT TO CONFIRM]` placeholder.
