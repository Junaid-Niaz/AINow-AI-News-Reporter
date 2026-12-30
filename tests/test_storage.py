import tempfile, unittest
from pathlib import Path
from src.storage import load_articles, save_articles
class StorageTests(unittest.TestCase):
    def test_save_load(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "news.json"
            sample = [{"title":"AI test"}]
            self.assertTrue(save_articles(sample, path)); self.assertEqual(load_articles(path), sample)
    def test_missing_file(self):
        with tempfile.TemporaryDirectory() as folder:
            self.assertEqual(load_articles(Path(folder) / "missing.json"), [])
    def test_invalid_json(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bad.json"; path.write_text("{bad", encoding="utf-8")
            self.assertEqual(load_articles(path), [])
if __name__ == "__main__": unittest.main()
