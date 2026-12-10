import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from tests import test_models


ROOT = Path(__file__).resolve().parents[1]


class AppTests(unittest.TestCase):
    def setUp(self):
        fixture = test_models.ModelsTest()
        fixture.setUp()
        self.model = fixture.model
        self.directory = tempfile.TemporaryDirectory()
        root = Path(self.directory.name)
        self.model.save(root / "recommender.npz")
        self.environment = patch.dict(os.environ, {"MODEL_DIR": str(root), "AZURE_FUNCTION_URL": ""})
        self.environment.start()

    def tearDown(self):
        self.environment.stop()
        self.directory.cleanup()

    def test_recommend_with_selected_model(self):
        app = AppTest.from_file(ROOT / "app/app.py", default_timeout=30).run()
        app.button[0].click().run()
        self.assertEqual(len(app.exception), 0)
        self.assertEqual(app.table[0].value.Article.tolist(), self.model.recommend(99)["article_ids"])

    def test_new_user_uses_fallback(self):
        app = AppTest.from_file(ROOT / "app/app.py", default_timeout=30).run()
        app.selectbox[0].set_value("Nouvel utilisateur").run()
        app.button[0].click().run()
        self.assertEqual(len(app.exception), 0)
        results = app.table[0].value
        self.assertEqual(len(set(results.Article)), 5)
        self.assertTrue(results.Origine.isin(["Populaire", "Récent"]).all())


if __name__ == "__main__":
    unittest.main()
