# 实验 C：同账号横向模型/档位 & 跨端换网对照报告

- 参考库快照：`2026-12-30T05:56:00.421Z`（SHA256 `e3c2ab652ebb4625...`），评分器 `lmfpd 0.4.0`
- 起始题轮：`plan.json` 第 `21` 轮（与主双账号实验 1–20 轮完全隔离）
- 固定环境说明：Built-in clean browser, Account A (Pro), no tools, no banners; observed default_model_slug=gpt-6.3-astra-wm on Astra 6.3 High

## 三题合并结果

| 条件（账号 · 模型/档位 · 端/网络） | 轮次 | 三题合并首选 | 库内概率 | Astra 6.3 排名 | Luna 5.6 排名 | 空行分块 | 界面思考秒数 | DevTools Slug |
|---|---:|---|---:|---:|---:|---|---|---|
| `A-Pro-Astra6.3-High-CleanBrowser` | 21 | **`gpt-5.6-luna`** | 99.882% | 36 | 1 | `0/3` | `none\|none\|none` | `init:gpt-6.3-astra-wm\|init:gpt-6.3-astra-wm\|init:gpt-6.3-astra-wm` |
| `A-Pro-GPT6.1-Terra-CleanBrowser` | 21 | **`gpt-5.6-luna`** | 99.917% | 44 | 1 | `0/3` | `none\|none\|none` | `init:gpt-6.1-terra-wm\|init:gpt-6.1-terra-wm\|init:gpt-6.1-terra-wm` |
| `A-Pro-GPT6.2-Sol-CleanBrowser` | 21 | **`gpt-6.2-sol`** | 93.765% | 2 | 41 | `0/3` | `UI:none / wall:~33s\|UI:none / wall:~35s\|UI:none / wall:~31s` | `init:gpt-6-2-thinking-wm\|init:gpt-6-2-thinking-wm\|init:gpt-6-2-thinking-wm` |
| `A-Pro-Astra6.3-Pro-CleanBrowser` | 21 | **`gpt-5.6-luna`** | 93.135% | 54 | 1 | `0/3` | `UI:none / wall:~53s\|UI:none / wall:~70s\|UI:none / wall:~305s (thought ~288s)` | `init:gpt-6.3-astra-wm\|init:gpt-6.3-astra-wm\|init:gpt-6.3-astra-wm` |

各条件仅一组三题。差异可用于设计后续复测，不能据此识别后台策略或归因于网络、客户端或账号。
