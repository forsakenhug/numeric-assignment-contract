import json
import subprocess
import sys
import unittest
from pathlib import Path
from numeric_assignment_contract import evaluate


def entry(value, label=None, kind='assignment'):
    return {'value': str(value)} if label is None else {'value': str(value), 'kind': kind, 'label': label}


KEY = [{'label': 'x', 'value': '3'}, {'label': 'y', 'value': '4'}]


class ContractTests(unittest.TestCase):
    def test_conflicting_partial(self):
        reply = [entry(3, 'y'), entry(4)]
        self.assertEqual(evaluate(KEY, reply, 'strict'), 'incorrect')
        self.assertEqual(evaluate(KEY, reply, 'optional'), 'correct')
        self.assertEqual(evaluate(KEY, reply), 'review')

    def test_correct_partial(self): self.assertEqual(evaluate(KEY, [entry(4, 'y'), entry(3)]), 'correct')
    def test_reordered(self): self.assertEqual(evaluate(KEY, [entry(4, 'y'), entry(3, 'x')]), 'correct')
    def test_bare_order(self): self.assertEqual(evaluate(KEY, [entry(3), entry(4)]), 'correct')
    def test_bare_reversed(self): self.assertEqual(evaluate(KEY, [entry(4), entry(3)]), 'review')
    def test_bad_values(self): self.assertEqual(evaluate(KEY, [entry(3), entry(5)]), 'incorrect')
    def test_part_vs_assignment(self):
        key = [{'label': 'b', 'value': '3'}, {'label': 'a', 'value': '4'}]
        self.assertEqual(evaluate(key, [entry(3, 'a', 'part'), entry(4)], 'strict'), 'correct')
        self.assertEqual(evaluate(key, [entry(3, 'a'), entry(4)], 'strict'), 'incorrect')
    def test_duplicate_label(self): self.assertEqual(evaluate(KEY, [entry(3, 'x'), entry(4, 'x')], 'strict'), 'incorrect')
    def test_unknown_label(self): self.assertEqual(evaluate(KEY, [entry(3, 'z'), entry(4)], 'strict'), 'incorrect')
    def test_multiset(self): self.assertEqual(evaluate(KEY, [entry(3), entry(3)], 'optional'), 'incorrect')
    def test_wrong_count(self): self.assertEqual(evaluate(KEY, [entry(3)], 'optional'), 'incorrect')
    def test_exact_decimal(self):
        key = [{'label': 'x', 'value': '9007199254740993'}]
        self.assertEqual(evaluate(key, [entry('9007199254740992')]), 'incorrect')
    def test_equiv_decimal(self): self.assertEqual(evaluate(KEY, [entry('3.000'), entry('4e0')]), 'correct')
    def test_invalid(self):
        for bad in ['NaN', 'Infinity', '3,0']:
            with self.subTest(bad=bad), self.assertRaises(ValueError): evaluate(KEY, [entry(bad), entry(4)])
    def test_three_variable_permutations(self):
        from itertools import permutations
        key = [{'label': label, 'value': str(value)} for label, value in zip('xyz', (1, 2, 3))]
        for order in permutations(zip('xyz', (1, 2, 3))):
            reply = [entry(value, label) for label, value in order]
            self.assertEqual(evaluate(key, reply), 'correct')
        for values in permutations((1, 2, 3)):
            reply = [entry(value, label) for label, value in zip('xyz', values)]
            self.assertEqual(evaluate(key, reply, 'strict'), 'correct' if values == (1, 2, 3) else 'incorrect')

    def test_cli(self):
        result = subprocess.run([sys.executable, str(Path(__file__).with_name('numeric_assignment_contract.py'))], input=json.dumps({'key': KEY, 'answer': [entry(3, 'y'), entry(4)]}), capture_output=True, text=True)
        self.assertEqual((result.returncode, result.stdout.strip()), (0, 'review'))


if __name__ == '__main__': unittest.main()
