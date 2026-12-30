---
pretty_name: FatePal MCP Clock Settings for BaZi and Zi Wei
license: cc-by-4.0
language:
- zh
- en
size_categories:
- 1K<n<10K
tags:
- synthetic
- bazi
- ziwei
- four-pillars
- chinese-astrology
- civil-time
- apparent-solar-time
- mcp
- regression-testing
configs:
- config_name: settings
  default: true
  data_files:
  - split: test
    path: settings.parquet
- config_name: references
  data_files:
  - split: test
    path: references.parquet
---

# FatePal MCP Clock Settings

**What happens if a BaZi tool and a Zi Wei Dou Shu tool select different clocks?** This dataset contains 1,236 controlled software comparisons and a lookup table for 371 synthetic example IDs. It is intended for regression tests, clock normalization and reproducible Model Context Protocol (MCP) clients.

[Try an example](https://prcrecluse.github.io/fatepal-devkit/#FPX-025-B) · [简体中文](https://prcrecluse.github.io/fatepal-devkit/zh-cn/) · [繁體中文](https://prcrecluse.github.io/fatepal-devkit/zh-tw/) · [Source and replay](https://github.com/PRCrecluse/fatepal-devkit/tree/v1.1.0/mcp-clocks) · [Versioned ZIP](https://github.com/PRCrecluse/fatepal-devkit/releases/download/v1.1.0/FatePal-MCP-Clocks-1.1.0.zip)

## One comparison you can reproduce

At longitude 115° E on 29 February 2024, the recorded 01:04 at UTC+08:00 becomes 00:31:26 on the apparent solar clock. With the explicit `solar_00` profile, the hour pillar is 壬子 and the Life branch is 寅. With clock and day boundary omitted in OpenFate MCP 0.8.0, BaZi stays on the solar clock but Zi Wei uses 01:04. The hour pillar stays 壬子 and the Life branch becomes 丑. Look up `FPX-025-B` or `685107076e71`.

Run the following with Python 3.9 or newer from the folder containing the dataset. It uses only standard-library modules.

```python
import json
from pathlib import Path

def rows(name):
    return [json.loads(line) for line in Path(name).read_bytes().splitlines()]

ref = next(r for r in rows("references.jsonl") if r["case"] == "FPX-025-B")
profiles = {r["profile"]: r for r in rows("settings.jsonl") if r["input_id"] == ref["input_id"]}
explicit = profiles[ref["profile"]]
print(explicit["pillars"], explicit["life"])
print(profiles["solar_23"]["pillars"], profiles["civil_23"]["life"])
```

With the optional `datasets` library, load either configuration from the local folder. The two configurations have different schemas.

```python
from pathlib import Path
from datasets import load_dataset

folder = str(Path.cwd())
runs = load_dataset(folder, "settings", split="test")
lookup = load_dataset(folder, "references", split="test")
print(len(runs), len(lookup))
```

## Tables

| File | Rows | Key | Contents |
| --- | ---: | --- | --- |
| `settings.parquet` | 1,236 | `input_id` and `profile` | Four explicit profiles per base input. JSON Lines and CSV copies have the same values. |
| `references.parquet` | 371 | `case` | Named example, input ID, recorded profile, optional IANA zone. Also available as CSV and JSON Lines. |
| `summary.json` | 1 object | `version` | Named and deduplicated differences, counts for each controlled switch and original matrix runtimes. |

All rows are synthetic software fixtures. The `test` split contains the full corpus. There is no train split or outcome label. Do not concatenate the two tables to estimate coverage. Join `references` to `settings` by `input_id` and `profile` for recorded values. Join by `input_id` only to see all four alternatives. Use the provided string keys to avoid spreadsheet conversion of dates, hours and identifiers.

| Column | Meaning |
| --- | --- |
| `case`, `zone` | Public case identifier and optional validated time-zone label. A blank CSV zone equals a JSON null. |
| `input_id` | First 12 hexadecimal characters of SHA-256 of the six base fields in compact sorted-key UTF-8 JSON with their original number spellings. The lookup is collision-checked within this edition. |
| `example` | One named case for this input. The original profile for that name can differ from the row. |
| `profile` | `civil_00`, `civil_23`, `solar_00` or `solar_23`. The last two digits give the hour at which the day starts. |
| `date`, `time` | Local Gregorian day and wall-clock minute. The inputs have zero seconds. |
| `offset` | Total UTC offset in hours, including any DST. For example, −4 means four hours west of UTC. |
| `longitude`, `latitude` | Signed degrees, positive east and north. |
| `gender` | Synthetic `female` or `male` engine setting. |
| `utc` | Instant computed from the local minute and offset, including the Z suffix. |
| `bazi_clock`, `ziwei_clock` | Local calculation times to the second. These values are clocks for the calculation and must not be reinterpreted as UTC instants. |
| `ziwei_date` | Local date used for placement after the boundary rule. |
| `pillars` | Space-separated year, month, day and hour stem–branch pairs. |
| `life`, `body` | Zi Wei Life and Body palace branches. |
| `onset_status` | Availability of luck-cycle onset. The 20 `UNAVAILABLE` records have no substituted value. |
| `ziwei_sha256` | Digest of the calculated Zi Wei fields. Sort JSON object keys recursively, preserve array order, use UTF-8 and compact separators. See `digest` and `PALACES` in [clocks.py](https://github.com/PRCrecluse/fatepal-devkit/blob/v1.1.0/mcp-clocks/clocks.py). |

## How were the differences counted?

FatePal Local 1.5.0 and OpenFate MCP 0.8.0 agreed on the checked fields across the four profiles for each of 309 inputs. These represent 252 distinct UTC instants. Their implementations share underlying engines. To compare an explicit profile with the two tested OpenFate omission rules, take its `solar_23` row for BaZi and its `civil_23` row for Zi Wei. This mapping was separately replayed on all 309 inputs with and without the explicit DST and leap-month options.

A changed BaZi result needs at least one different pillar string. For Zi Wei, compare the palace digest over `lifePalaceIndex`, `bodyPalaceIndex`, `fiveElementsClass`, `palaces` and `transformations`. In 42 of the 371 named cases the digest changed while the displayed Life and Body branches did not. Clock shifts alone are excluded.

| Comparison | BaZi only | Zi Wei only | Both | Neither |
| --- | ---: | ---: | ---: | ---: |
| 371 named records | 69 | 18 | 45 | 239 |
| 369 distinct recorded settings | 68 | 18 | 45 | 238 |

The New York examples duplicate the effective parameters of FPX-049-A and FPX-049-B, while adding time-zone labels. Each of the two repeated minutes remains a separate UTC instant. Only the duplicate labels are folded. Setting both tools to midnight and switching from civil to apparent solar time changed one or more pillars for 78 of the 309 inputs.

## 用中文复核

在 `references.jsonl` 中查找案例 `FPX-025-B`，再用 `input_id` 和 `profile` 对上原结果。想看四组对照，只按 `input_id` 查。省略选项的实测值要分开取，八字看 `solar_23`，紫微看 `civil_23`。两个纽约回拨时刻相隔一小时。去重时合并同一时刻的重复编号，保留两个不同时刻。

## Provenance and limits

FatePal contributors combined both sides of [168 chart pairs](https://github.com/PRCrecluse/fatepal/blob/bbbbe519305ea80e901f11c5872240ac7c930d85/data/pairs.jsonl) and 35 timed [Local Tools examples](https://github.com/PRCrecluse/fatepal/releases/tag/local-guide-v1.0.0), excluding a nonexistent time and an unknown hour. We grouped duplicates, reran both servers and derived these tables. The code and the [upstream revision](https://github.com/openfate-ai/openfate-mcp/tree/610e1ede20f245992b64cdfe11660e7d6a124d74) are pinned in the replay guide.

This sample emphasizes clock and calendar boundaries. It cannot estimate how often an arbitrary person would receive different results. It provides no evidence of predictive accuracy. The data contain no user histories, private readings or personal identifiers.

Cite FatePal contributors, *FatePal MCP Clock Settings*, version 1.1.0, case ID and profile, with credit to OpenFate Engineering, OpenFate, SylarLong and iztro contributors, 6tail and Don Cross. The adapted data are distributed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Preserve the [source notices](https://github.com/PRCrecluse/fatepal-devkit/blob/v1.1.0/mcp-clocks/NOTICE.md) and describe any further changes.
