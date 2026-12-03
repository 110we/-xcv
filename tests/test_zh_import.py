import unittest

from tools.zh_import import parse_cedict_lines


class CEDICTParserTests(unittest.TestCase):
    def test_parses_traditional_simplified_pinyin_and_definitions(self):
        rows = list(parse_cedict_lines([
            "# comment\n",
            "\n",
            "中國 中国 [Zhong1 guo2] /China/Middle Kingdom/\n",
        ]))
        self.assertEqual(len(rows), 1)
        row = rows[0]
        self.assertEqual(row["traditional"], "中國")
        self.assertEqual(row["simplified"], "中国")
        self.assertEqual(row["pinyin"], "Zhong1 guo2")
        self.assertEqual(row["definitions"], ["China", "Middle Kingdom"])
        self.assertEqual(row["license"], "CC-BY-SA-4.0")
        self.assertEqual(len(row["record_id"]), 64)

    def test_record_id_is_deterministic(self):
        line = "你好 你好 [ni3 hao3] /hello/hi/\n"
        first = list(parse_cedict_lines([line]))[0]["record_id"]
        second = list(parse_cedict_lines([line]))[0]["record_id"]
        self.assertEqual(first, second)

    def test_rejects_malformed_records(self):
        with self.assertRaisesRegex(ValueError, "line 1"):
            list(parse_cedict_lines(["not a valid record\n"]))

    def test_rejects_empty_definitions(self):
        with self.assertRaisesRegex(ValueError, "Empty definition"):
            list(parse_cedict_lines(["空 空 [kong1] //\n"]))


if __name__ == "__main__":
    unittest.main()
