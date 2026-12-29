"""Check the review's findings against report.py. Standard library only, no agent needed."""
import json
import time

import report

rows = [{'user': 'a', 'ms': 10}, {'user': 'b', 'ms': 30}]

first = json.loads(report.make_report(rows))['generated']
time.sleep(0.05)
second = json.loads(report.make_report(rows))['generated']
print('Repeat call returns the old timestamp:', first == second)

for n in range(100):
    report.make_report([{'user': 'a', 'ms': n}])
print('Cache entries after 100 more reports:', len(report._cache))

uneven = json.loads(report.make_report([{'ms': 10}, {'ms': 30, 'errors': 4}]))
print('Average errors when one row of two has errors=4:', uneven['avg']['errors'])

try:
    report.make_report([{'user': 'a', 'team': 'x'}])
    print('Text field: no error')
except TypeError:
    print('Text field: TypeError')

try:
    print('Empty input:', json.loads(report.make_report([]))['totals'], '(no crash)')
except ZeroDivisionError:
    print('Empty input: ZeroDivisionError')
