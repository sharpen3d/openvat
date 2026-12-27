"""Run with blender -b --factory-startup --python-exit-code 1 --python tests/test_vat_resolution.py."""
import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'Development'))
from openvat import utils


class VATResolutionTests(unittest.TestCase):
    def test_short_animation_falls_back_to_rectangle(self):
        self.assertEqual(utils.calculate_optimal_vat_resolution(8, 3), (64, 4, 1))
        self.assertEqual(utils.calculate_packed_vat_resolution(8, 3), (64, 8, 1))

    def test_minimum_blender_height_for_one_frame(self):
        for calculate in (utils.calculate_optimal_vat_resolution,
                          utils.calculate_packed_vat_resolution):
            self.assertEqual(calculate(8, 1), (64, 4, 1))

    def test_preserve_preferred_square_layout(self):
        self.assertEqual(utils.calculate_optimal_vat_resolution(1000, 17), (128, 256, 8))
        self.assertEqual(utils.calculate_packed_vat_resolution(1000, 17), (256, 256, 4))
        self.assertEqual(utils.calculate_optimal_vat_resolution(500, 3), (64, 32, 8))
        self.assertEqual(utils.calculate_packed_vat_resolution(500, 3), (64, 64, 8))

    def test_nonpositive_counts_have_no_layout(self):
        for calculate in (utils.calculate_optimal_vat_resolution,
                          utils.calculate_packed_vat_resolution):
            for vertices, frames in ((0, 3), (8, 0), (0, 0), (-1, 3), (8, -1)):
                with self.subTest(vertices=vertices, frames=frames, calculate=calculate.__name__):
                    self.assertIsNone(calculate(vertices, frames))

    def test_blender_render_height_boundary(self):
        # The Blender render API accepts dimensions up to 65536; this is not
        # a guarantee that a GPU or a game engine can use textures this large.
        self.assertEqual(utils.calculate_optimal_vat_resolution(8, 32768), (64, 32768, 1))
        self.assertEqual(utils.calculate_optimal_vat_resolution(8, 65536), (64, 65536, 1))
        self.assertIsNone(utils.calculate_optimal_vat_resolution(8, 65537))
        self.assertEqual(utils.calculate_packed_vat_resolution(8, 16384), (64, 32768, 1))
        self.assertEqual(utils.calculate_packed_vat_resolution(8, 32768), (64, 65536, 1))
        self.assertIsNone(utils.calculate_packed_vat_resolution(8, 32769))

    def test_texture_has_capacity(self):
        for vertices in (1, 8, 32, 64, 65, 512, 1024, 8192):
            for frames in (1, 3, 10, 17, 60, 300):
                for calculate, layers in ((utils.calculate_optimal_vat_resolution, 1),
                                          (utils.calculate_packed_vat_resolution, 2)):
                    with self.subTest(vertices=vertices, frames=frames, layers=layers):
                        width, height, wraps = calculate(vertices, frames)
                        self.assertEqual(wraps, math.ceil(vertices / width))
                        self.assertGreaterEqual(height, layers * frames * wraps)
                        self.assertGreaterEqual(height, 4)
                        self.assertEqual(width & (width - 1), 0)
                        self.assertEqual(height & (height - 1), 0)


if __name__ == '__main__':
    unittest.main(argv=[__file__])
