import unittest
from streamlit.testing.v1 import AppTest


class ViewerTest(unittest.TestCase):
    def test_modes(self):
        app = AppTest.from_file("viewer.py", default_timeout=30).run()
        self.assertFalse(app.exception)
        self.assertEqual(app.metric[0].value, "0.920")
        if app.selectbox:
            app.selectbox[0].select("Faux négatifs").run()
            self.assertTrue(any("Erreur" in item.value for item in app.warning))
        app.slider[-1].set_value(85).run()
        self.assertFalse(app.exception)
        app.radio[0].set_value("Scanner · DICOM").run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.metric), 1)
        self.assertIn("Intervalle", app.metric[0].label)
