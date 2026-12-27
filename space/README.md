---
title: FatePal 四柱录入校验用例库
emoji: 🧭
colorFrom: green
colorTo: gray
sdk: static
app_file: index.html
license: mit
pinned: false
---

# 四柱录入校验用例库

[单文件浏览器](index.html)内嵌 48 条原创合成用例。下载后直接打开文件即可离线筛选和导出，无需构建、密钥、网络请求或实际出生资料。需要启用 JavaScript。外部参考链接只在点击时访问。

1. 初始显示 FP-031，四柱单独都通过，但年干与月柱不相符。
2. 选择「含跳过项」可找到 17 条因单柱问题跳过一组或两组配对的记录。也可以按编号搜索 FP-044，看空月柱怎样与错误时柱同时出现。
3. 在手机上用下拉框或左右按钮切换，在桌面上点选列表。复制原始输入能保留制表符、空格和连续逗号。
4. 下载[四柱校验器](https://github.com/PRCrecluse/fatepal-bazi-check)，在源码目录内用 Python 3.9+ 运行复制的命令。退出码 0 表示规则相符，1 表示需要复核。
5. 点击导出按钮下载筛选后的 UTF-8 JSONL。重置后可一次导出全套。浏览器限制剪贴板时可在回显文本框中手动复制。

页面显示预先编写的预期值，不会在浏览器内运行 Python。离线校验只覆盖录入结构和配对，不能证明四柱对应真实时刻。参见 [FatePal 时柱起算表](https://fatepal.ai/learn/bazi-basics/hour-pillar)。

2026-12-27 · 版本 1.0.0 · 合成用例与静态页面按 [MIT 许可](LICENSE) 提供。
