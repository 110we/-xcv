# 规范化数据

由 `tools/zh_import.py` 生成 UTF-8 JSON Lines 文件。不要手工修改生成文件。

- `cc-cedict.jsonl`：CC-CEDICT 双语词典数据，CC BY-SA 4.0。
- `unihan.jsonl`：Unicode UCD Unihan 属性数据，Unicode-3.0。
- `hsk-membership.jsonl`：HSK 课程词条及等级归属；只导入课程成员关系，避免混合来源字段的许可证混淆。

生成后在 `data/zh/reports/` 查看记录数、输入 SHA-256 和来源版本。
