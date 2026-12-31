# Round 1 · Paired web results

On December 31, 2026, I used separate Chrome profiles for account A (Pro 5×) and account B (Plus). Both showed GPT-6.3 Astra High. I reused the English, French and Russian prompts from [API calibration](round1-report.md), alternating the order of the accounts across prompts (AB, BA, AB). I started a fresh chat for every reply and kept the first answer each time.

Temporary Chat did not display the full model name, so I used standard chats. Memory, custom instructions, plugins and browser extensions varied between profiles. A connection to the automation tool dropped after the first pair and later resumed. Its timestamps cannot be used to measure reasoning time. The API reference runs took place earlier with default reasoning settings.

| Sample | Closest match across three replies | Reference score | Astra rank | Luna rank |
|---|---|---:|---:|---:|
| A-1 Pro | GPT-5.6 Luna | 99.980% | 45 | 1 |
| B-1 Plus | GPT-6.3 Astra | 94.739% | 1 | 40 |
| API-12 requested GPT-6.3 Astra | GPT-6.3 Astra | 98.271% | 1 | 33 |
| API-10 requested GPT-5.6 Luna | GPT-5.6 Luna | 99.9998% | 42 | 1 |

## Sensitivity checks

The Pro replies contained 304, 299 and 330 integers. The Plus replies contained 304, 299 and 329. The scorer used 304, 299 and 329 integers for both accounts. Trimming the last Pro reply to 329 integers manually left the ranking unchanged. Dropping any one prompt also left each account's top match unchanged. The [subset rankings](web-round1.csv) reuse the same replies.

I used lmfpd 0.4.0 with the [pinned reference snapshot](../bank.txt). The scores describe similarity within the reference set. They cannot establish routing probabilities, intent or general model quality. A stronger follow-up would use fresh prompts on multiple days, hold personalization settings constant, blind the scoring and include tasks representative of typical use.
