"""Static integration checks for the dashboard's UI styling and favicon."""
import re
import unittest
from pathlib import Path
from xml.etree import ElementTree

SITE = Path(__file__).resolve().parents[1] / "site"


class SiteTest(unittest.TestCase):
    def test_all_statuses_have_full_row_backgrounds(self):
        script = (SITE / "app.js").read_text()
        css = (SITE / "style.css").read_text()
        self.assertIn('el("div", "workflow " + kind)', script)
        self.assertIn('el("div", "badge", statusLabel(wf))', script)
        self.assertIn('const run = completedRun(wf)', script)
        self.assertIn('data = await loadStatus("./status.json")', script)
        self.assertIn('fallbackNotice = "Live Worker unavailable: "', script)
        config = (SITE / "config.json").read_text()
        self.assertIn("https://mbligh-actions-status.mbligh.workers.dev/status.json", config)
        self.assertIn('const active = activeRuns(wf)', script)
        self.assertIn('"active-indicator"', script)
        self.assertIn('.status-cell {', css)
        self.assertIn('.active-indicator {', css)
        self.assertNotIn('el("span", "dot")', script)
        self.assertIn(".workflow { background: var(--row-bg); }", css)
        self.assertIn(".workflow:hover { background: var(--row-hover); }", css)
        for status in ("success", "failure", "warning", "neutral", "never"):
            self.assertRegex(css, r"\.workflow\." + status + r"\b")
        self.assertNotIn(".dot {", css)

    def test_excluded_repositories_are_filtered_in_both_views(self):
        import json
        config = json.loads((SITE / "config.json").read_text())
        self.assertEqual(config["excluded_repositories"], ["trail.old", "trail2"])
        for script in ("app.js", "repo.js"):
            source = (SITE / script).read_text()
            self.assertIn("config.excluded_repositories", source)
            self.assertIn("data.excluded_repositories", source)
            self.assertIn("data.repositories.filter(repo => !excluded.has(repo.name.toLowerCase()))", source)

    def test_repo_trigger_graph_is_linked(self):
        index_script = (SITE / "app.js").read_text()
        graph_html = (SITE / "repo.html").read_text()
        graph_script = (SITE / "repo.js").read_text()
        self.assertIn('graphLink.href = "./repo.html?repo="', index_script)
        self.assertRegex(graph_html, r'src="\./repo\.js(?:\?[^"]*)?"')
        self.assertIn('id="graph-area"', graph_html)
        self.assertIn('id="graph-details"', graph_html)
        self.assertIn('"workflow_run"', graph_script)
        self.assertIn('"reuse"', graph_script)
        self.assertIn('"dispatch"', graph_script)
        self.assertIn("buildSVG", graph_script)
        self.assertIn("connections(repo,includingExternal)", graph_script)
        self.assertIn('const includingExternal=byId("graph-external").checked', graph_script)
        self.assertIn("includeExternalEvents && event !==", graph_script)
        self.assertIn('id="graph-external"', graph_html)
        self.assertIn('data=await load(LOCAL_STATUS)', graph_script)

    def test_live_worker_failure_is_prominently_flagged(self):
        html = (SITE / "index.html").read_text()
        graph_html = (SITE / "repo.html").read_text()
        app = (SITE / "app.js").read_text()
        graph = (SITE / "repo.js").read_text()
        css = (SITE / "style.css").read_text()
        self.assertIn('id="source-warning"', html)
        self.assertIn('id="graph-warning"', graph_html)
        self.assertIn('role="alert" hidden', html)
        self.assertIn('const problem = fallbackNotice || lastError', app)
        self.assertIn("Displayed results may be outdated or incorrect", app)
        self.assertIn("Displayed results may be outdated or incorrect", graph)
        self.assertIn(".source-warning[hidden] { display:none; }", css)

    def test_favicon_is_linked_svg_with_three_colors(self):
        html = (SITE / "index.html").read_text()
        self.assertIn('rel="icon" type="image/svg+xml" href="./favicon.svg"', html)
        doc = ElementTree.parse(SITE / "favicon.svg").getroot()
        circles = doc.findall("{http://www.w3.org/2000/svg}circle")
        self.assertEqual(len(circles), 3)
        self.assertEqual([float(c.attrib["cy"]) for c in circles], [14, 32, 50])
        self.assertEqual([c.attrib["fill"] for c in circles],
                         ["#f44348", "#ffd337", "#33cf78"])


if __name__ == "__main__":
    unittest.main()
