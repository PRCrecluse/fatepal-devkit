# How do I align BaZi and Zi Wei clocks? · FatePal MCP

Set the clock and day boundary in both requests. In OpenFate MCP 0.8.0, leaving those choices out changed the Four Pillars or Zi Wei result for 131 of 369 distinct test settings.

Compare civil and apparent solar time, 23:00 and midnight in BaZi and Zi Wei Dou Shu. Try 371 synthetic cases, export MCP requests and check 1,236 outputs.

[Compare settings](https://prcrecluse.github.io/fatepal-devkit/#compare) · [How to reproduce](https://github.com/PRCrecluse/fatepal-devkit/blob/main/mcp-clocks/README.md) · [Offline kit](https://github.com/PRCrecluse/fatepal-devkit/releases/download/v1.1.0/FatePal-MCP-Clocks-1.1.0.zip)

## On this page

- [Compare settings](https://prcrecluse.github.io/fatepal-devkit/#compare)
- [Four ways to read the same minute](https://prcrecluse.github.io/fatepal-devkit/#profiles)
- [Export MCP requests](https://prcrecluse.github.io/fatepal-devkit/#export)
- [Method](https://prcrecluse.github.io/fatepal-devkit/#method)
- [Examples to check](https://prcrecluse.github.io/fatepal-devkit/#examples)
- [Questions about the comparison](https://prcrecluse.github.io/fatepal-devkit/#faq)
- [Sources and reuse](https://prcrecluse.github.io/fatepal-devkit/#sources)

## Prompt for an assistant

Use the FPX-025-B synthetic example at https://prcrecluse.github.io/fatepal-devkit/#FPX-025-B. Compare the supplied and omitted clock settings, keeping the UTC offset fixed. Report the BaZi clock, hour pillar, Zi Wei clock and Life palace branch for each result. Cite the input ID and distinguish tested software behavior from predictions.

## Compare settings · [FPX-025-B](https://prcrecluse.github.io/fatepal-devkit/#FPX-025-B)

The switches change the left result. The right result always uses the two tools’ observed defaults. These are recorded runs on synthetic examples.

At 115° E, 01:04 becomes 00:31:26. The hour pillar stays 壬子 when options are omitted, but the Life palace branch moves from 寅 to 丑.

[Source rows](https://prcrecluse.github.io/fatepal/case-rows/#FPX-025-B)

## Four ways to read the same minute

Select a row to compare it with the defaults. The UTC instant stays fixed. 2024-02-28T17:04:00.000Z

| Setting | Four Pillars | BaZi clock | Zi Wei clock | Zi Wei placement date | Life / Body |
| --- | --- | --- | --- | --- | --- |
| Civil time · 00:00 | 甲辰 丙寅 癸亥 癸丑 | 01:04:00 | 01:04:00 | 2024-02-29 | 丑 / 卯 |
| Civil time · 23:00 | 甲辰 丙寅 癸亥 癸丑 | 01:04:00 | 01:04:00 | 2024-02-29 | 丑 / 卯 |
| Apparent solar time · 00:00 | 甲辰 丙寅 癸亥 壬子 | 00:31:26 | 00:31:26 | 2024-02-29 | 寅 / 寅 |
| Apparent solar time · 23:00 | 甲辰 丙寅 癸亥 壬子 | 00:31:26 | 00:31:26 | 2024-02-29 | 寅 / 寅 |

## Export MCP requests

Choose the server that will receive these arguments. The files contain the selected synthetic case only. Send initialization first and wait for a response before continuing.

```jsonl
{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"fatepal-clock-check","version":"1.1.0"}}}
{"jsonrpc":"2.0","method":"notifications/initialized"}
{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"local_chart","arguments":{"input":{"date":"2024-02-29","time":"01:04","latitude":30.25,"longitude":115,"offset":8,"gender":"female","solar":true,"midnight":true},"includeClocks":true,"includeCycle":true}}}
{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"local_ziwei_palaces","arguments":{"input":{"date":"2024-02-29","time":"01:04","latitude":30.25,"longitude":115,"offset":8,"gender":"female","solar":true,"midnight":true},"language":"en"}}}
```

No account is needed. This viewer reads bundled results without submitting form data. Your MCP client may retain requests.

## What changed when the settings were left out?

With time, location and offset held fixed, OpenFate’s BaZi request in this test used apparent solar time by default. Its Zi Wei request used civil time. Both used a 23:00 day boundary. The left-hand comparison supplies the same explicit choices to both servers. A matching clock mode can still yield different seconds across systems.

These counts compare each recorded setting with the omitted options above. Of 371 case IDs, 132 changed. The two New York examples repeat FPX-049-A and FPX-049-B with time-zone labels. Counting each effective request once leaves 369 settings, of which 131 changed.

| Scope | Records | BaZi only | Zi Wei only | Both | No change |
| --- | --- | --- | --- | --- | --- |
| Named cases | 371 | 69 | 18 | 45 | 239 |
| Distinct settings | 369 | 68 | 18 | 45 | 238 |

FatePal Local 1.5.0 and OpenFate MCP 0.8.0 agreed on the tested outputs across 309 base inputs and four clock profiles, or 1,236 runs per server. The comparison covers the four pillar strings, both clocks, placement date, onset availability and the Zi Wei fields listed below. The two projects share calculation code. These cases concentrate on boundaries, so the counts do not estimate population frequencies.

Hold the boundary at midnight and switch only from civil to solar time. In 78 of 309 inputs the pillars changed, and in 76 the Zi Wei record changed. Keep civil time and move only the boundary to 23:00. Both changed in the same 41 inputs.

[All 1,236 settings · CSV](https://prcrecluse.github.io/fatepal-devkit/data/settings.csv) · [371 case IDs · CSV](https://prcrecluse.github.io/fatepal-devkit/data/references.csv) · [Parquet](https://prcrecluse.github.io/fatepal-devkit/data/settings.parquet) · [JSONL](https://prcrecluse.github.io/fatepal-devkit/data/settings.jsonl) · [JSON](https://prcrecluse.github.io/fatepal-devkit/data/summary.json)

## Examples to check

[FPX-025-B](https://prcrecluse.github.io/fatepal-devkit/#FPX-025-B) · At 115° E, 01:04 becomes 00:31:26. The hour pillar stays 壬子 when options are omitted, but the Life palace branch moves from 寅 to 丑.

[beijing-2](https://prcrecluse.github.io/fatepal-devkit/#beijing-2) · In Beijing on 4 February 2024, 16:30 civil time is 16:01:46 on the solar clock. With the tested solar-term convention, 甲辰 丙寅 becomes 癸卯 乙丑.

[FPX-026-B](https://prcrecluse.github.io/fatepal-devkit/#FPX-026-B) · The clocks read 02:57:15 and 02:57:16 under the same solar setting. Keep both seconds in a reproducible report.

## Questions about the comparison

### What counts as a change?

For BaZi, at least one of the four pillar strings must differ. For Zi Wei, we compare the Life and Body palace indices, the five-element bureau, all twelve palace records and the four transformations. A clock change alone does not count.

### Can the palace branches agree while the record changes?

Yes. In 42 of the 371 recorded examples the Life and Body branches stayed the same while the Zi Wei record changed. FPX-001-A shows a date roll at 23:55. Compare the full record hashes or run the replay.

### Which defaults were checked?

For these minute inputs, omitting the BaZi switches gave apparent solar time with a 23:00 boundary. Zi Wei used civil time and 23:00. The omitted DST adjustment resolved to zero and leap-month handling to split-halves. The supplied UTC offset already includes any daylight saving. Other versions and time-zone inputs require fresh checks.

### Can I try a private birth time?

The viewer is limited to synthetic cases. The local Python tool can prepare request messages for a known date, minute, offset and coordinates. It does not call a server. Check the receiving client’s retention policy before sending personal information.

## Sources and reuse

Adapted from FatePal Chart Pairs and Local Tools. We grouped repeated inputs and replayed all four clock profiles with the two local servers. Code is MIT. Credit the data sources under CC BY 4.0.

[FatePal Chart Pairs](https://github.com/PRCrecluse/fatepal/blob/bbbbe519305ea80e901f11c5872240ac7c930d85/data/pairs.jsonl) · [FatePal Local Tools 1.0.0](https://github.com/PRCrecluse/fatepal/releases/tag/local-guide-v1.0.0) · [OpenFate MCP 0.8.0](https://github.com/openfate-ai/openfate-mcp/tree/610e1ede20f245992b64cdfe11660e7d6a124d74) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [NOTICE](https://prcrecluse.github.io/fatepal-devkit/NOTICE.md) · [Developer guide](https://fatepal.ai/en/developers)

FatePal contributors · FatePal Chart Pairs 1.0.0 and Local Tools 1.0.0 · OpenFate Engineering, OpenFate, SylarLong and iztro contributors, 6tail, Don Cross · CC BY 4.0

Results depend on the stated conventions and versions. This software test does not establish predictive accuracy.

[Compare another case](https://prcrecluse.github.io/fatepal-devkit/#compare)
