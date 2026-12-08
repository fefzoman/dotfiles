import sys
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from check_objects import inspect, CONTRACTS

class ObjectTests(unittest.TestCase):
    def test_gallery(self):
        count, errors = inspect((ROOT/'assets/components.html').read_text(), True)
        self.assertEqual(errors, [])
        self.assertEqual(count, len(CONTRACTS))
    def test_unknown(self):
        self.assertTrue(inspect('<div data-object="unregistered" data-source="a"></div>')[1])
    def test_missing_objects(self):
        self.assertTrue(inspect('<p>Just prose</p>', True)[1])
        self.assertFalse(inspect('<p>Just prose</p>')[1])
    def test_duplicate_source(self):
        fragment = '<div data-object="custom" data-source="a">Content</div>'
        self.assertTrue(inspect(fragment*2)[1])
    def test_empty_cards(self):
        self.assertTrue(inspect('<div class="obj-grid" data-object="cards" data-source="a"></div>')[1])
    def test_stepper_hidden_fallback(self):
        html = (ROOT/'assets/components.html').read_text().replace('data-step="2"','data-step="2" hidden')
        self.assertTrue(any('visible' in e for e in inspect(html)[1]))
    def test_text_only_visual_stepper_rejected(self):
        html = (ROOT/'assets/components.html').read_text().replace('data-state-view=""', 'data-other-view=""')
        self.assertTrue(any('state view' in e for e in inspect(html)[1]))
    def test_missing_step_kind(self):
        html = (ROOT/'assets/components.html').read_text().replace('data-step-kind="visual"','')
        self.assertTrue(any('data-step-kind' in e for e in inspect(html)[1]))
    def test_incorrect_meter_range(self):
        html = (ROOT/'assets/components.html').read_text().replace('max="100" min="0" value="80"','max="200" min="0" value="80"')
        self.assertTrue(any('common positive max' in e for e in inspect(html)[1]))
    def test_missing_transition(self):
        html = (ROOT/'assets/components.html').read_text().replace('class="obj-edge"','class="not-an-edge"',1)
        self.assertTrue(any('transitions' in e for e in inspect(html)[1]))

if __name__ == '__main__': unittest.main()
