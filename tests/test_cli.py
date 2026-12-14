import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from yerellint.cli import lint, load, main

class LintTests(unittest.TestCase):
    def codes(self, a, b):
        return {i.code for i in lint(a, b)}
    def test_valid(self):
        self.assertEqual(lint({'x':'Hello {name}'}, {'x':'Merhaba {name}'}), [])
    def test_nested_missing(self):
        self.assertIn('missing-key', self.codes({'a':{'b':'x'}}, {'a':{'c':'y'}}))
    def test_extra(self):
        self.assertIn('extra-key', self.codes({}, {'x':'y'}))
    def test_empty(self):
        self.assertIn('empty', self.codes({'x':'a'}, {'x':' '}))
    def test_placeholder(self):
        self.assertIn('placeholder-mismatch', self.codes({'x':'{name}'}, {'x':'{other}'}))
    def test_placeholder_count(self):
        self.assertIn('placeholder-mismatch', self.codes({'x':'{name} {name}'}, {'x':'{name}'}))
    def test_placeholder_reordering(self):
        self.assertEqual(lint({'x':'{a} {b}'}, {'x':'{b} {a}'}), [])
    def test_escaped_braces(self):
        self.assertEqual(lint({'x':'{{name}}'}, {'x':'{{other}}'}), [])
    def test_nfc(self):
        self.assertIn('unicode-nfc', self.codes({'x':'a'}, {'x':'s\u0327'}))
    def test_invalid(self):
        self.assertIn('invalid-character', self.codes({'x':'a'}, {'x':'\ufffd'}))
    def test_surrogate(self):
        self.assertIn('invalid-character', self.codes({'x':'a'}, {'x':'\ud800'}))
    def test_invisible(self):
        self.assertIn('invisible-character', self.codes({'x':'a'}, {'x':'a\u200b'}))
    def test_joiner(self):
        self.assertEqual(lint({'x':'a'}, {'x':'a\u200d'}), [])
    def test_type(self):
        self.assertIn('target-type', self.codes({'x':'a'}, {'x':5}))
    def test_source_type(self):
        self.assertIn('source-type', self.codes({'x':[]}, {'x':'a'}))
    def test_path_collision(self):
        self.assertEqual(lint({'a/b':'a','a':{'b':'b'}}, {'a/b':'x','a':{'b':'y'}}), [])
    def test_whitespace(self):
        self.assertIn('outer-whitespace', self.codes({'x':'a'}, {'x':' a'}))
    def test_duplicate(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'a.json'; p.write_text('{"x":1,"x":2}', encoding='utf-8')
            with self.assertRaisesRegex(ValueError,'duplicate'): load(p)
    def test_non_json(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'a.json'; p.write_text('{"x":NaN}', encoding='utf-8')
            with self.assertRaises(ValueError): load(p)
    def test_cli(self):
        with tempfile.TemporaryDirectory() as d:
            a=Path(d)/'a.json'; b=Path(d)/'b.json'
            a.write_text('{"x":"a"}'); b.write_text('{"x":"b","y":"c"}')
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(main([str(a),str(b),'--format','json']),0)
                self.assertEqual(json.loads(out.getvalue())['warnings'],1)
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(main([str(a),str(b),'--strict']),1)
            b.write_text('{}')
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(main([str(a),str(b)]),1)
            b.write_text('broken')
            with contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(main([str(a),str(b)]),2)
