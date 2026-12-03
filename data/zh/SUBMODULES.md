# 上游资源仓库锁定记录

本分支使用 Git submodule 固定上游版本。检出本仓库后，使用以下命令获取这些上游资源：

```bash
git clone --recurse-submodules --branch feat/chinese-native-language https://github.com/110we/-xcv.git
```

如果本仓库已经克隆：

```bash
git submodule update --init --recursive
```

## 已登记并固定的上游版本

| 本地路径 | 上游仓库 | 固定提交 | 数据/许可边界 |
|---|---|---|---|
| `data/zh/raw/unihan` | `unicode-org/unihan-database` | `ed9a25a8470251aeeadfec5ad4884b431b793496` | Unicode-3.0；保留 Unicode 许可声明 |
| `data/zh/raw/makemeahanzi` | `skishore/makemeahanzi` | `bddc96d41bef78427ed0e034e9f7e31d71fd1b92` | `dictionary.txt` 按 LGPL-3.0-or-later；`graphics.txt` 按 Arphic Public License，必须分开处理 |
| `data/zh/raw/opencc` | `BYVoid/OpenCC` | `73c59b131d602223e91a02d6d094f787488160a9` | Apache-2.0；仍需遵循仓库内各数据文件声明 |
| `data/zh/raw/jieba` | `fxsjy/jieba` | `67fa2e36e72f69d9134b8a1037b83fbb070b9775` | MIT；算法与随附词典数据需分别审查 |
| `data/zh/raw/hsk-vocabulary` | `drkameleon/complete-hsk-vocabulary` | `7ac65bf1a6387d35f1ade478906172a19311c7f9` | 该固定版本仓库含 MIT LICENSE；仍须保留版权声明并核对数据来源 |

## 尚未作为 Git 子模块导入

- **CC-CEDICT**：官方发布包由 MDBG/CC-CEDICT 提供，CC BY-SA 4.0。需下载正式数据包、记录版本和 SHA-256，并附署名及相同方式共享声明。
- **Tatoeba**：按单条贡献的作者和许可决定能否导入；不能无差别抓取整个语料。
- **SUBTLEX-CH**：再分发许可尚待从原始发布方核实。
- **语法、成语、俗语、标点规范**：需要逐项登记原始来源和许可；VANTHEX 自编规则与受版权保护的参考文本分开保存。

## 版本更新规则

不跟随上游浮动分支自动更新。每次更新必须：核验新提交、检查许可证变化、生成差异报告、运行导入测试，再单独更新子模块指针。

## 当前完成度说明

子模块指针已写入本仓库分支；GitHub 网页显示的是上游提交引用。实际把数据文件下载到本地工作副本，需要执行上面的 `git submodule update --init --recursive`。CC-CEDICT 等非 Git 子模块来源仍未下载，不能称为整个中文库已经全部导入。