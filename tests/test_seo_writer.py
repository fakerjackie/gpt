import unittest

from src.seo_writer import (
    build_draft_prompt,
    build_report,
    detect_ai_signals,
    generate_internal_links,
)


class SeoWriterTests(unittest.TestCase):
    def test_build_draft_prompt_contains_keyword_and_brand(self):
        msgs = build_draft_prompt(
            "智能手表",
            "运动人群",
            "亲切",
            1200,
            "BrandX",
            ["智能手表推荐", "运动手表怎么选"],
            [{"anchor": "智能手表推荐", "url": "https://example.com/blog/a"}],
        )
        self.assertEqual(msgs[0]["role"], "system")
        self.assertIn("智能手表", msgs[1]["content"])
        self.assertIn("BrandX", msgs[1]["content"])
        self.assertIn("https://example.com/blog/a", msgs[1]["content"])

    def test_detect_ai_signals_high_risk(self):
        text = "首先我们来看。其次我们分析。最后我们总结。" * 20
        result = detect_ai_signals(text)
        self.assertIn(result["risk"], {"medium", "high"})
        self.assertGreaterEqual(result["score"], 25)

    def test_build_report_appends_section(self):
        article = "# 标题\n正文"
        result = build_report(
            article,
            {"risk": "low", "score": 10, "signals": ["未发现明显模板化风险"]},
            ["智能手表", "运动手表"],
        )
        self.assertIn("AI检测报告", result)
        self.assertIn("关键词布局", result)

    def test_generate_internal_links(self):
        links = generate_internal_links("example.com", ["智能手表", "运动手表"])
        self.assertEqual(len(links), 2)
        self.assertTrue(links[0]["url"].startswith("https://example.com/blog/"))


if __name__ == "__main__":
    unittest.main()
