# Experiment A · Does reasoning effort affect the closest match?

I sent the three prompts from round 2 of [the study plan](../plan.json) to Astra and Luna using the Responses API. Each model ran at low, medium and high reasoning effort. The requests used `store=False` with no tools. The run used 3,870 input tokens and 38,714 output tokens, including 7,629 reasoning tokens.

All 18 requests produced records. The API marked the first low-effort Luna reply as incomplete. The analysis retained that reply, and the table shows the status of each request in prompt order. The [individual records](exp_a_effort.csv) include token counts and status flags.

## Results

| Requested model | Effort | Closest match across three replies | Reference score | Astra rank | Luna rank | Reasoning tokens per reply | Replies with blank lines | Status |
|---|---|---|---|---:|---:|---|---|---|
| `gpt-6.3-astra` | `low` | **`gpt-6.3-astra`** | 99.182% | 1 | 51 | `10\|9\|10` | `0/3` | `completed\|completed\|completed` |
| `gpt-6.3-astra` | `medium` | **`gpt-6.3-astra`** | 99.161% | 1 | 39 | `11\|20\|21` | `0/3` | `completed\|completed\|completed` |
| `gpt-6.3-astra` | `high` | **`gpt-6.3-astra`** | 99.864% | 1 | 67 | `134\|74\|96` | `3/3` | `completed\|completed\|completed` |
| `gpt-5.6-luna` | `low` | **`gpt-5.6-luna`** | 100.000% | 26 | 1 | `83\|65\|105` | `0/3` | `incomplete\|completed\|completed` |
| `gpt-5.6-luna` | `medium` | **`gpt-5.6-luna`** | 99.991% | 32 | 1 | `195\|1019\|186` | `0/3` | `completed\|completed\|completed` |
| `gpt-5.6-luna` | `high` | **`gpt-5.6-luna`** | 99.997% | 41 | 1 | `1552\|1034\|3005` | `0/3` | `completed\|completed\|completed` |

The requested model ranked first in all six groups. At high effort, Astra ranked first for the Astra replies and Luna ranked 67th. The web app may use different settings, so this API check alone cannot explain the difference between the two web accounts.

Scored with lmfpd 0.4.0 and the [December 30 reference snapshot](../bank.txt).
