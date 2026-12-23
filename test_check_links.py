from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from check_links import check, links


class MarkdownTest(unittest.TestCase):
    def test_links(self):
        data = '[guide](guide.md) ![photo](img/p.jpg)\n[doc]: <notes 1.md>'
        self.assertEqual(list(links(data)), [(1, 'guide.md'), (1, 'img/p.jpg'), (2, 'notes 1.md')])

    def test_code(self):
        for fence in ('~~~', chr(96) * 3):
            data = fence + 'md\n[x](fake.md)\n' + fence + '\n[ok](real.md)'
            self.assertEqual(list(links(data)), [(4, 'real.md')])
        self.assertEqual(list(links(chr(96) + '[x](fake)' + chr(96))), [])

    def test_paths(self):
        with TemporaryDirectory() as d:
            root = Path(d)
            (root/'a b.txt').touch()
            (root/'index.md').write_text('[a](a%20b.txt)\n![b](missing.png)\n[c](../escape)\n[doc]: <a b.txt>\n[z](https://example.com)\n[x](#part)', encoding='utf-8')
            r = check(root)
            self.assertEqual(r['checked'], 4)
            self.assertEqual([(i['line'], i['reason']) for i in r['findings']],
                             [(2, 'missing'), (3, 'outside-root')])

    def test_query_removed(self):
        with TemporaryDirectory() as d:
            (Path(d)/'guide.md').write_text('[x](absent.md?id=sample#part)')
            self.assertEqual(check(d)['findings'][0]['target'], 'absent.md')

    def test_empty(self):
        with TemporaryDirectory() as d, self.assertRaises(ValueError):
            check(d)
