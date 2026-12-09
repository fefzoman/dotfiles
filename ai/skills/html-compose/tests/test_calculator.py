import json, sys, unittest, subprocess, copy, tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/'scripts'))
from calculator import compile_expr, compile_spec, expand
from build import assemble
from check_objects import inspect
SPEC=ROOT/'references/examples/kafka-capacity-spec.json'
class CalculatorTests(unittest.TestCase):
    def setUp(self): self.spec=json.loads(SPEC.read_text())
    def test_default_model(self):
        c=compile_spec(self.spec); self.assertEqual((len(c['inputs']),len(c['outputs'])),(15,12)); self.assertEqual(c['bars'][0]['fields'],['arrival','service'])
    def test_reject_executable_expressions(self):
        for expr in ['__import__("os")','a.__class__','a[0]','lambda: 1','a ** 2','open("x")','a < 1 < 2','missing + 1']:
            with self.subTest(expr=expr),self.assertRaises(ValueError): compile_expr(expr,{'a'})
    def test_forward_reference(self):
        self.spec['outputs'][0]['expr']='hours'
        with self.assertRaises(ValueError): compile_spec(self.spec)
    def test_invalid_defaults(self):
        self.spec['inputs'][0]['default']=-1
        with self.assertRaises(ValueError): compile_spec(self.spec)
    def test_bar_units(self):
        self.spec['bars'][0]['fields']=['arrival','hours']
        with self.assertRaises(ValueError): compile_spec(self.spec)
    def test_render_and_fallback(self):
        f=expand('<div data-calculator-slot="capacity"></div>',[SPEC]); page=assemble(f,'Test','Test')
        self.assertEqual(inspect(page,True),(2,[])); self.assertIn('<dd id="capacity-hours">1 h</dd>',page); self.assertIn('<noscript>',page); self.assertIn('data-component="calculator"',page); self.assertNotIn('data-calculator-slot=',page)
    def test_missing_slot(self):
        with self.assertRaises(ValueError): expand('<p>No slot</p>',[SPEC])
    def test_escape_markup(self):
        self.spec['title']='</script><img src=x onerror=alert(1)>'
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'s.json'; p.write_text(json.dumps(self.spec)); f=expand('<div data-calculator-slot="capacity"></div>',[p]); self.assertNotIn('<img src=x',f);self.assertIn('&lt;/script&gt;',f)
if __name__=='__main__': unittest.main()
