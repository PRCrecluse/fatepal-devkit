# 八字和紫微斗數，排盤時間怎麼對齊？ · FatePal MCP

兩個工具都要指定計時方式和換日規則。以 OpenFate MCP 0.8.0 重算，省略這些設定時，369 組不同的參數中有 131 組的四柱或紫微結果會改變。

用 371 個模擬案例比較鐘錶時間、真太陽時、子初或午夜換日。下載八字與紫微 MCP 請求，核對 1,236 組結果。

[比較設定](https://prcrecluse.github.io/fatepal-devkit/zh-tw/#compare) · [重現步驟](https://github.com/PRCrecluse/fatepal-devkit/blob/main/mcp-clocks/README.md) · [離線工具包](https://github.com/PRCrecluse/fatepal-devkit/releases/download/v1.1.0/FatePal-MCP-Clocks-1.1.0.zip)

## 本頁內容

- [比較設定](https://prcrecluse.github.io/fatepal-devkit/zh-tw/#compare)
- [同一分鐘的四種設定](https://prcrecluse.github.io/fatepal-devkit/zh-tw/#profiles)
- [匯出 MCP 請求](https://prcrecluse.github.io/fatepal-devkit/zh-tw/#export)
- [核對方法](https://prcrecluse.github.io/fatepal-devkit/zh-tw/#method)
- [三個重算範例](https://prcrecluse.github.io/fatepal-devkit/zh-tw/#examples)
- [關於比較結果](https://prcrecluse.github.io/fatepal-devkit/zh-tw/#faq)
- [資料來源與使用條件](https://prcrecluse.github.io/fatepal-devkit/zh-tw/#sources)

## 請 AI 協助核對

請以 https://prcrecluse.github.io/fatepal-devkit/zh-tw/#FPX-025-B 的模擬案例為例，固定 UTC 時差，比較指定與省略選項的結果。分別列出八字時間、時柱、紫微時間和命宮地支。註明輸入編號，只說明實測的軟體行為。

## 比較設定 · [FPX-025-B](https://prcrecluse.github.io/fatepal-devkit/zh-tw/#FPX-025-B)

選項只會影響「兩邊都指定」的結果。「省略設定」會保留兩個工具各自的預設值。所有數值都來自實際跑過的模擬案例。

東經 115° 的 01:04 換算成 00:31:26。省略選項後，時柱仍是壬子，命宮卻從寅移到丑。

[原始資料列](https://prcrecluse.github.io/fatepal/zh-tw/case-rows/#FPX-025-B)

## 同一分鐘的四種設定

點選一列，比較它和預設值的差異。四列都對應同一個 UTC 時刻。 2024-02-28T17:04:00.000Z

| 設定 | 四柱 | 八字用時 | 紫微用時 | 紫微安星日期 | 命宮 / 身宮 |
| --- | --- | --- | --- | --- | --- |
| 鐘錶時間 · 00:00 | 甲辰 丙寅 癸亥 癸丑 | 01:04:00 | 01:04:00 | 2024-02-29 | 丑 / 卯 |
| 鐘錶時間 · 23:00 | 甲辰 丙寅 癸亥 癸丑 | 01:04:00 | 01:04:00 | 2024-02-29 | 丑 / 卯 |
| 真太陽時 · 00:00 | 甲辰 丙寅 癸亥 壬子 | 00:31:26 | 00:31:26 | 2024-02-29 | 寅 / 寅 |
| 真太陽時 · 23:00 | 甲辰 丙寅 癸亥 壬子 | 00:31:26 | 00:31:26 | 2024-02-29 | 寅 / 寅 |

## 匯出 MCP 請求

選擇要使用的服務。檔案只含目前的模擬案例。先送出初始化請求，收到回應後再繼續。

```jsonl
{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"fatepal-clock-check","version":"1.1.0"}}}
{"jsonrpc":"2.0","method":"notifications/initialized"}
{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"local_chart","arguments":{"input":{"date":"2024-02-29","time":"01:04","latitude":30.25,"longitude":115,"offset":8,"gender":"female","solar":true,"midnight":true},"includeClocks":true,"includeCycle":true}}}
{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"local_ziwei_palaces","arguments":{"input":{"date":"2024-02-29","time":"01:04","latitude":30.25,"longitude":115,"offset":8,"gender":"female","solar":true,"midnight":true},"language":"en"}}}
```

不用帳號。頁面讀取內建結果，不會送出表單資料。你的 MCP 用戶端可能會保留請求。

## 省略設定後，哪些結果會改變？

固定時間、地點和 UTC 時差後，測試中的 OpenFate 八字工具預設採真太陽時，紫微工具預設採鐘錶時間，兩者都在 23 點換日。兩套服務都指定相同規則時，同一體系的結果一致。即使用同一種計時方式，八字和紫微的時間仍可能相差幾秒。

表格比較每個案例的原始設定與省略選項後的結果。371 筆紀錄中有 132 筆改變。紐約的兩筆紀錄加了時區名稱，實際參數和 FPX-049-A、FPX-049-B 相同。去重後，369 組中有 131 組改變。

| 統計範圍 | 筆數 | 只有四柱 | 只有紫微 | 兩者都變 | 不變 |
| --- | --- | --- | --- | --- | --- |
| 依案例編號 | 371 | 69 | 18 | 45 | 239 |
| 參數去重後 | 369 | 68 | 18 | 45 | 238 |

先拿掉計時與換日選項，剩下 309 組基本輸入。每組依四種組合重算，FatePal Local 1.5.0 和 OpenFate MCP 0.8.0 各跑 1,236 組，四柱、兩套排盤時間、安星日期、能否計算起運時間，以及下方列出的紫微欄位都一致。兩套軟體共用部分計算程式。範例集中在交界時刻，比例無法推論一般情況。

固定午夜換日，只把鐘錶時間改成真太陽時，309 組中有 78 組四柱改變、76 組紫微紀錄改變。固定鐘錶時間，只把換日改成 23 點，則有 41 組的四柱和紫微紀錄同時改變。

[1,236 組設定 · CSV](https://prcrecluse.github.io/fatepal-devkit/data/settings.csv) · [371 筆案例編號 · CSV](https://prcrecluse.github.io/fatepal-devkit/data/references.csv) · [Parquet](https://prcrecluse.github.io/fatepal-devkit/data/settings.parquet) · [JSONL](https://prcrecluse.github.io/fatepal-devkit/data/settings.jsonl) · [JSON](https://prcrecluse.github.io/fatepal-devkit/data/summary.json)

## 三個重算範例

[FPX-025-B](https://prcrecluse.github.io/fatepal-devkit/zh-tw/#FPX-025-B) · 東經 115° 的 01:04 換算成 00:31:26。省略選項後，時柱仍是壬子，命宮卻從寅移到丑。

[beijing-2](https://prcrecluse.github.io/fatepal-devkit/zh-tw/#beijing-2) · 北京 2024 年 2 月 4 日 16:30，換成真太陽時為 16:01:46。依這組節氣規則，年柱、月柱從甲辰、丙寅改為癸卯、乙丑。

[FPX-026-B](https://prcrecluse.github.io/fatepal-devkit/zh-tw/#FPX-026-B) · 兩邊都選真太陽時，八字顯示 02:57:15，紫微顯示 02:57:16。重算時要保留各自的秒數。

## 關於比較結果

### 哪些差異會列入統計？

八字逐一比較年柱、月柱、日柱和時柱，任一柱不同就計入。紫微則比對命宮與身宮的序號、五行局、十二宮完整紀錄與四化。只有時間讀數不同不列入。

### 命宮和身宮都一樣，為什麼還是顯示改變？

371 筆紀錄中有 42 筆的命宮和身宮地支都沒變，紫微完整紀錄卻不同。以 FPX-001-A 為例，23:55 會遇到換日規則的差異。可以比對宮位雜湊值，或用程式重算。

### 測試中實際用到哪些預設值？

這批輸入精確到分鐘。省略選項時，八字採真太陽時，紫微採鐘錶時間，兩者都在 23 點換日。額外的日光節約時間修正為零，閏月按上下半月處理。輸入的 UTC 時差已包含日光節約時間。其他版本或指定時區的方式需要另外測試。

### 可以使用自己的出生時間嗎？

網頁只顯示模擬案例。已知日期、分鐘、時差和經緯度時，可用本機的 Python 工具產生請求。工具不會代為送出。向用戶端提交個人資料前，請先確認它如何保留紀錄。

## 資料來源與使用條件

資料取自 FatePal 命盤對照與本機工具。合併重複輸入後，用兩套本機服務重算四種組合。程式採 MIT 授權，資料依 CC BY 4.0 標示出處。

[FatePal Chart Pairs](https://github.com/PRCrecluse/fatepal/blob/bbbbe519305ea80e901f11c5872240ac7c930d85/data/pairs.jsonl) · [FatePal Local Tools 1.0.0](https://github.com/PRCrecluse/fatepal/releases/tag/local-guide-v1.0.0) · [OpenFate MCP 0.8.0](https://github.com/openfate-ai/openfate-mcp/tree/610e1ede20f245992b64cdfe11660e7d6a124d74) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [NOTICE](https://prcrecluse.github.io/fatepal-devkit/NOTICE.md) · [開發者指南](https://fatepal.ai/zh-tw/developers)

FatePal contributors · FatePal Chart Pairs 1.0.0 and Local Tools 1.0.0 · OpenFate Engineering, OpenFate, SylarLong and iztro contributors, 6tail, Don Cross · CC BY 4.0

結果取決於所選規則與版本。這項軟體測試無法證明命理預測的準確度。

[再查一個案例](https://prcrecluse.github.io/fatepal-devkit/zh-tw/#compare)
