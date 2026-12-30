# FatePal Developer Kit

[中文說明](README.md) · [FatePal reference](https://fatepal.ai/developers) · [Download v1.0.0](https://github.com/PRCrecluse/fatepal-devkit/archive/refs/tags/v1.0.0.zip)

Choose a local tool for auditing a chart input. The 48 synthetic strings here exercise a Four Pillars importer. The [Chart Lab](https://prcrecluse.github.io/fatepal/#case=FPX-001&lang=en) uses a separate collection of 168 paired calculations to show the effect of changing one assumption.

## Why can the hour pillar agree when the Life palace differs?

[Compare clocks](https://prcrecluse.github.io/fatepal-devkit/#FPX-025-B) · [v1.1.0 offline kit](https://github.com/PRCrecluse/fatepal-devkit/releases/download/v1.1.0/FatePal-MCP-Clocks-1.1.0.zip) · [Method and replay](mcp-clocks/README.md) · [Dataset card](mcp-clocks/data/README.md)

In **FPX-025-B**, 01:04 at 115° E and UTC+08:00 becomes 00:31:26 with apparent solar time. With a midnight boundary and the same clock for both charts, the hour pillar is 壬子 and the Life branch is 寅. When the clock and boundary choices are omitted in OpenFate MCP 0.8.0, the hour pillar stays 壬子. Zi Wei uses 01:04 and the Life branch becomes 丑.

Across 371 named examples there are 369 distinct settings. Omitting those choices changed a pillar or the Zi Wei record for 131 of them. We also ran four explicit profiles on each of 309 base inputs. FatePal Local 1.5.0 and OpenFate MCP 0.8.0 agreed on the tested fields for all 1,236 profiles. They share calculation code. This is a test of reproducibility.

Run these commands from the v1.1.0 source root to inspect the example, prepare messages for one server and verify the files offline.

```sh
python3 mcp-clocks/clocks.py FPX-025-B
python3 mcp-clocks/clocks.py new-york-2 --profile civil_00 --requests fatepal
python3 mcp-clocks/verify.py
```

[All profiles in Parquet](mcp-clocks/data/settings.parquet) · [CSV](mcp-clocks/data/settings.csv) · [Case lookup](mcp-clocks/data/references.csv) · [CC BY 4.0 credits for the new clock data](mcp-clocks/NOTICE.md)

The original 48 importer examples below retain their original terms and work independently.

## Reproduce the example

Run the following in a fresh directory. After cloning, these commands work offline.

```sh
git clone --branch v1.0.0 --depth 1 https://github.com/PRCrecluse/fatepal-devkit.git
cd fatepal-devkit
python3 check.py
python3 check.py FP-031
```

Requires Python 3.9 or later. The check confirms that all 48 JSONL records match the browser's embedded copy and that the four reference operations resolve. Twelve inputs pass the intended rules, 36 require review. The second command prints the expected annotations. To perform the actual validation use the [checker](https://github.com/PRCrecluse/fatepal-bazi-check) and run `python3 dataset/verify.py ../fatepal-bazi-check/fatepal_bazi_check.py` with the repositories side by side.

FP-031 contains four valid stem–branch pairs but the month conflicts with the year stem. Compare it with the [versioned dataset](dataset/cases.jsonl) and [input browser](https://fatepal.ai/developers/examples).

## Choose a task

| Question | Local project | Output |
| --- | --- | --- |
| Was the local clock repeated? | [Civil time](https://github.com/PRCrecluse/fatepal-civil-time) | All UTC candidates, offsets and host time-zone version |
| Which palaces relate to the Spouse palace? | [Zi Wei palace lookup](https://github.com/PRCrecluse/fatepal-ziwei-palaces) | Two trines and one opposite palace |
| How do gates connect to centers? | [BodyGraph](https://github.com/PRCrecluse/fatepal-bodygraph) | Complete channels and paths |
| Can a local assistant run three checks? | [Input-checking MCP server](https://github.com/PRCrecluse/fatepal-mcp) | Structured outputs without a network endpoint |
| Why did two charts disagree? | [FatePal Chart Lab](https://github.com/PRCrecluse/fatepal) | A controlled diff with the exact paired inputs |

## Reuse

The [MIT license](LICENSE) applies to this tool. Cite the [software version](CITATION.cff) and the exact input used for a comparison. Keep real birth records and personal exports out of public issues.
