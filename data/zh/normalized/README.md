# 规范化数据

导入器生成的 JSON Lines 文件放在此目录。每行是一条独立 JSON 记录，UTF-8 编码。

- `cc-cedict.jsonl`：由官方 CC-CEDICT gzip 导出生成。

生成步骤：

```bash
python tools/zh_import.py download-cedict
python tools/zh_import.py import-cedict
```

不要手工编辑生成文件。重新生成时会覆盖目标文件，并在 `data/zh/reports/` 写入数据量、输入 SHA-256 与时间信息。