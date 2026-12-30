"""Reference oracle for exact numeric answer fixtures with explicit label policy."""
import argparse
from collections import Counter
from decimal import Decimal, InvalidOperation
import json
import re
import sys

NUMBER = re.compile(r'[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?\Z')


def number(value):
    if not isinstance(value, str) or not NUMBER.fullmatch(value):
        raise ValueError('numbers must be finite decimal strings')
    try:
        n = Decimal(value)
    except InvalidOperation as exc:
        raise ValueError('invalid decimal') from exc
    if not n.is_finite():
        raise ValueError('nonfinite decimal')
    return n


def evaluate(key, answer, policy='unknown'):
    if policy not in {'strict', 'optional', 'unknown'}:
        raise ValueError('unknown assignment policy')
    if not isinstance(key, list) or not key or not isinstance(answer, list):
        raise ValueError('key and answer must be lists; key cannot be empty')
    expected = {}
    for item in key:
        if not isinstance(item, dict) or set(item) != {'label', 'value'}:
            raise ValueError('key must contain label/value objects')
        label = item['label']
        if not isinstance(label, str) or not label or label in expected:
            raise ValueError('nonempty unique key labels required')
        expected[label] = number(item['value'])
    values = []
    assigned = {}
    remaining = []
    valid_labels = True
    for item in answer:
        if not isinstance(item, dict) or set(item) - {'kind', 'label', 'value'} or 'value' not in item:
            raise ValueError('invalid answer entry')
        n = number(item['value'])
        values.append(n)
        kind = item.get('kind', 'bare')
        if kind == 'assignment':
            label = item.get('label')
            if not isinstance(label, str) or not label:
                raise ValueError('assignment requires label')
            if label not in expected or label in assigned:
                valid_labels = False
            assigned[label] = n
        elif kind == 'part':
            if not isinstance(item.get('label'), str) or not item['label']:
                raise ValueError('part requires an ordinal label')
            remaining.append(n)
        elif kind == 'bare' and 'label' not in item:
            remaining.append(n)
        else:
            raise ValueError('unsupported answer entry kind')
    if len(values) != len(expected):
        return 'incorrect'
    strict = (valid_labels and all(expected.get(label) == value for label, value in assigned.items())
              and remaining == [value for label, value in expected.items() if label not in assigned])
    optional = Counter(values) == Counter(expected.values())
    if policy == 'unknown' and strict != optional:
        return 'review'
    result = optional if policy == 'optional' else strict
    return 'correct' if result else 'incorrect'


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.parse_args(argv)
    try:
        payload = json.load(sys.stdin)
        if not isinstance(payload, dict) or set(payload) - {'key', 'answer', 'policy'} or not {'key', 'answer'} <= set(payload):
            raise ValueError('expected key, answer, and optional policy')
        print(evaluate(payload['key'], payload['answer'], payload.get('policy', 'unknown')))
    except (ValueError, TypeError) as exc:
        print(f'invalid fixture: {exc}', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
