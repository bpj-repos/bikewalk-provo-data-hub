import unittest
import json
import tempfile
from pathlib import Path
from scripts.build_transit_preview import complete_mean, months_between, prepare, svg_line, load_snapshot, FILES


class TransitPreviewTests(unittest.TestCase):
    def test_changed_source_bytes_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory)
            (source / 'sources.json').write_text(json.dumps({'files':[
                {'file':FILES[0], 'sha256':'wrong', 'rows':0}]}))
            (source / FILES[0]).write_text('changed bytes')
            with self.assertRaisesRegex(ValueError, 'Checksum mismatch'):
                load_snapshot(source)

    def test_missing_month_is_not_zero_or_interpolated(self):
        values = {(f'2025-{m:02d}', 'WKD'): 10 for m in range(1,13)}
        self.assertEqual(complete_mean(values, 2025, 'WKD'), 10)
        del values[('2025-06', 'WKD')]
        self.assertIsNone(complete_mean(values, 2025, 'WKD'))
        chart = svg_line([('test','#000',{'2025-01':1,'2025-03':0})],
                         months_between('2025-01','2025-03'),'test')
        path = chart.split('<path d="')[1].split('"')[0]
        self.assertEqual(path.count('M'), 2)
        self.assertNotIn('L', path)
        self.assertGreaterEqual(chart.count('<circle'), 2)

    def test_route_modes_separate_and_stop_routes_not_multiplied(self):
        bus = {'stopabbr':'1','stopname':'A','month':'2025-01','servicetype':'WKD',
               'value':4,'routes':'830X,850'}
        routes = [{'lineabbr':'805','mode':mode,'month':'2025-01','servicetype':'WKD','value':v}
                  for mode,v in [('Express',10),('Regular',20)]]
        result = prepare({FILES[0]:[bus],FILES[1]:[],FILES[2]:routes})
        self.assertEqual(result[2]['2025-01'],4)
        self.assertEqual(len(result[-1]),2)


if __name__ == '__main__':
    unittest.main()
