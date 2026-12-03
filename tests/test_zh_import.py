import unittest

from tools.zh_import import normalize_hsk_entries, parse_cedict_lines, parse_unihan_files


class CEDICTParserTests(unittest.TestCase):
    def test_parses_traditional_simplified_pinyin_and_definitions(self):
        rows = list(parse_cedict_lines([
            "# comment\n", "\n",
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
        self.assertEqual(
            list(parse_cedict_lines([line]))[0]["record_id"],
            list(parse_cedict_lines([line]))[0]["record_id"],
        )

    def test_rejects_malformed_records(self):
        with self.assertRaisesRegex(ValueError, "line 1"):
            list(parse_cedict_lines(["not a valid record\n"]))

    def test_rejects_empty_definitions(self):
        with self.assertRaisesRegex(ValueError, "Empty definition"):
            list(parse_cedict_lines(["空 空 [kong1] //\n"]))


class UnihanParserTests(unittest.TestCase):
    def test_merges_properties_for_same_character(self):
        records = list(parse_unihan_files([
            ("Unihan_Readings.txt", ["U+4E2D 中\tkMandarin\tzhōng\n"]),
            ("Unihan_DictionaryLikeData.txt", ["U+4E2D 中\tkDefinition\tmiddle\n"]),
        ]))
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["character"], "中")
        self.assertEqual(records[0]["properties"]["kMandarin"], "zhōng")
        self.assertEqual(records[0]["properties"]["kDefinition"], "middle")

    def test_rejects_malformed_unihan_row(self):
        with self.assertRaisesRegex(ValueError, "Malformed Unihan row"):
            list(parse_unihan_files([("bad.txt", ["U+4E2D\tkMandarin\n"])]))


class HSKImporterTests(unittest.TestCase):
    def test_imports_curriculum_membership_without_mixed_license_fields(self):
        records = list(normalize_hsk_entries([
            {"simplified": "中国", "level": ["new-1", "old-2"],
             "forms": [{"meanings": ["China"], "transcriptions": {"pinyin": "zhōng guó"}}],
             "frequency": 123, "pos": ["n"]},
        ]))
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["text"], "中国")
        self.assertEqual(records[0]["levels"], ["new-1", "old-2"])
        self.assertNotIn("definitions", records[0])
        self.assertNotIn("pinyin", records[0])
        self.assertEqual(records[0]["license"], "MIT")


if __name__ == "__main__":
    unittest.main()
