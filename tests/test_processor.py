import unittest
from src.news_processor import is_ai_related, filter_ai_news, search_articles, categorize_article
class ProcessorTests(unittest.TestCase):
    def setUp(self):
        self.items = [{"title":"New generative AI model announced","summary":"language model update"},
                      {"title":"Football result","summary":"Sports news"}]
    def test_ai_detection(self):
        self.assertTrue(is_ai_related(self.items[0])); self.assertFalse(is_ai_related(self.items[1]))
    def test_filter(self): self.assertEqual(len(filter_ai_news(self.items)), 1)
    def test_search(self): self.assertEqual(len(search_articles(self.items, "football")), 1)
    def test_category(self): self.assertEqual(categorize_article(self.items[0]), "Generative AI")
if __name__ == "__main__": unittest.main()
    
    def test_html_cleaning(self):
        from src.news_processor import clean_html

        raw = (
            '<a href="https://example.com">AI research</a>'
            '<font color="#666666"> - Example News</font>'
        )

        result = clean_html(raw)

        self.assertEqual(result, "AI research - Example News")
        self.assertNotIn("<a", result)
        self.assertNotIn("<font", result)
