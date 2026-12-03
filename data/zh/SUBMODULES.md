# 上游资源仓库锁定记录

克隆时获取已固定版本：
```bash
git clone --recurse-submodules --branch feat/chinese-native-language https://github.com/110we/-xcv.git
```

## 已固定的上游 Git 仓库

| 本地路径 | 上游 | 固定提交 | 说明 |
|---|---|---|---|
| `data/zh/raw/unihan-review` | `unicode-org/unihan-database` | `ed9a25a8470251aeeadfec5ad4884b431b793496` | Unicode 官方的临时/审阅属性数据，不等同于完整 Unihan 数据库 |
| `data/zh/raw/makemeahanzi` | `skishore/makemeahanzi` | `bddc96d41bef78427ed0e034e9f7e31d71fd1b92` | 字典数据 LGPL-3.0-or-later；图形数据 Arphic Public License，分别遵守 |
| `data/zh/raw/opencc` | `BYVoid/OpenCC` | `73c59b131d602223e91a02d6d094f787488160a9` | Apache-2.0，数据文件需逐项核验 |
| `data/zh/raw/jieba` | `fxsjy/jieba` | `67fa2e36e72f69d9134b8a1037b83fbb070b9775` | MIT；算法与词典数据分别审查 |
| `data/zh/raw/hsk-vocabulary` | `drkameleon/complete-hsk-vocabulary` | `7ac65bf1a6387d35f1ade478906172a19311c7f9` | MIT；本项目仅提取课程词条和等级，不导入混合来源的释义/读音/词频字段 |

## 完整 Unihan 数据库

完整 Unihan 不从审阅用 Git 仓库取得。使用 Unicode UCD 官方发布包：
`https://www.unicode.org/Public/UCD/latest/ucd/Unihan.zip`。
导入器会将其保存到 `data/zh/raw/downloads/Unihan.zip`，并按字符聚合全部 `Unihan_*.txt` 属性。

## CC-CEDICT

从 MDBG 官方导出下载，许可为 CC BY-SA 4.0。署名与相同方式共享要求见 `data/zh/licenses/CC-CEDICT-ATTRIBUTION.md`。

## 获取与导入

```bash
python tools/zh_import.py download-unihan
python tools/zh_import.py import-unihan
python tools/zh_import.py download-cedict
python tools/zh_import.py import-cedict
python tools/zh_import.py import-hsk
```

所有下载文件写入 `raw/downloads/`，规范化 JSONL 写入 `normalized/`，来源 SHA-256 和记录数写入 `reports/`。