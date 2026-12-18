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


if __name__ == "__main__":
    unittest.main()
