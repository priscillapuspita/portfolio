"""Regression tests for the pillar-based portfolio page (index.html).

Standard library only. Run from the repository root:
    python3 -m unittest discover -s tests -v
"""

import re
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX = ROOT / "index.html"

VOID_ELEMENTS = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "source", "track", "wbr",
}


class Node:
    def __init__(self, tag, attrs, parent=None):
        self.tag = tag
        self.attrs = dict(attrs)
        self.parent = parent
        self.children = []

    def iter(self):
        for child in self.children:
            if isinstance(child, Node):
                yield child
                yield from child.iter()

    def find_all(self, tag=None, **attrs):
        return [
            node for node in self.iter()
            if (tag is None or node.tag == tag)
            and all(node.attrs.get(k.rstrip("_")) == v for k, v in attrs.items())
        ]

    def find(self, tag=None, **attrs):
        found = self.find_all(tag, **attrs)
        return found[0] if found else None

    def by_id(self, element_id):
        return self.find(id=element_id)

    def has_class(self, name):
        return name in (self.attrs.get("class") or "").split()

    def with_class(self, name):
        return [node for node in self.iter() if node.has_class(name)]

    def text(self):
        parts = []
        for child in self.children:
            parts.append(child.text() if isinstance(child, Node) else child)
        return re.sub(r"\s+", " ", "".join(parts)).strip()

    def visible_text(self):
        """Text a visitor can see: skips script, style and hidden subtrees."""
        if self.tag in ("script", "style") or "hidden" in self.attrs:
            return ""
        parts = []
        for child in self.children:
            parts.append(child.visible_text() if isinstance(child, Node) else child)
        return re.sub(r"\s+", " ", " ".join(parts)).strip()

    def is_hidden(self):
        node = self
        while node is not None:
            if "hidden" in node.attrs:
                return True
            node = node.parent
        return False


class TreeBuilder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("#document", {})
        self.current = self.root

    def handle_starttag(self, tag, attrs):
        node = Node(tag, attrs, self.current)
        self.current.children.append(node)
        if tag not in VOID_ELEMENTS:
            self.current = node

    def handle_startendtag(self, tag, attrs):
        self.current.children.append(Node(tag, attrs, self.current))

    def handle_endtag(self, tag):
        node = self.current
        while node is not self.root and node.tag != tag:
            node = node.parent
        if node is not self.root:
            self.current = node.parent

    def handle_data(self, data):
        self.current.children.append(data)


def load_source():
    return INDEX.read_text(encoding="utf-8")


def load_document(source=None):
    builder = TreeBuilder()
    builder.feed(source if source is not None else load_source())
    builder.close()
    return builder.root


class PortfolioTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = load_source()
        cls.doc = load_document(cls.source)
        cls.body = cls.doc.find("body")

    def section(self, element_id):
        node = self.doc.by_id(element_id)
        self.assertIsNotNone(node, f"#{element_id} is missing")
        return node


class OpeningStructureTests(PortfolioTestCase):
    POSITIONING = (
        "I make complex information clear for different audiences, "
        "and use data to check whether it worked."
    )
    PRACTICAL = (
        "Based in Lelystad · Authorised to work in the Netherlands · "
        "English (fluent), Dutch (B1–B2), Indonesian (native)"
    )
    THESIS_PROOF = (
        "For my MA thesis, I analysed 100 NASA and SpaceX Instagram posts in RStudio: "
        "NASA averaged 195.6 words per caption to tell stories, SpaceX 14.1 to show performance."
    )

    def hero(self):
        hero = self.body.with_class("hero")
        self.assertEqual(len(hero), 1)
        return hero[0]

    def test_hero_positioning_and_practical_lines_are_exact(self):
        hero_text = self.hero().visible_text()
        self.assertIn(self.POSITIONING, hero_text)
        self.assertIn(self.PRACTICAL, hero_text)

    def test_hero_actions_link_to_work_and_contact(self):
        links = {a.text(): a.attrs.get("href") for a in self.hero().find_all("a")}
        self.assertEqual(links.get("View my work"), "#selected-work")
        self.assertEqual(links.get("Contact me"), "#contact")

    def test_no_cv_download_control(self):
        self.assertNotIn("download cv", self.body.visible_text().lower())
        self.assertFalse([a for a in self.body.find_all("a") if "download" in a.attrs])

    def test_headline_numbers_and_labels(self):
        metrics = self.section("headline-numbers")
        items = [li.text() for li in metrics.find_all("li")]
        self.assertEqual(items, [
            "500K+ audience reached at SkyTeam",
            "18 member airlines coordinated",
            "50+ PR pieces written in Jakarta",
        ])

    def test_method_steps_in_order(self):
        method = self.section("how-i-work")
        steps = [li.find("h3").text() for li in method.find("ol").find_all("li")]
        self.assertEqual(steps, ["Audience", "Insight", "Content", "Measure"])

    def test_thesis_proof_sentence(self):
        self.assertIn(self.THESIS_PROOF, self.section("how-i-work").visible_text())

    def test_opening_section_order(self):
        order = [node.attrs.get("id") or node.attrs.get("class") for node in self.body.find_all("section")]
        hero = order.index("hero")
        self.assertEqual(order[hero:hero + 4], [
            "hero", "intro-video-section", "headline-numbers", "how-i-work",
        ])

    def test_profile_image_and_intro_video_unchanged(self):
        self.assertIsNotNone(self.hero().find("img", src="images/profile.jpg"))
        video = self.body.find("video")
        self.assertEqual(video.attrs.get("poster"), "images/priscilla-intro-poster.jpg")
        self.assertIsNotNone(video.find("source", src="videos/priscilla-intro.mp4"))


PILLARS = {
    "content": "Content & storytelling",
    "communications": "Communications & stakeholders",
    "events": "Events & projects",
    "data": "Data & insight",
}

RESULT_PLACEHOLDER = "[RESULT TO CONFIRM]"
DETAIL_PLACEHOLDER = "[TO CONFIRM]"

CASE_STUDIES = {
    "skyteam-analysis": {
        "title": "What was and wasn't landing",
        "meta": "SkyTeam Airline Alliance · 2025–2026",
        "pillars": ["data", "communications"],
        "context": "SkyTeam communicates with internal and external, B2B and B2C audiences across 18 member airlines.",
        "did": (
            "On my own initiative, I analysed which internal and external communications were and weren't working. "
            "I found that SkyTeam's blend of travel and business tones stood out against competitors, while product "
            "and sustainability messages were getting lost. I presented recommendations to the team."
        ),
        "result": RESULT_PLACEHOLDER,
        "samples": [],
    },
    "skyteam-25th-anniversary": {
        "title": "SkyTeam's 25th anniversary, Paris",
        "meta": "SkyTeam Airline Alliance · November 2025",
        "pillars": ["events"],
        "context": "SkyTeam's 25th anniversary event took place in Paris in November 2025.",
        "did": "Briefed venues and vendors; supported communications, logistics and on-site delivery.",
        "result": RESULT_PLACEHOLDER,
        "samples": [],
    },
    "skyteam-communications": {
        "title": "Internal and partner communications",
        "meta": "SkyTeam Airline Alliance · 2025–2026",
        "pillars": ["communications"],
        "context": "InHouse served staff and InTouch supported communications for 18 member airlines.",
        "did": (
            "Managed content calendars, stakeholder input and approvals in ClickUp. "
            "Helped automate approval requests and restructure content workflows."
        ),
        "result": "Improved recurring processes by 25%.",
        "samples": [
            "images/skyteam/newsletters/InHouse_InTouch_Feb_2025.png",
            "images/skyteam/newsletters/Newsletter_Screenshot_2.png",
        ],
    },
    "occam-content": {
        "title": "Content for international clients",
        "meta": "Occam Komunikasi · 2022–2023",
        "pillars": ["content", "communications"],
        "context": "Managed eight concurrent client projects in Jakarta.",
        "did": (
            "Wrote 50+ press releases, articles, reports, presentations and social posts. "
            "Published work included Allianz, Kearney and NZTE Industry 4.0 material."
        ),
        "result": RESULT_PLACEHOLDER,
        "samples": [
            "pdfs/occam/Allianz_Women_Empowerment.pdf",
            "pdfs/occam/Allianz_Tips_Ramadan.pdf",
            "pdfs/occam/Allianz_Rainfall_Flood_Risk.pdf",
            "pdfs/occam/Kearney_Digital_Health_Applications.pdf",
            "pdfs/occam/Kearney_Women_Leadership.pdf",
            "pdfs/occam/NZTE_Industry_4_Food_Beverage.pdf",
            "pdfs/occam/NZTE_Industry_4_Technology.pdf",
        ],
    },
    "techpanda-content": {
        "title": "Consumer technology content",
        "meta": "Techpanda.nl · 2026–now",
        "pillars": ["content", "data"],
        "context": "Produced 10+ consumer technology buying guides.",
        "did": (
            "Used keyword research, headings, meta titles and descriptions, internal linking and Google Analytics. "
            "Used generative AI for ideation, structure and editing, and fact-checked every claim."
        ),
        "result": RESULT_PLACEHOLDER,
        "samples": [
            "images/techpanda/techpanda-homepage.png",
            "images/techpanda/techpanda-advice.png",
        ],
    },
}

TEMPLATE_HEADINGS = ["Context", "What I did", "Result", "Samples and links"]


def local_refs(node):
    """Local src/poster values and PDF hrefs inside a node, in document order."""
    refs = []
    for element in node.iter():
        for attr in ("src", "poster"):
            value = element.attrs.get(attr)
            if value and not value.startswith(("http:", "https:", "data:")):
                refs.append(value)
        href = element.attrs.get("href") or ""
        if href.endswith(".pdf"):
            refs.append(href)
    return refs


def template_blocks(card):
    """Map each template heading inside a case study to the text that follows it."""
    blocks, current = {}, None
    for child in card.children:
        if not isinstance(child, Node):
            continue
        if child.tag == "h4":
            current = child.text()
            blocks[current] = []
        elif current:
            blocks[current].append(child)
    return blocks


class CaseStudyTests(PortfolioTestCase):
    def cards(self):
        return self.section("selected-work").with_class("case-study")

    def test_selected_work_has_five_case_studies_in_order(self):
        self.assertEqual([card.attrs.get("id") for card in self.cards()], list(CASE_STUDIES))

    def test_case_study_metadata(self):
        for card in self.cards():
            spec = CASE_STUDIES[card.attrs["id"]]
            with self.subTest(card=card.attrs["id"]):
                self.assertEqual(card.tag, "article")
                self.assertEqual(card.find("h3").text(), spec["title"])
                meta = card.with_class("case-meta")[0]
                self.assertTrue(meta.text().startswith(spec["meta"]))
                tags = [tag.text() for tag in meta.with_class("pillar-tag")]
                self.assertEqual(tags, [PILLARS[p] for p in spec["pillars"]])

    def test_case_study_pillars_are_valid(self):
        for card in self.cards():
            pillars = card.attrs.get("data-pillars", "").split()
            with self.subTest(card=card.attrs["id"]):
                self.assertIn(len(pillars), (1, 2))
                self.assertTrue(set(pillars) <= set(PILLARS))
                self.assertEqual(pillars, CASE_STUDIES[card.attrs["id"]]["pillars"])

    def test_case_study_template_order_and_copy(self):
        for card in self.cards():
            spec = CASE_STUDIES[card.attrs["id"]]
            with self.subTest(card=card.attrs["id"]):
                headings = [h.text() for h in card.children if isinstance(h, Node) and h.tag == "h4"]
                self.assertEqual(headings, TEMPLATE_HEADINGS)
                blocks = template_blocks(card)
                text = {k: " ".join(n.text() for n in v) for k, v in blocks.items()}
                self.assertEqual(text["Context"], spec["context"])
                self.assertEqual(text["What I did"], spec["did"])
                self.assertEqual(text["Result"], spec["result"])

    def test_case_study_samples(self):
        for card in self.cards():
            spec = CASE_STUDIES[card.attrs["id"]]
            with self.subTest(card=card.attrs["id"]):
                samples = template_blocks(card)["Samples and links"]
                refs = [ref for node in samples for ref in local_refs(node)]
                self.assertEqual(refs, spec["samples"])
                if not spec["samples"]:
                    self.assertEqual(" ".join(n.text() for n in samples), DETAIL_PLACEHOLDER)

    def test_filter_controls(self):
        buttons = self.section("selected-work").find_all("button")
        self.assertEqual(
            [(b.attrs.get("data-filter"), b.text()) for b in buttons],
            [("all", "All")] + list(PILLARS.items()),
        )
        for button in buttons:
            with self.subTest(button=button.text()):
                self.assertEqual(button.attrs.get("type"), "button")
                expected = "true" if button.attrs["data-filter"] == "all" else "false"
                self.assertEqual(button.attrs.get("aria-pressed"), expected)

    def test_old_experience_section_removed(self):
        self.assertIsNone(self.doc.by_id("experience"))
        self.assertFalse(self.body.find_all("a", href="#experience"))


class FilterBehaviourContractTests(PortfolioTestCase):
    """Source-level contracts; runtime behaviour is checked in the browser."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.script = "\n".join(re.findall(r"<script>(.*?)</script>", cls.source, re.S))

    def function_body(self, name):
        match = re.search(r"function " + name + r"\([^)]*\) \{(.*?)\n        \}", self.script, re.S)
        self.assertIsNotNone(match, f"{name} is missing")
        return match.group(1)

    def test_filter_function_normalises_unknown_values_to_all(self):
        self.assertRegex(
            self.script,
            r"const PILLARS = \['all', 'content', 'communications', 'events', 'data'\];",
        )
        body = self.function_body("applyCaseStudyFilter")
        self.assertIn("PILLARS.includes(filter) ? filter : 'all'", body)

    def test_filter_function_updates_visibility_and_pressed_state(self):
        body = self.function_body("applyCaseStudyFilter")
        self.assertIn(".hidden = ", body)
        self.assertIn("setAttribute('aria-pressed'", body)
        self.assertIn("active === 'all'", body)

    def test_single_delegated_click_handler(self):
        self.assertEqual(self.script.count("addEventListener('click'"), 1)
        self.assertIn("querySelector('.filter-bar').addEventListener('click'", self.script)
        self.assertIn("closest('.filter-btn')", self.script)

    def test_filter_result_is_announced(self):
        status = self.section("filter-status")
        self.assertEqual(status.attrs.get("role"), "status")
        self.assertIn("filterStatus.textContent", self.function_body("applyCaseStudyFilter"))

    def test_hash_reveals_case_study_before_focusing(self):
        self.assertIn("window.addEventListener('hashchange', () => revealCaseStudyFromHash(true))", self.script)
        self.assertIn("revealCaseStudyFromHash(false);", self.script)
        body = self.function_body("revealCaseStudyFromHash")
        reveal = body.index("applyCaseStudyFilter('all')")
        self.assertLess(reveal, body.index("scrollIntoView"))
        self.assertLess(reveal, body.index(".focus("))
        self.assertIn("if (moveFocus)", body)

    def test_case_studies_are_programmatically_focusable(self):
        for card in self.body.with_class("case-study"):
            with self.subTest(card=card.attrs["id"]):
                self.assertEqual(card.attrs.get("tabindex"), "-1")

    def test_in_page_links_keep_native_hash_navigation(self):
        self.assertNotIn("preventDefault", self.script)
        self.assertIn("scroll-behavior: smooth", self.source)


# Every local src/poster value and PDF href on the page at commit 5151669.
BASELINE_REFS = [
    "images/profile.jpg",
    "images/priscilla-intro-poster.jpg",
    "videos/priscilla-intro.mp4",
    "images/techpanda/techpanda-homepage.png",
    "images/techpanda/techpanda-advice.png",
    "images/skyteam/inflight/skyteam_article_jan_2026.jpg",
    "images/skyteam/instagram/social_1.png",
    "images/skyteam/instagram/social_2.png",
    "images/skyteam/instagram/social_3.png",
    "images/skyteam/newsletters/InHouse_InTouch_Feb_2025.png",
    "images/skyteam/newsletters/Newsletter_Screenshot_2.png",
    "images/jajanan/jajanan_post_1.jpg",
    "images/jajanan/jajanan_post_2.jpg",
    "images/jajanan/jajanan_post_3.jpg",
    "pdfs/occam/Allianz_Women_Empowerment.pdf",
    "pdfs/occam/Allianz_Tips_Ramadan.pdf",
    "pdfs/occam/Allianz_Rainfall_Flood_Risk.pdf",
    "pdfs/occam/Kearney_Digital_Health_Applications.pdf",
    "pdfs/occam/Kearney_Women_Leadership.pdf",
    "pdfs/occam/NZTE_Industry_4_Food_Beverage.pdf",
    "pdfs/occam/NZTE_Industry_4_Technology.pdf",
    "pdfs/occam/Zumba_Step_Into_Happy.pdf",
    "pdfs/occam/Zumba_20th_Anniversary.pdf",
    "images/occam/events/traveloka_vaccination.jpg",
    "images/occam/events/kearney_women_event.jpg",
    "images/occam/events/ipot_launch_event.jpg",
    "images/thesis/thesis-abstract.png",
    "images/thesis/spacex-wordcloud.png",
    "images/thesis/nasa-wordcloud.png",
]

# External and contact targets present at commit 5151669.
BASELINE_EXTERNAL = [
    "https://priscillatells.com",
    "mailto:priscillapuspita11@gmail.com",
    "tel:+31616266402",
    "https://linkedin.com/in/priscillapuspita",
]


class PreservationTests(PortfolioTestCase):
    def test_every_baseline_reference_appears_exactly_once(self):
        refs = local_refs(self.body)
        self.assertEqual(sorted(refs), sorted(BASELINE_REFS))

    def test_every_local_reference_resolves(self):
        for element in self.doc.iter():
            for attr in ("src", "href", "poster"):
                value = element.attrs.get(attr)
                if not value or value.startswith(("#", "http:", "https:", "mailto:", "tel:", "data:")):
                    continue
                with self.subTest(ref=value):
                    self.assertTrue((ROOT / value).is_file(), f"{value} does not exist")

    def test_external_targets_preserved(self):
        hrefs = [a.attrs.get("href") for a in self.body.find_all("a")]
        for target in BASELINE_EXTERNAL:
            with self.subTest(target=target):
                self.assertEqual(hrefs.count(target), 1)

    def test_in_page_links_resolve_to_visible_sections(self):
        for a in self.body.find_all("a"):
            href = a.attrs.get("href", "")
            if href.startswith("#") and len(href) > 1:
                with self.subTest(href=href):
                    target = self.doc.by_id(href[1:])
                    self.assertIsNotNone(target)
                    self.assertFalse(target.is_hidden())

    def test_full_section_order(self):
        order = [node.attrs.get("id") or node.attrs.get("class") for node in self.body.find_all("section")]
        self.assertEqual(order, [
            "hero", "intro-video-section", "headline-numbers", "how-i-work", "selected-work",
            "more-work", "education", "skills", "testimonials", "contact",
        ])


class ArchiveTests(PortfolioTestCase):
    def archive(self):
        return self.section("more-work")

    def test_archive_samples(self):
        self.assertEqual(sorted(local_refs(self.archive())), sorted([
            "images/skyteam/inflight/skyteam_article_jan_2026.jpg",
            "images/skyteam/instagram/social_1.png",
            "images/skyteam/instagram/social_2.png",
            "images/skyteam/instagram/social_3.png",
            "images/jajanan/jajanan_post_1.jpg",
            "images/jajanan/jajanan_post_2.jpg",
            "images/jajanan/jajanan_post_3.jpg",
            "pdfs/occam/Zumba_Step_Into_Happy.pdf",
            "pdfs/occam/Zumba_20th_Anniversary.pdf",
            "images/occam/events/traveloka_vaccination.jpg",
            "images/occam/events/kearney_women_event.jpg",
            "images/occam/events/ipot_launch_event.jpg",
        ]))

    def test_archive_captions_and_links(self):
        text = self.archive().visible_text()
        for caption in [
            "January 2026 Edition", "Menu Showcase", "Grand Opening", "Opening Promo",
            "Step into Happy Platform", "20th Anniversary", "Traveloka COVID-19 Vaccination Initiative",
            "Empowering Women by Kearney", "IPOT Platform Launch",
        ]:
            with self.subTest(caption=caption):
                self.assertIn(caption, text)
        self.assertIsNotNone(self.archive().find("a", href="https://priscillatells.com"))

    def test_archive_has_no_role_narratives(self):
        self.assertFalse(self.archive().find_all("ul"))
        self.assertEqual(len(self.archive().with_class("archive-card")), 4)


class ProfileSectionTests(PortfolioTestCase):
    def test_ma_card_preserves_thesis_evidence(self):
        cards = self.section("education").with_class("education-card")
        self.assertEqual(len(cards), 2)
        ma = cards[0]
        self.assertEqual(ma.find("h3").text(), "MA Media Studies – Datafication and Digital Literacy")
        text = ma.visible_text()
        for fact in ["University of Groningen", "2023–2026", "Overall grade: 8.1",
                     "NASA and SpaceX Science Communication on Instagram", "100 Instagram posts",
                     "195.6", "14.1"]:
            with self.subTest(fact=fact):
                self.assertIn(fact, text)
        self.assertEqual(sorted(local_refs(ma)), [
            "images/thesis/nasa-wordcloud.png",
            "images/thesis/spacex-wordcloud.png",
            "images/thesis/thesis-abstract.png",
        ])

    def test_ba_card_is_fact_only(self):
        ba = self.section("education").with_class("education-card")[1]
        self.assertEqual(
            [node.text() for node in ba.children if isinstance(node, Node)],
            ["BA International Relations", "Parahyangan Catholic University", "2016–2020"],
        )

    def test_single_skills_section(self):
        headings = [h.text() for h in self.body.find_all("h2") if "skill" in h.text().lower()]
        self.assertEqual(headings, ["Skills and tools"])
        self.assertIsNone(self.doc.by_id("expertise"))
        self.assertIsNone(self.doc.by_id("projects"))

    def test_skills_are_merged_without_duplicates(self):
        items = [li.text() for li in self.section("skills").find_all("li")]
        lowered = [item.lower() for item in items]
        self.assertEqual(len(lowered), len(set(lowered)), "duplicate skill entries")
        for tool in ["HubSpot", "Meltwater", "Google Analytics", "Premiere Pro", "CapCut", "Canva",
                     "Photoshop", "ClickUp", "Hootsuite", "WordPress", "Notion", "ChatGPT", "Codex",
                     "Claude", "RStudio", "Microsoft Office", "Instagram", "TikTok", "LinkedIn"]:
            with self.subTest(tool=tool):
                self.assertEqual(sum(tool in item for item in items), 1)

    def test_testimonials_hidden_placeholders(self):
        section = self.section("testimonials")
        self.assertIn("hidden", section.attrs)
        figures = section.find_all("figure")
        self.assertEqual(
            [(f.find("blockquote").text(), f.find("figcaption").text()) for f in figures],
            [("[QUOTE]", "[NAME, ROLE, ORGANISATION]")] * 2,
        )
        self.assertFalse(self.body.find_all("a", href="#testimonials"))
        self.assertNotIn("[QUOTE]", self.body.visible_text())

    def test_contact_unchanged(self):
        contact = self.section("contact")
        self.assertEqual(contact.find("h2").text(), "Let's Connect")
        text = contact.visible_text()
        for value in ["Let's work together.", "Lelystad, NL", "priscillapuspita11@gmail.com",
                      "+31 616 266402", "linkedin.com/in/priscillapuspita"]:
            with self.subTest(value=value):
                self.assertIn(value, text)


if __name__ == "__main__":
    unittest.main()
