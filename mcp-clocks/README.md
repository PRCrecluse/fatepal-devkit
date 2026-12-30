# FatePal MCP Clock Settings 1.1.0

A reproducible comparison of the clocks used for BaZi (Four Pillars) and Zi Wei Dou Shu. Choose a time scale and a day boundary, then export the same choices for two local [Model Context Protocol](https://modelcontextprotocol.io/) servers.

[English viewer](https://prcrecluse.github.io/fatepal-devkit/) · [简体中文](https://prcrecluse.github.io/fatepal-devkit/zh-cn/) · [繁體中文](https://prcrecluse.github.io/fatepal-devkit/zh-tw/) · [Offline ZIP](https://github.com/PRCrecluse/fatepal-devkit/releases/download/v1.1.0/FatePal-MCP-Clocks-1.1.0.zip) · [Data and field definitions](data/README.md)

## Which clock should I record?

Record the local date and minute, the numeric UTC offset that was in effect, the coordinates and both conventions. Preserve the time reported by each calculation. An apparent solar clock can differ by a second between chart systems. For an ambiguous local minute, keep each candidate offset separate.

For [FPX-025-B](https://prcrecluse.github.io/fatepal-devkit/#FPX-025-B), the input is 29 February 2024 at 01:04, UTC+08:00, 30.25° N, 115° E. The synthetic example uses the engine parameter `female`. The UTC instant is 28 February at 17:04.

| Choice | BaZi clock | Hour pillar | Zi Wei clock | Life / Body branches |
| --- | --- | --- | --- | --- |
| Both servers, apparent solar time and midnight | 00:31:26 | 壬子 | 00:31:26 | 寅 / 寅 |
| OpenFate MCP 0.8.0, clock and boundary omitted | 00:31:26 | 壬子 | 01:04:00 | 丑 / 卯 |
| Both servers, civil time and midnight | 01:04:00 | 癸丑 | 01:04:00 | 丑 / 卯 |

The Zi Wei clock crossed the 01:00 threshold. The BaZi request kept the apparent solar clock. See [the original pair](https://prcrecluse.github.io/fatepal/case-rows/#FPX-025-B) before applying a different convention.

## Use the saved results

After unzipping, open `guide/index.html` for the interactive viewer. In the source repository, first change into `mcp-clocks`. In the ZIP, the scripts are already at the top level. Use Python 3.9 or newer with an IANA time-zone database. Some platforms require the Python `tzdata` package.

```sh
python3 clocks.py FPX-025-B
python3 clocks.py beijing-2 --profile solar_23
python3 clocks.py new-york-1 --profile civil_00 --requests fatepal
python3 clocks.py new-york-1 --profile civil_00 --requests openfate
python3 verify.py
python3 -m unittest -v
python3 build.py --output dist/guide
```

Without `--requests`, the command reads the stored measurements. With it, the output contains four JSON Lines messages for a fresh stdio session. Send `initialize` and wait for a compatible response before `notifications/initialized` and the two `tools/call` requests. Each output targets one server. The command prepares messages locally and does not start the server.

| Choice | FatePal `input` | OpenFate BaZi | OpenFate Zi Wei |
| --- | --- | --- | --- |
| Civil clock | `solar=false` | `enableTrueSolarTime=false` | `clock=civil` |
| Apparent solar clock | `solar=true` | `enableTrueSolarTime=true` | `clock=apparent-solar` |
| New day at midnight | `midnight=true` | `dayBoundaryMode=MIDNIGHT_00` | `dayBoundary=midnight` |
| New day at 23:00 | `midnight=false` | `dayBoundaryMode=ZI_HOUR_23` | `dayBoundary=zi-23` |

The profiles `civil_00`, `civil_23`, `solar_00` and `solar_23` encode these choices. The two tools on the FatePal side are `local_chart` and `local_ziwei_palaces`. The OpenFate side uses `calculate_bazi_chart` and `calculate_ziwei_chart`. Longitude is positive east. Both use the total UTC offset in force, so the separate BaZi DST adjustment is zero. We set Zi Wei leap-month handling to `split-halves`.

### Prepare a new request

```sh
printf '%s\n' '{"date":"2021-11-07","time":"01:30","offset":-5,"timeZone":"America/New_York","latitude":40.7128,"longitude":-74.006,"gender":"female"}' |
  python3 clocks.py --stdin --requests fatepal --profile solar_00
```

This synthetic minute occurs twice. With `offset=-4` the UTC time is 05:30. With `offset=-5` it is 06:30. If a zone is supplied, the CLI checks that the time and offset occurred together in the local time-zone database. A nonexistent minute fails. Without a zone it checks the offset and calendar only. The peer requests encode the numeric offset. FatePal also receives the optional zone for its own check.

Use one UTF-8 JSON object up to 4,096 bytes, a Gregorian date in 1901–2098, a 24-hour minute, a UTC offset in hours between −12 and +14 with whole-minute precision, numerical coordinates strictly between the poles and an engine parameter of `female` or `male`. Supply a known offset. The tool does not infer missing times, convert text addresses or use an account. For private inputs use a local pipe and review any downstream request logs. Keep personal details out of the command history, public issues and shared links.

## What was compared?

[168 pairs](https://github.com/PRCrecluse/fatepal/blob/bbbbe519305ea80e901f11c5872240ac7c930d85/data/pairs.jsonl) provide 336 named sides. Of [37 local examples](https://prcrecluse.github.io/fatepal/local-tools/), 35 contain a usable time. We excluded one gap and one unknown hour. Two city entries repeat the two New York records FPX-049-A and FPX-049-B. Their zone labels validate offsets without adding distinct time settings. Grouping by date, minute, offset, coordinates and engine gender leaves 309 base inputs and 252 UTC instants.

1. Run every base input under four explicit profiles on FatePal Local 1.5.0 and OpenFate MCP 0.8.0. The tested fields agree across all **1,236** paired results. Run the 35 zone-labelled examples again under all four profiles on FatePal.
2. Repeat the OpenFate requests for all 309 inputs with only the two clock and boundary choices removed. Repeat once more without `dstOffset` or `leapMonth`. In both controls BaZi matched `solar_23` and Zi Wei matched `civil_23`. The latter control returned zero DST adjustment and split-halves leap handling. Other versions, named-zone workflows or extra precision need fresh checks.
3. Compare the recorded profile for each named case to those observed defaults. Count a BaZi change if one or more pillar strings differ. Count a Zi Wei change if the normalized palace record differs. Clock differences on their own and onset availability do not count as a change.

| Counted unit | BaZi alone | Zi Wei alone | Both | Unchanged | Changed |
| --- | ---: | ---: | ---: | ---: | ---: |
| 371 named cases | 69 | 18 | 45 | 239 | 132 |
| 369 distinct settings | 68 | 18 | 45 | 238 | 131 |

The checked fields are the UTC instant, the two calculated clocks, placement date, four pillar strings, availability of cycle onset, Life and Body branches and a digest of the Life and Body indices, five-element bureau, twelve palace records and four transformations. The implementations share underlying calculation code. The experiment checks interoperability in boundary-heavy synthetic cases. It cannot establish predictive accuracy, prevalence, or agreement on unexamined outputs such as narrative reports.

### Hold one choice fixed

| Switch on the same 309 inputs | Pillars changed | Palace record changed | Either | Both |
| --- | ---: | ---: | ---: | ---: |
| Civil to solar at midnight | 78 | 76 | 78 | 76 |
| Civil to solar at 23:00 | 71 | 69 | 71 | 69 |
| Midnight to 23:00 on civil time | 41 | 41 | 41 | 41 |
| Midnight to 23:00 on solar time | 42 | 42 | 42 | 42 |

- [Beijing at the Start of Spring](https://prcrecluse.github.io/fatepal-devkit/#beijing-2) has 16:30 civil time and 16:01:46 apparent solar time. The year and month change from 甲辰 丙寅 to 癸卯 乙丑 under the tested solar-term convention.
- [FPX-001-A](https://prcrecluse.github.io/fatepal-devkit/#FPX-001-A) keeps both Life and Body in 寅. Under a 23:00 boundary the placement date changes from 29 February to 1 March. The full Zi Wei record changes even with the same two branches.
- [FPX-026-B](https://prcrecluse.github.io/fatepal-devkit/#FPX-026-B) gives 02:57:15 for BaZi and 02:57:16 for Zi Wei. Keep both values in a report.

## Replay with the real servers

Use trusted local executables. The offline comparison and request builder do not require either dependency. Optional live replay starts both specified Node.js programs as child processes with synthetic inputs. Use a separate working directory for the downloaded software. Review the sources before executing them. The server code is outside this kit.

1. Get [FatePal Local Tools 1.0.0](https://github.com/PRCrecluse/fatepal/releases/download/local-guide-v1.0.0/FatePal-Local-Tools-1.0.0.zip). Check the ZIP SHA-256, `fe3041af0ed394ee23db2a749cbf72340a123a94467cb304b9e0be91fa858c07`. Unzip it to obtain `FatePal-Local-Tools-1.0.0/fatepal.mjs`. The included server identifies itself as `fatepal-local` 1.5.0.
2. Use the [tested revision](https://github.com/openfate-ai/openfate-mcp/tree/610e1ede20f245992b64cdfe11660e7d6a124d74) of OpenFate MCP. The build uses Node.js 20 or newer. From this directory on macOS or Linux, with the unpacked kit in its parent folder, run the following.

```sh
git clone https://github.com/openfate-ai/openfate-mcp.git ../openfate-mcp
(
  cd ../openfate-mcp &&
  git checkout --detach 610e1ede20f245992b64cdfe11660e7d6a124d74 &&
  npm ci --ignore-scripts --no-fund --no-audit &&
  npm run build
)
```

3. Once the files are local, run the following offline. Remove `--all` to check just FPX-025-B or replace it with `--case new-york-2`. The launcher enables the required local-input and chart-study tools on the FatePal child process only. It runs each tool after the protocol handshake and checks the server names, versions, returned fields and omission controls.

```sh
python3 replay.py --all \
  --fatepal ../FatePal-Local-Tools-1.0.0/fatepal.mjs \
  --openfate ../openfate-mcp/dist/stdio.js
```

This release was replayed locally with Node.js 20.20.2, 22.24.0, 24.24.0 and 26.13.1. The original matrix was independently recorded on 20.20.2 and 26.13.1. The standard-library `verify.py` checks the JSON Lines files, equivalent CSV rows, joins, UTC values, statistics and request adapters. It works without Node.js. The optional `parquet_check.py` checks the columnar copy with PyArrow.

## Citation and reuse

FatePal contributors. *FatePal MCP Clock Settings*, Developer Kit 1.1.0. [Versioned source](https://github.com/PRCrecluse/fatepal-devkit/tree/v1.1.0/mcp-clocks). Cite the case, profile and exact server revisions. For example, use `FPX-025-B`, `685107076e71`, `solar_00`.

The software is MIT. The new clock dataset and adapted examples use CC BY 4.0. See the [source credits and changes](NOTICE.md). This independent project has no implied endorsement by the upstream authors.
