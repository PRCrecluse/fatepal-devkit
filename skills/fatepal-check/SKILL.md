---
name: fatepal-check
description: 核对四柱干支录入、当地时刻的夏令时歧义或两列闸门构成的完整通道。用于要求复算结构和输入错误的任务。
---

只收集任务需要的字段。使用合成数据展示流程。无需提交姓名、账号、出生证明、照片或聊天记录。工具为本地 stdio，不需要 API Key。若缺少工具，指向 https://github.com/PRCrecluse/fatepal-mcp/tree/v1.0.0 的安装说明，不模拟执行。

1. 时间歧义使用 resolve_civil_time。输入 local 和 timeZone，保留时区数据库版本。gap 要求复查原始记录，fold 展示所有候选及 UTC 偏移并等待核对，unique 返回唯一候选。不代选，不使用真太阳时。
2. 四柱转录使用 check_pillars，依次传年、月、日、时四个字符串。先列每个冲突项的原值及理由，再列单柱未通过时跳过的项目。保留原始值，不擅自改录，不把结构一致解释为历史真实。
3. 身体图使用 trace_channels，输入 personality 和 design 两组闸门整数。列完整通道、分组和实际存在的动力路径。若只有出生日期，先让用户在 https://fatepal.ai/tools/human-design 取得两列激活，不能编造闸门。

每次报告运行状态、输入范围、结果和局限。工具报错时纠正输入再重试一次。未解决的差异明确标注，不对性格、健康或未来做推断。
