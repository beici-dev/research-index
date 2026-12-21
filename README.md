# research-index

[![CI](https://github.com/beici-dev/research-index/actions/workflows/ci.yml/badge.svg)](https://github.com/beici-dev/research-index/actions/workflows/ci.yml)

> 个人研究索引：问题 → 仓库 → 状态 → DOI → 章节。

一条记录回答一个问题，并把它关联到代码、论文、状态和学位论文章节。JSON 存储，Markdown 报告，零依赖。

## 用法

```bash
./ri add --id assay --question "可验证科研栈" \
    --repo https://github.com/beici-dev/assay \
    --status published --priority P0

./ri update --id assay --doi 10.5281/zenodo.xxxx

./ri list
./ri list --status blocked
./ri report --out INDEX.md
```

默认文件 `./research-index.json`，可用 `--file` 指定。

## 字段

| 字段 | 含义 |
| --- | --- |
| `id` | 短标识（仓库名或问题代号） |
| `question` | 这个项目回答的问题 |
| `status` | idea / building / published / submitted / merged / blocked / archived |
| `priority` | P0 / P1 / P2 |
| `repos` | 相关仓库 URL（可多个） |
| `doi` | 归档 DOI |
| `chapter` | 学位论文章节 |
| `notes` | 备注 |

## 为什么

一个人做研究最容易丢的不是代码，是**问题与状态**：哪个问题在哪个仓库、卡在哪、投到哪、对应论文哪一章。索引让这些可以一眼查清，也方便每学期复盘。

## 测试

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## 许可

代码 MIT。数据与文字 CC-BY-4.0。
