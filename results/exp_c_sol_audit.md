# 实验 C 补充排查：GPT-6.2 Sol（Web 复测 + A/B 弹窗 + 桌面端 Max 对照）

- 参考库快照：`2026-12-30T05:56:00.421Z`，评分器 `lmfpd 0.4.0`
- 测试账号：同一 Account A（Pro 5×）

| 条件 | 客户端 | 题项 | 首选模型 | 库内概率 | 6.2 Sol 排名 | 6.3 Astra 排名 | 5.6 Luna 排名 | 说明 |
|---|---|---|---|---:|---:|---:|---:|---|
| `Web-Sol6.2-High-Retest-R22` | Web (Clean Browser) | 1 (A/B Opt 1 - kept on Skip) | **`gpt-5.6-luna`** | - | #25 | #42 | #1 | OpenAI A/B comparison modal Option 1 |
| `Web-Sol6.2-High-Retest-R22` | Web (Clean Browser) | 1 (A/B Opt 2 - alternate) | **`gpt-6.2-sol`** | - | #1 | #2 | #30 | OpenAI A/B comparison modal Option 2 |
| `Web-Sol6.2-High-Retest-R22` | Web (Clean Browser) | 2 | **`gpt-6.2-sol`** | - | #1 | #3 | #58 | Normal single reply |
| `Web-Sol6.2-High-Retest-R22` | Web (Clean Browser) | 3 | **`gpt-6.3-astra`** | - | #3 | #1 | #66 | Normal single reply |
| `Web-Sol6.2-High-Retest-R22` | Web (Clean Browser) | 1(Opt1)+2+3 | **`gpt-6.3-astra`** | 48.25% | #2 | #1 | #16 | Merged with A/B Opt 1 |
| `Web-Sol6.2-High-Retest-R22` | Web (Clean Browser) | 1(Opt2)+2+3 | **`gpt-6.3-astra`** | 71.98% | #2 | #1 | #61 | Merged with A/B Opt 2 |
| `Web-Sol6.2-Max-R22` | Web (Clean Browser) | 1 | **`gpt-6.2-sol`** | - | #1 | #2 | #67 | New chat; pill: 6.2 Sol 最高 |
| `Web-Sol6.2-Max-R22` | Web (Clean Browser) | 2 | **`gpt-6.2-sol`** | - | #1 | #2 | #85 | New chat; pill: 6.2 Sol 最高 |
| `Web-Sol6.2-Max-R22` | Web (Clean Browser) | 3 | **`gpt-6.3-astra`** | - | #2 | #1 | #87 | New chat; pill: 6.2 Sol 最高 |
| `Web-Sol6.2-Max-R22` | Web (Clean Browser) | 1+2+3 | **`gpt-6.2-sol`** | 76.20% | #1 | #2 | #85 | Merged R22 6.2 Sol 最高 |
| `Desktop-Sol6.2-Max-FullAccess` | Desktop App (完全访问) | Turn 1 | **`gpt-5.6-luna`** | - | #22 | #73 | #1 | Multi-turn chat (Turn 1 = fresh context) |
| `Desktop-Sol6.2-Max-FullAccess` | Desktop App (完全访问) | Turn 2 | **`gpt-5.6-luna`** | - | #33 | #52 | #1 | Multi-turn chat (Turn 1 = fresh context) |
| `Desktop-Sol6.2-Max-FullAccess` | Desktop App (完全访问) | Turn 3 | **`gpt-5.6-luna`** | - | #53 | #75 | #1 | Multi-turn chat (Turn 1 = fresh context) |
| `Desktop-Sol6.2-Max-FullAccess` | Desktop App (完全访问) | Turn 1+2+3 | **`gpt-5.6-luna`** | 96.61% | #35 | #65 | #1 | Multi-turn merged; all 3 turns = gpt-5.6-luna #1 |
