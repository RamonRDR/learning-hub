import unittest
from scripts.validate_branding import inspect_svg, validate


class BrandingTests(unittest.TestCase):
    def test_current_assets(self):
        self.assertEqual(validate(), [])

    def test_wrong_dimensions(self):
        with self.assertRaises(ValueError):
            inspect_svg('<svg xmlns="http://www.w3.org/2000/svg" width="2" height="2" viewBox="0 0 2 2"><title>Test</title></svg>', (1, 1))

    def test_active_element(self):
        with self.assertRaises(ValueError):
            inspect_svg('<svg xmlns="http://www.w3.org/2000/svg" width="1" height="1" viewBox="0 0 1 1"><title>Test</title><script/></svg>', (1, 1))

    def test_ellipse_allowed_without_active_content(self):
        svg = '<svg xmlns="http://www.w3.org/2000/svg" width="1" height="1" viewBox="0 0 1 1"><title>Test</title>{}</svg>'
        self.assertEqual(inspect_svg(svg.format('<ellipse cx="1" cy="1" rx="1" ry="1"/>'), (1, 1)), "Test")
        for bad in ('<ellipse onload="x" rx="1"/>', '<ellipse fill="url(#a)" ry="1"/>'):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                inspect_svg(svg.format(bad), (1, 1))

    def test_external_reference(self):
        with self.assertRaises(ValueError):
            inspect_svg('<svg xmlns="http://www.w3.org/2000/svg" width="1" height="1" viewBox="0 0 1 1"><title>Test</title><path fill="url(https://example.com)" d="M0 0"/></svg>', (1, 1))
