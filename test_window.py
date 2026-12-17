import unittest
import numpy as np
from TDM2 import window_image


class WindowTests(unittest.TestCase):
    def test_unsigned_pixels_and_negative_intercept(self):
        pixels = np.array([0, 512, 1024, 65535], dtype=np.uint16)
        clipped, hu = window_image(pixels, 0, 200, -1024, 2)
        np.testing.assert_array_equal(hu, [-1024, 0, 1024, 130046])
        np.testing.assert_array_equal(clipped, [-100, 0, 100, 100])

    def test_missing_window_is_in_hu(self):
        view, hu = window_image([0, 50, 100], None, None, -1024, 2, rescale=True)
        np.testing.assert_array_equal(view, [0, 127, 255])
        np.testing.assert_array_equal(hu, [-1024, -924, -824])

    def test_constant_image(self):
        view, _ = window_image([9, 9], None, None, -1024, 1, rescale=True)
        np.testing.assert_array_equal(view, [127, 127])

    def test_invalid_width(self):
        for width in (0, -1, float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                window_image([0], 0, width, 0, 1)
