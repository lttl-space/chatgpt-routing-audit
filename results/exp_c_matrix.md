# Experiment C · Comparing model settings on one account

I tested account A (Pro 5×) in a clean browser with tools disabled. No banners appeared. I used the three prompts from round 21 of [the study plan](../plan.json), outside the range reserved for the paired test. With Astra High selected, the recorded default model label was `gpt-6.3-astra-wm`.

## Results

| Setting | Round | Closest match across three replies | Reference score | Astra rank | Luna rank | Replies with blank lines | Timing observations | Model labels in DevTools |
|---|---:|---|---:|---:|---:|---|---|---|
| `A-Pro-Astra6.3-High-CleanBrowser` | 21 | **`gpt-5.6-luna`** | 99.882% | 36 | 1 | `0/3` | `none\|none\|none` | `init:gpt-6.3-astra-wm\|init:gpt-6.3-astra-wm\|init:gpt-6.3-astra-wm` |
| `A-Pro-GPT6.1-Terra-CleanBrowser` | 21 | **`gpt-5.6-luna`** | 99.917% | 44 | 1 | `0/3` | `none\|none\|none` | `init:gpt-6.1-terra-wm\|init:gpt-6.1-terra-wm\|init:gpt-6.1-terra-wm` |
| `A-Pro-GPT6.2-Sol-CleanBrowser` | 21 | **`gpt-6.2-sol`** | 93.765% | 2 | 41 | `0/3` | `UI:none / wall:~33s\|UI:none / wall:~35s\|UI:none / wall:~31s` | `init:gpt-6-2-thinking-wm\|init:gpt-6-2-thinking-wm\|init:gpt-6-2-thinking-wm` |
| `A-Pro-Astra6.3-Pro-CleanBrowser` | 21 | **`gpt-5.6-luna`** | 93.135% | 54 | 1 | `0/3` | `UI:none / wall:~53s\|UI:none / wall:~70s\|UI:none / wall:~305s (thought ~288s)` | `init:gpt-6.3-astra-wm\|init:gpt-6.3-astra-wm\|init:gpt-6.3-astra-wm` |

Luna ranked first for Astra High, Astra Pro and Terra. Sol ranked first for Sol High. One Astra Pro reply showed about 288 seconds of thinking and took about 305 seconds in total.

Each setting contributed one group of three replies. That leaves too little information to attribute the differences to a client, network, account or routing policy. See the [individual rankings](exp_c_matrix.csv) and [reference snapshot](../bank.txt) used with lmfpd 0.4.0.
