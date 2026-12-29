"""Run with python3 -B -m unittest discover -s scripts."""
from datetime import date, timedelta
from io import BytesIO
from unittest import TestCase
from unittest.mock import patch
import json
import os
import xml.etree.ElementTree as ET

from activity import fetch_days, graphics, trend


def calendar(n=365, start=date(2024, 1, 1)):
    return [(start + timedelta(i), 0) for i in range(n)]


class CalendarTests(TestCase):
    def fetch(self, result):
        with patch.dict(os.environ, GITHUB_REPOSITORY_OWNER='user', GITHUB_TOKEN='mock'), \
             patch('urllib.request.urlopen', return_value=BytesIO(json.dumps(result).encode())):
            return fetch_days()

    def test_api(self):
        days = calendar(366)
        entries = [dict(date=d.isoformat(), contributionCount=n) for d,n in days]
        data = {'data':{'user':{'contributionsCollection':{
            'contributionCalendar':{'weeks':[{'contributionDays':entries}]}}}}}
        self.assertEqual(self.fetch(data), days)
        del entries[12]
        with self.assertRaises(ValueError):
            self.fetch(data)
        with self.assertRaises(RuntimeError):
            self.fetch({'errors':[{'message':'denied'}]})

    def test_pending_and_zero(self):
        static = graphics()
        self.assertIn('AWAITING FIRST SYNC', static['activity.svg'])
        zeros = graphics(calendar())
        self.assertIn('>0</text>', zeros['activity.svg'])
        self.assertNotIn('AWAITING', zeros['activity.svg'])
        self.assertNotIn('SAMPLE', zeros['activity.svg'])
        self.assertNotIn('class="led" style=', zeros['banner.svg'])

    def test_totals_and_lights(self):
        days = calendar()
        for i, n in enumerate((1, 2, 3, 6, 0, 0, 12), -7):
            days[i] = (days[i][0], n)
        days[0] = (days[0][0], 100)
        art = graphics(days)
        self.assertEqual(art['banner.svg'].count('class="led" style='), 10)
        for num in (124,6,24):
            self.assertIn(f'>{num}</text>', art['activity.svg'])
        self.assertIn('866,76', trend(days))
        self.assertIn('SAMPLE DATA', graphics(days, True)['activity.svg'])

    def test_grid_edges(self):
        for n in (365,366,367):
            days = calendar(n, date(2024,1,6))  # Saturday
            svg = ET.fromstring(graphics(days)['activity.svg'])
            cells = [node for node in svg.findall('{*}rect') if node.get('height')=='13']
            self.assertEqual(n, len(cells))
            self.assertEqual(cells[0].get('y'), '287')
            self.assertEqual(cells[1].get('y'), '191')
            self.assertLess(float(cells[-1].get('x'))+float(cells[-1].get('width')), 876)
