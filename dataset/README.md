---
pretty_name: FatePal 四柱录入校验用例
language:
- zh
license: mit
size_categories:
- n<1K
tags:
- synthetic
- bazi
- data-validation
- regression-testing
configs:
- config_name: default
  data_files:
  - split: test
    path: cases.jsonl
---

# 四柱录入校验用例

48 条原创合成输入，按年、月、日、时排列，适合校验中文分栏、干支配对和两组跨柱关系。12 条预期相符，36 条预期需要复核。每行都标记 `synthetic: true`，没有真实姓名、出生记录、古籍命例或用户聊天。

## 从哪条开始

- **四柱单独合法，组合仍然出错？** 看 FP-031。甲辰、戊寅、甲午、甲子各自都能在六十甲子中找到。若年干和月支可信，甲年寅月应录作丙寅，故只标出 `year_month`。
- **月柱漏填后，时柱还要不要查？** 看 FP-044。连续逗号标明第二列为空。年上起月跳过，日上起时仍须检查，并会报告庚子与预期甲子不一致。
- **只有空格的输入和四个空字段相同吗？** 比较 FP-016 与 FP-048。前一条没有字段，后一条由三个全角逗号分出四栏。

[下载 JSONL](cases.jsonl) · [离线复验脚本](verify.py) · [校验器源码与用法](https://github.com/PRCrecluse/fatepal-bazi-check) · [FatePal 时柱起算表](https://fatepal.ai/learn/bazi-basics/hour-pillar)

## 复现一次校验

在本目录运行。Python 3.9 或更高版本，仅使用标准库。把最后一个参数指向下载好的校验器源码文件。以下示例假设两个仓库放在同一父目录中。

```sh
python3 verify.py ../../fatepal-bazi-check/fatepal_bazi_check.py
```

脚本逐行把原始文本作为一个参数传入校验器，比较退出码、切分后的列、总体结论、各项状态及预期月柱与时柱。它不比较理由的逐字措辞。与校验器 1.0.0 离线核对，48 条全部符合预期，外部请求 0 次。校验器单条返回 1 表示需要复核。复验脚本若所有结果都符合预期，返回 0。

也可以在校验器目录中单独运行 FP-031，预期退出码为 1。

```sh
python3 -m fatepal_bazi_check --json -- '甲辰戊寅甲午甲子'
```

## 数据结构

文件为 UTF-8 JSON Lines，单一测试集，每行一条。原始空格、全角空白与制表符都是测试条件，勿提前清理。

| 字段 | 语义 |
| --- | --- |
| `id`、`synthetic` | 稳定编号、合成标记 |
| `category`、`title`、`note` | 主要场景、短标题、复查理由 |
| `input`、`pillars` | 原始字符串及预期分栏结果，空字段为零长度字符串 |
| `ok`、`exit_code` | 预期总体结果及命令行退出码 |
| `failed`、`skipped` | 预期失败及跳过的规则名数组 |
| `expected_month`、`expected_hour` | 按已给天干和目标地支推得的整柱，无法推导则为空值 |

列数不等于四时仅执行 `format`。否则依次执行 `year`、`month`、`day`、`hour`、`year_month`、`day_hour`。在执行范围内，未列为失败或跳过的规则均应通过。

## 来源与边界

2026-12-27，版本 1.0.0。先独立构造输入，逐条指定预期分栏、单柱错误与两组目标值，依据目标与录入值的差异整理失败项，最后调用校验器比对。按主要场景分为合规输入 12 条、列数错误 6 条、单柱错误 8 条、奇偶不合 4 条、年上起月 6 条、日上起时 6 条、组合错误 6 条。分类只描述测试设计，不代表真实录入错误的分布。

这些规则无法确定真实公历时刻、时区、交节、换日或命理推断的有效性，不能据此自动改写原件。数据与脚本按 [MIT 许可](LICENSE) 提供。

`cases.jsonl` 的 SHA-256 为 `97b59247c2037ad60b3b13ada74f7dc0099d03fc3446363344241f42212ef920`。
