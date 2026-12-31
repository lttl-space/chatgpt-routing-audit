# Experiment C · GPT-6.2 Sol on the web and desktop

I retested Sol on account A (Pro 5×). The first web prompt at High effort produced two answers in a preference dialog. Skipping the choice kept the first answer. The table shows both alternatives and how each affected the three-reply ranking.

The web tests at Max used fresh chats. The desktop test used a single conversation across three turns with Full Access enabled. See [the individual records](exp_c_sol_audit.csv) and [the reference snapshot](../bank.txt) used with lmfpd 0.4.0.

| Setting | Client | Prompt or turn | Closest match | Reference score | Sol rank | Astra rank | Luna rank | Notes |
|---|---|---|---|---:|---:|---:|---:|---|
| `Web-Sol6.2-High-Retest-R22` | Web (Clean Browser) | 1 (A/B Opt 1 - kept on Skip) | **`gpt-5.6-luna`** | - | #25 | #42 | #1 | OpenAI A/B comparison modal Option 1 |
| `Web-Sol6.2-High-Retest-R22` | Web (Clean Browser) | 1 (A/B Opt 2 - alternate) | **`gpt-6.2-sol`** | - | #1 | #2 | #30 | OpenAI A/B comparison modal Option 2 |
| `Web-Sol6.2-High-Retest-R22` | Web (Clean Browser) | 2 | **`gpt-6.2-sol`** | - | #1 | #3 | #58 | Normal single reply |
| `Web-Sol6.2-High-Retest-R22` | Web (Clean Browser) | 3 | **`gpt-6.3-astra`** | - | #3 | #1 | #66 | Normal single reply |
| `Web-Sol6.2-High-Retest-R22` | Web (Clean Browser) | 1(Opt1)+2+3 | **`gpt-6.3-astra`** | 48.25% | #2 | #1 | #16 | Merged with A/B Opt 1 |
| `Web-Sol6.2-High-Retest-R22` | Web (Clean Browser) | 1(Opt2)+2+3 | **`gpt-6.3-astra`** | 71.98% | #2 | #1 | #61 | Merged with A/B Opt 2 |
| `Web-Sol6.2-Max-R22` | Web (Clean Browser) | 1 | **`gpt-6.2-sol`** | - | #1 | #2 | #67 | Fresh chat with 6.2 Sol Max selected |
| `Web-Sol6.2-Max-R22` | Web (Clean Browser) | 2 | **`gpt-6.2-sol`** | - | #1 | #2 | #85 | Fresh chat with 6.2 Sol Max selected |
| `Web-Sol6.2-Max-R22` | Web (Clean Browser) | 3 | **`gpt-6.3-astra`** | - | #2 | #1 | #87 | Fresh chat with 6.2 Sol Max selected |
| `Web-Sol6.2-Max-R22` | Web (Clean Browser) | 1+2+3 | **`gpt-6.2-sol`** | 76.20% | #1 | #2 | #85 | Merged R22 6.2 Sol Max |
| `Desktop-Sol6.2-Max-FullAccess` | Desktop App (Full Access) | Turn 1 | **`gpt-5.6-luna`** | - | #22 | #73 | #1 | Multi-turn chat (Turn 1 = fresh context) |
| `Desktop-Sol6.2-Max-FullAccess` | Desktop App (Full Access) | Turn 2 | **`gpt-5.6-luna`** | - | #33 | #52 | #1 | Multi-turn chat (Turn 1 = fresh context) |
| `Desktop-Sol6.2-Max-FullAccess` | Desktop App (Full Access) | Turn 3 | **`gpt-5.6-luna`** | - | #53 | #75 | #1 | Multi-turn chat (Turn 1 = fresh context) |
| `Desktop-Sol6.2-Max-FullAccess` | Desktop App (Full Access) | Turn 1+2+3 | **`gpt-5.6-luna`** | 96.61% | #35 | #65 | #1 | Multi-turn merged; all 3 turns = gpt-5.6-luna #1 |

The two answers in the preference dialog ranked Luna and Sol first, respectively. At Max, the three web replies together ranked Sol first. The desktop replies ranked Luna first. Because the conversation histories differed, this comparison cannot isolate the effect of the client.
