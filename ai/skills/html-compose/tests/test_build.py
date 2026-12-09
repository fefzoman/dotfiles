import sys, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from build import assemble, FILES, ASSETS
from snippet import selected
from check_objects import inspect, CONTRACTS

FRAGMENT='<header class="hero"><h1>Example</h1></header><section class="chapter" aria-labelledby="a"><h2 id="a">A &amp; B</h2><p>Text.</p></section>'
class LeanTests(unittest.TestCase):
    def test_all_snippets(self):
        for k in CONTRACTS:
            with self.subTest(k=k):
                n,errors=inspect(next(selected([k])).split('\n',1)[1],True)
                self.assertEqual((n,errors),(1,[]))
    def test_bad_snippet(self):
        with self.assertRaises(ValueError): list(selected(['missing']))
    def test_self_contained(self):
        s=assemble(FRAGMENT,'A & B','A "quote"',extra_css='.test { color:red; }')
        for f in FILES:
            self.assertIn((ASSETS/f).read_text(),s)
            self.assertNotIn(f'src="{f}"',s)
            self.assertNotIn(f'href="{f}"',s)
        self.assertIn(FRAGMENT,s); self.assertIn('href="#a"><span>01</span>A &amp; B',s)
        self.assertIn('<title>A &amp; B</title>',s); self.assertIn('A &quot;quote&quot;',s)
        self.assertIn('.test { color:red; }',s)
    def test_bundle(self):
        s=assemble(FRAGMENT,'T','D',bundle=True)
        for f in FILES: self.assertIn(f'"assets/{f}"',s)
    def test_reject_full_page(self):
        with self.assertRaises(ValueError): assemble('<html><body>bad</body></html>','T','D')
    def test_duplicate_id(self):
        with self.assertRaises(ValueError): assemble(FRAGMENT+FRAGMENT,'T','D')
    def test_preserve_authored_literal(self):
        f=FRAGMENT+'<p data-example="theme.js">Literal</p>'
        self.assertIn(f,assemble(f,'T','D',bundle=True))
if __name__=='__main__': unittest.main()
