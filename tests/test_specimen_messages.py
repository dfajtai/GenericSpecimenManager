"""Tests for the plain-language 'no path' messages of study/specimen.py (Slicer is stubbed). Run: python -m unittest discover -s tests"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
from test_imports import MODULE_DIR, _install_stubs  # noqa: E402,F401


def _specimen(preseg_row, key_columns=("ID",)):
    """A GenericSpecimen with a default config, the given preseg row and no database row."""
    _install_stubs()
    from Resources.core.config_model import StudyConfig
    from Resources.study.specimen import GenericSpecimen
    cfg = StudyConfig(key_columns=list(key_columns))
    return GenericSpecimen(tuple(preseg_row[c] for c in key_columns), cfg, {}, preseg_row, "/study")


class NoPathMessageTest(unittest.TestCase):
    """The message says WHY no file path came out of the CSV."""

    def test_column_missing_from_the_csv_lists_the_real_columns(self):
        sp = _specimen({"ID": "S1", "image": "a.nii.gz", "cavity": "c.nii.gz"})
        text = sp._why_no_csv_value("body_balloon")
        self.assertIn("'body_balloon' is not in the preseg CSV", text)
        self.assertIn("ID, image, cavity", text)

    def test_empty_cell_names_the_specimen(self):
        sp = _specimen({"ID": "S1", "cavity": ""})
        self.assertEqual(sp._why_no_csv_value("cavity"), "column 'cavity' is empty for specimen S1")

    def test_no_column_set(self):
        sp = _specimen({"ID": "S1"})
        self.assertEqual(sp._why_no_csv_value(None), "no csv_column is set")

    def test_image_error_uses_the_reason(self):
        from Resources.core.config_model import ImageConfig
        sp = _specimen({"ID": "S1", "cavity": "c.nii.gz"})
        with self.assertRaises(ValueError) as caught:
            sp.resolve_image_path(ImageConfig(name="cavity", csv_column="body_balloon"))
        message = str(caught.exception)
        self.assertIn("image 'cavity'", message)
        self.assertIn("column 'body_balloon' is not in the preseg CSV", message)
        self.assertTrue(message.endswith("and no path_pattern is given"))


if __name__ == "__main__":
    unittest.main()
