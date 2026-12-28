# FatePal 开发工具与四柱校验样例集

[English usage guide](README.en.md)

在排盘软件中，钟表时间可能出现两次，四柱逐个合法也可能彼此冲突。这个项目把常见输入问题整理为可离线重放的小型测试集，并提供三个工具和本地助手的接入示例。

## 先看一个失败用例

下载本仓库，打开 [space/index.html](space/index.html)。页面内置 48 条原创合成用例，可按输入类型或校验结果筛选、复制命令和导出 JSONL。也可以在项目根目录使用 Python 3.9 及以上版本执行：

```sh
python3 check.py
python3 check.py FP-031
```

FP-031 的原文是「甲辰戊寅甲午甲子」。四柱分别合法，依甲年起月规则寅月应是丙寅，故 year_month 项需要复核。对照 [FatePal 的节令月说明](https://fatepal.ai/learn/bazi-basics/month-command)和[起时表](https://fatepal.ai/learn/bazi-basics/hour-pillar)。程序不推断真实生日。

check.py 核对数据文件与页面内嵌数据的逐条一致性和四条文档映射，输出预先标注的结果。要真正执行四柱算法，可在项目根目录按下面的命令对账。首次下载需要访问 GitHub，执行阶段不发出网络请求。

```sh
git clone --branch v1.0.0 --depth 1 https://github.com/PRCrecluse/fatepal-bazi-check.git ../fatepal-bazi-check
python3 dataset/verify.py ../fatepal-bazi-check/fatepal_bazi_check.py
```

## 按任务选择

| 问题 | 项目和运行环境 | 可复查的结果 |
|---|---|---|
| 四柱中哪一处要回查原文？ | [四柱校验 · Python 3.9+](https://github.com/PRCrecluse/fatepal-bazi-check) | 月干、时干、非法配对与跳过原因，支持批量 CSV |
| 回拨时刻对应几个 UTC 时间？ | [时区解析 · Node.js 20+](https://github.com/PRCrecluse/fatepal-civil-time) | 候选时刻、当地偏移、时区库版本，支持批量 JSONL |
| 两列闸门为什么能形成通道？ | [身体图分析 · Node.js 18+](https://github.com/PRCrecluse/fatepal-bodygraph) | 64 个闸门的来源、36 条通道、九个中心与连通路径 |
| 怎样通过一个本地助手调用三项检查？ | [MCP stdio · Node.js 20+ 与 Python 3.9+](https://github.com/PRCrecluse/fatepal-mcp) | 三个工具的结构化响应，含调用样例与错误处理 |

## 接入现有项目

- 将 [48 条用例](dataset/cases.jsonl) 加入导入程序的回归测试。12 条规则相符，36 条应标记复核。字段及边界见[数据卡](dataset/README.md)。请保留连续分隔符和空白，依据 id 关联结果。
- 在支持技能的客户端安装 [fatepal-check](skills/fatepal-check/SKILL.md)，另按 MCP 仓说明配置本地进程。提示词示例为「用 resolve_civil_time 检查纽约 2021-11-07T01:30，保留两个 UTC 候选，不代选」。
- [任务清单](catalog.json)和 [OpenAPI 清单](docs/openapi.json)描述可匿名读取的 Markdown 指南。GET 只返回文档，不提交出生资料。计算在本地完成，误录时先修正输入。无需令牌、注册、付费 API 或第三方计算库。
- 在网页中复查[星盘参数](https://fatepal.ai/tools/astro-chart)和[身体图激活](https://fatepal.ai/tools/human-design)。盘面结构和传统标签不构成预测依据。

在线阅读[开发者指南](https://fatepal.ai/developers)，或直接打开[合成用例浏览器](https://fatepal.ai/developers/examples)。请勿把真实出生信息作为公开测试数据。

## 获取源码与维护

[下载 v1.0.0 源码](https://github.com/PRCrecluse/fatepal-devkit/archive/refs/tags/v1.0.0.zip) 并解压后，在根目录运行 `python3 check.py`。源码使用 [MIT 许可](LICENSE)。欢迎按[贡献说明](CONTRIBUTING.md)提交可复现的合成样例。

## 输入核对之后怎么比较两张盘？

[排盘实验室](https://prcrecluse.github.io/fatepal/#lang=zh-CN)提供 168 组合成对照，使用 FPX 编号。原有 FP 编号的 48 条样例用于检查录入。比如 FP-031 复核年干和月柱的搭配，FPX-001 则在同一个钟点切换换日规则，日柱改变而时柱相同。两组编号分开保留。

[三盘开源代码与命令行](https://github.com/PRCrecluse/fatepal) · [紫微三方四正速查](https://github.com/PRCrecluse/fatepal-ziwei-palaces) · [对照实验 MCP 工具](https://github.com/PRCrecluse/fatepal/blob/main/docs/agents.md)
