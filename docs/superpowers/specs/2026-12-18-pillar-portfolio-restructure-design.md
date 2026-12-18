# Pillar-Based Portfolio Restructure Design

## Intent

Turn the existing online-CV portfolio into one evidence-led portfolio for communications, content, marketing, training, events and data-leaning roles in the Netherlands. The page should lead with outcomes and ways of working, then organise evidence by transferable skill rather than employer chronology.

## Audience and purpose

The primary audience is Dutch employers and hiring teams reviewing Priscilla Puspita for communications, content, marketing, training, events and data-leaning roles. A visitor should understand her positioning quickly, see quantified proof, filter work by the capability relevant to the vacancy, and link directly to an individual case study from a cover letter.

## Goals

- Replace the online-CV flow with a pillar-based portfolio.
- Preserve the current visual identity: colours, typography, profile photo, introduction video and general visual character.
- Keep every currently linked image, video and PDF available on the redesigned page.
- Use only facts supplied in the approved brief or already present on the current site.
- Mark missing evidence or outcomes with `[TO CONFIRM]` or `[RESULT TO CONFIRM]`.
- Keep the site static, responsive and deployable directly to GitHub Pages.
- Provide stable anchor IDs for every full case study.

## Non-goals and anti-goals

- Do not turn the page back into a chronological CV.
- Do not introduce a framework, package manager or build step.
- Do not invent results, clients, tools, numbers, quotations or evidence.
- Do not remove any existing linked sample, image, video or PDF.
- Do not use buzzwords, exclamation marks, rhetorical questions or American spelling.
- Do not show incomplete testimonials to visitors.
- Do not show an unavailable CV download control.

## Constraints

- Implementation remains plain HTML, CSS and JavaScript in the existing `index.html` and asset directories.
- The site must work when served by GitHub Pages without compilation.
- The “Contact me” hero button replaces the unavailable “Download CV” button and scrolls to `#contact`.
- Existing asset paths and PDF targets remain valid.
- The current repository is authoritative: local and remote `main` both point to commit `5151669`; all 28 current local references resolve.

## Approaches considered

### Selected: restructure the existing static page in place

Recompose the current `index.html`, retain its design tokens and media behaviour, add the new sections and a small client-side filter. This preserves the established visual identity, all current assets and GitHub Pages simplicity.

### Rejected: rebuild in a frontend framework

A React or similar rebuild could make filtering componentised, but it would add a build system and increase the risk of losing current media, links and styling. That conflicts with the static-site constraint.

### Rejected: keep the current role-by-role structure and add pillar labels

This would be cheaper but would not meet the central goal: visitors would still encounter an online CV rather than a results-led portfolio organised around transferable capabilities.

## Information architecture

The page appears in this order:

1. Hero
2. Headline numbers
3. How I work
4. Selected work: filter controls and five full case-study cards
5. More work archive
6. Education
7. Skills and tools
8. Hidden testimonials
9. Contact

The existing navigation is updated to point to meaningful sections in the new flow without adding unsupported destinations.

## Hero

- Name: `Priscilla Puspita`
- Positioning: `I make complex information clear for different audiences, and use data to check whether it worked.`
- Practical line: `Based in Lelystad · Authorised to work in the Netherlands · English (fluent), Dutch (B1–B2), Indonesian (native)`
- Primary button: `View my work`, linking to `#selected-work`
- Secondary button: `Contact me`, linking to `#contact`
- Retain the current profile photograph.
- Keep the existing introduction video immediately after the hero.

## Headline numbers

Three large, responsive proof points:

- `500K+` — audience reached at SkyTeam
- `18` — member airlines coordinated
- `50+` — PR pieces written in Jakarta

These are proof statements, not decorative metrics; they remain text-native and accessible.

## How I work

A horizontal four-step flow on wide screens and a readable vertical/stacked flow on small screens:

1. Audience
2. Insight
3. Content
4. Measure

Each step receives one short, plain line derived from this method. The implementation must not introduce new claims or tools. Beneath the flow:

`For my MA thesis, I analysed 100 NASA and SpaceX Instagram posts in RStudio: NASA averaged 195.6 words per caption to tell stories, SpaceX 14.1 to show performance.`

## Pillars and filtering

Filter buttons:

- All
- Content & storytelling
- Communications & stakeholders
- Events & projects
- Data & insight

Each full case-study card stores one or two pillar values in a data attribute. Clicking a filter shows matching cards and hides non-matching cards without reloading. The active button exposes its selected state visually and with `aria-pressed`. “All” restores all cards. The filter remains usable with keyboard navigation and honours the existing responsive layout.

## Case-study template

Every full card contains, in this order:

1. Title
2. Organisation · year · one or two pillar tags
3. Context
4. What I did
5. Result
6. Samples/links

Every card receives a stable anchor ID. Unknown details use `[TO CONFIRM]`; missing outcomes use `[RESULT TO CONFIRM]`.

### Case study 1: What was and wasn’t landing

- Anchor: `#skyteam-analysis`
- Organisation/year: SkyTeam Airline Alliance · 2025–2026
- Pillars: Data & insight; Communications & stakeholders
- Context: `SkyTeam communicates with internal and external, B2B and B2C audiences across 18 member airlines.`
- What I did: `On my own initiative, I analysed which internal and external communications were and weren't working. I found that SkyTeam's blend of travel and business tones stood out against competitors, while product and sustainability messages were getting lost. I presented recommendations to the team.`
- Result: `[RESULT TO CONFIRM]`
- Samples/links: `[TO CONFIRM]`, because the current public assets do not directly evidence this analysis.

### Case study 2: SkyTeam’s 25th anniversary, Paris

- Anchor: `#skyteam-25th-anniversary`
- Organisation/year: SkyTeam Airline Alliance · November 2025
- Pillar: Events & projects
- Context: SkyTeam’s 25th anniversary event took place in Paris in November 2025.
- What I did: Briefed venues and vendors; supported communications, logistics and on-site delivery.
- Result: `[RESULT TO CONFIRM]`
- Samples/links: `[TO CONFIRM]`, because the current site has no confirmed Paris-event sample.

### Case study 3: Internal and partner communications

- Anchor: `#skyteam-communications`
- Organisation/year: SkyTeam Airline Alliance · 2025–2026
- Pillar: Communications & stakeholders
- Context: InHouse served staff and InTouch supported communications for 18 member airlines.
- What I did: Managed content calendars, stakeholder input and approvals in ClickUp. Helped automate approval requests and restructure content workflows.
- Result: `Improved recurring processes by 25%.`
- Samples/links: the current InHouse/InTouch composite image and the second newsletter screenshot.

### Case study 4: Content for international clients

- Anchor: `#occam-content`
- Organisation/year: Occam Komunikasi · 2022–2023
- Pillars: Content & storytelling; Communications & stakeholders
- Context: Managed eight concurrent client projects in Jakarta.
- What I did: Wrote 50+ press releases, articles, reports, presentations and social posts. Published work included Allianz, Kearney and NZTE Industry 4.0 material.
- Result: `[RESULT TO CONFIRM]`
- Samples/links: existing Allianz, Kearney and NZTE PDF links. The link text remains specific and the underlying PDF targets remain unchanged.

### Case study 5: Consumer technology content

- Anchor: `#techpanda-content`
- Organisation/year: Techpanda.nl · 2026–now
- Pillars: Content & storytelling; Data & insight
- Context: Produced 10+ consumer technology buying guides.
- What I did: Used keyword research, headings, meta titles and descriptions, internal linking and Google Analytics. Used generative AI for ideation, structure and editing, and fact-checked every claim.
- Result: `[RESULT TO CONFIRM]`
- Samples/links: existing Techpanda homepage and advice-page screenshots.

## More work archive

The archive uses smaller cards with short labels and direct samples; it does not repeat long case-study narratives.

- SkyTeam in-flight article, retaining `January 2026 Edition`
- Three SkyTeam Instagram posts
- Any SkyTeam newsletter sample not already surfaced in the full communications case study
- Three Jajanan social posts: Menu Showcase, Grand Opening and Opening Promo
- Remaining Occam PDFs not already surfaced in the full Occam case study, including the Zumba work
- Occam event images: Traveloka vaccination initiative, Kearney Empowering Women and IPOT platform launch
- priscillatells.com external link

No currently linked sample disappears. Duplicate display should be avoided where a sample already appears in a full case study, but the asset remains linked from at least one place.

## Education

### MA Media Studies – Datafication and Digital Literacy

- University of Groningen
- 2023–2026
- Grade 8.1
- Preserve the current thesis abstract, methodology text, `195.6` versus `14.1` finding, thesis abstract image and NASA/SpaceX word clouds.

### BA International Relations

- Parahyangan Catholic University
- 2016–2020

No grade or additional BA description is added.

## Skills and tools

Merge the current top “Tools & Skills” chips and lower “Additional Skills & Languages” content into one compact section near the bottom. Deduplicate repeated tools and capability labels. Preserve facts already present; do not introduce new tools. Language proficiency is not repeated here because it appears in the hero practical line unless the existing design requires a compact accessible repetition.

## Testimonials

Create the markup for two testimonials:

- `[QUOTE]`
- `[NAME, ROLE, ORGANISATION]`

The entire section is hidden using the HTML `hidden` attribute until real content replaces the placeholders. It is not reachable through navigation while hidden.

## Contact

Keep the current contact section, location, email, phone and LinkedIn links. The hero’s `Contact me` button scrolls here.

## Visual and responsive behaviour

- Reuse the current palette, fonts, button language, card character, radii and shadows.
- Add layout CSS only where required for metrics, flow, filters, full case studies and compact archive cards.
- Preserve current lightbox behaviour for images.
- Ensure cards, filters and proof points wrap cleanly on mobile without horizontal overflow.
- Do not convert text to images or replace existing evidence with decorative artwork.

## Tone and content rules

- Human, plain and concrete.
- Short sentences.
- British spelling.
- No buzzwords: “passionate”, “dynamic”, “leverage”, “results-driven”, “synergy”.
- No exclamation marks or rhetorical questions.
- No invented numbers, results, clients, quotes or tools.
- Use the exact placeholder forms specified by the brief.

## Verification

- Compare the pre-change and post-change sets of current media and PDF targets; every current linked item must remain reachable.
- Verify all five stable anchor IDs.
- Test every filter, active state and “All” reset with mouse and keyboard.
- Verify both hero buttons scroll to the intended sections.
- Confirm the testimonial section is hidden from visual and accessibility flows.
- Check desktop and mobile layouts for overflow, clipping and readable ordering.
- Verify the live GitHub Pages deployment after publication.
- Audit visible copy for forbidden buzzwords, American spelling in newly written text, invented facts and unsupported results.

