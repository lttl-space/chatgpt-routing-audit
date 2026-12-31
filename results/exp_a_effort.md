# 实验 A：官方 API 推理档位敏感性校准报告

- 参考库快照：`2026-12-30T05:56:00.421Z`（SHA256 `e3c2ab652ebb4625...`），评分器 `lmfpd 0.4.0`
- 测试轮次：`plan.json` 第 `2` 轮，参数 `store=False`，无工具，`max_output_tokens=4096`
- 样本完成度：已完成 `18` / `18` 条（缺失 `0` 条）
- 累计 Token：输入 `3,870`，输出 `38,714`（其中 reasoning `7,629`）

## 三题合并主结果

| 请求型号 | 推理档位 | 三题合并首选 | 库内概率 | Astra 6.3 排名 | Luna 5.6 排名 | 推理 Tokens（各题） | 空行分块 | 状态 |
|---|---|---|---|---:|---:|---|---|---|
| `gpt-6.3-astra` | `low` | **`gpt-6.3-astra`** | 99.182% | 1 | 51 | `10\|9\|10` | `0/3` | `completed\|completed\|completed` |
| `gpt-6.3-astra` | `medium` | **`gpt-6.3-astra`** | 99.161% | 1 | 39 | `11\|20\|21` | `0/3` | `completed\|completed\|completed` |
| `gpt-6.3-astra` | `high` | **`gpt-6.3-astra`** | 99.864% | 1 | 67 | `134\|74\|96` | `3/3` | `completed\|completed\|completed` |
| `gpt-5.6-luna` | `low` | **`gpt-5.6-luna`** | 100.000% | 26 | 1 | `83\|65\|105` | `0/3` | `incomplete\|completed\|completed` |
| `gpt-5.6-luna` | `medium` | **`gpt-5.6-luna`** | 99.991% | 32 | 1 | `195\|1019\|186` | `0/3` | `completed\|completed\|completed` |
| `gpt-5.6-luna` | `high` | **`gpt-5.6-luna`** | 99.997% | 41 | 1 | `1552\|1034\|3005` | `0/3` | `completed\|completed\|completed` |

## 解读说明

- 本实验检验当仅改变官方 Responses API 的 `reasoning.effort` 档位时，`gpt-6.3-astra` 与 `gpt-5.6-luna` 的 Dubias 闭集指纹是否仍稳定归属各自型号。
- 本次 API 测试各档位的合并首选均与请求标签吻合。网页环境可能不同，不能据此排除其他因素。
- 完整逐题与合并明细见 `exp_a_effort.csv`（已脱敏，不含 API Key 与 `request_id`）。
