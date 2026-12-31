"""Independent homepage link regression coverage using only the standard library."""

from html.parser import HTMLParser
from pathlib import Path
import unittest


SCHOLAR_URL = "https://scholar.google.com/citations?user=44hz4NAAAAAJ&hl=en"
VOID_ELEMENTS = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "param", "source", "track", "wbr",
}


class LinksParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.groups = []
        self.active_anchors = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "links" in (attrs.get("class") or "").split():
            self.groups.append([])
            group = self.groups[-1]
        else:
            group = self.stack[-1][1] if self.stack else None
        if tag == "a" and group is not None:
            anchor = {"attrs": attrs, "text": ""}
            group.append(anchor)
            self.active_anchors.append((len(self.stack), anchor))
        if tag not in VOID_ELEMENTS:
            self.stack.append((tag, group))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID_ELEMENTS:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        for index in range(len(self.stack) - 1, -1, -1):
            if self.stack[index][0] == tag:
                del self.stack[index:]
                self.active_anchors = [
                    item for item in self.active_anchors if item[0] < index
                ]
                break

    def handle_data(self, data):
        for _, anchor in self.active_anchors:
            anchor["text"] += data


class GoogleScholarTests(unittest.TestCase):
    def assert_scholar_contract(self, source):
        parser = LinksParser()
        parser.feed(source)
        parser.close()
        self.assertEqual(len(parser.groups), 1, "Expected exactly one .links group")
        anchors = parser.groups[0]
        labels = [" ".join(anchor["text"].split()) for anchor in anchors]
        for label in ("LinkedIn", "Google Scholar", "Email"):
            self.assertEqual(labels.count(label), 1, f"Expected one {label!r}; got {labels!r}")
        linkedin_index = labels.index("LinkedIn")
        self.assertEqual(
            labels[linkedin_index:linkedin_index + 3],
            ["LinkedIn", "Google Scholar", "Email"],
            f"Expected consecutive LinkedIn, Google Scholar, Email; got {labels!r}",
        )
        linkedin = anchors[linkedin_index]["attrs"]
        scholar = anchors[labels.index("Google Scholar")]["attrs"]
        self.assertEqual(scholar.get("href"), SCHOLAR_URL, "Decoded Scholar href differs")
        self.assertEqual(
            sum(anchor["attrs"].get("href") == SCHOLAR_URL for anchor in anchors),
            1,
            "Expected exactly one Scholar destination inside .links",
        )
        self.assertEqual(linkedin.get("target"), "_blank", "LinkedIn target differs")
        self.assertEqual(scholar.get("target"), linkedin.get("target"), "Scholar target differs")
        linkedin_rel = set((linkedin.get("rel") or "").split())
        scholar_rel = set((scholar.get("rel") or "").split())
        self.assertEqual(linkedin_rel, {"noopener", "noreferrer"}, "LinkedIn rel differs")
        self.assertEqual(scholar_rel, linkedin_rel, "Scholar rel differs")

    def test_homepage_google_scholar(self):
        homepage = Path(__file__).resolve().parents[1] / "public" / "index.html"
        self.assert_scholar_contract(homepage.read_text(encoding="utf-8"))

    def test_parser_scope_and_entity_decoding(self):
        self.assert_scholar_contract(self.fixture())

    def test_invalid_links_fail(self):
        source = self.fixture()
        scholar = '<a href="' + SCHOLAR_URL.replace("&", "&amp;") + '" target="_blank" rel="noopener noreferrer">Google Scholar</a>'
        variants = {
            "duplicate": source.replace(scholar, scholar + scholar),
            "wrong query": source.replace("44hz4NAAAAAJ", "synthetic-wrong-user"),
            "missing target": source.replace(scholar, scholar.replace(' target="_blank"', "")),
            "missing rel": source.replace(scholar, scholar.replace(' rel="noopener noreferrer"', "")),
            "wrong order": source.replace(scholar, "").replace("</div>", scholar + "</div>"),
            "missing group": source.replace('class="extra links"', 'class="extra"'),
            "ambiguous group": source + '<div class="links"></div>',
        }
        for name, invalid_source in variants.items():
            with self.subTest(name=name):
                with self.assertRaises(AssertionError):
                    self.assert_scholar_contract(invalid_source)

    @staticmethod
    def fixture():
        return (
            '<a href="outside">Google Scholar</a><div class="extra links">'
            '<a href="https://example.test/profile" target="_blank" rel="noreferrer noopener">LinkedIn</a>'
            '<a href="https://scholar.google.com/citations?user=44hz4NAAAAAJ&amp;hl=en" target="_blank" rel="noopener noreferrer">Google Scholar</a>'
            '<span><a href="mailto:synthetic@example.test">Email</a></span></div>'
            '<a href="outside">Google Scholar</a>'
        )


if __name__ == "__main__":
    unittest.main()
