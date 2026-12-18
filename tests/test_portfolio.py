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


if __name__ == "__main__":
    unittest.main()
