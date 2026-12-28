# FatePal Developer Kit

[中文說明](README.md) · [FatePal reference](https://fatepal.ai/developers) · [Download v1.0.0](https://github.com/PRCrecluse/fatepal-devkit/archive/refs/tags/v1.0.0.zip)

Choose a local tool for auditing a chart input. The 48 synthetic strings here exercise a Four Pillars importer. The [Chart Lab](https://prcrecluse.github.io/fatepal/#case=FPX-001&lang=en) uses a separate collection of 168 paired calculations to show the effect of changing one assumption.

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
