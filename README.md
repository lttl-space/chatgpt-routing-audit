# Same Astra selection, different answer fingerprints

[中文报告](README_ZH.md) · [Paired results](results/web-replay.csv) · [Numeric replies](results/web-numbers.json) · [Public discussion](SOURCES.md)

**Which model wrote the answer?** On 31 December 2026, I selected GPT-6.3 Astra High on two ChatGPT web accounts and gave both the same six number-selection prompts. I scored the numbers in the replies. Chat titles, progress messages and dashboard counts played no part.

| Account | Round 1 · three replies | Round 2 · three replies |
|---|---|---|
| Plus (B) | GPT-6.3 Astra | GPT-6.3 Astra |
| Pro 5× (A) | GPT-5.6 Luna | GPT-5.6 Luna |

Each cell shows the highest-ranked match in the [Dubias](https://github.com/Ikaleio/dubias) reference bank. **Only OpenAI can verify what actually served these requests.** The scores measure similarity within a fixed set of candidates. They cannot establish a routing probability, intent, billing, or a general difference between plans. There was one account per plan and only [two paired rounds](results/pairs.csv) (exploratory exact p = 0.5).

## Two records need extra care

* **Round 2, prompt 2.** The Plus capture and a saved conversation contain different number sequences for the same prompt. We cannot establish why. Substituting the conversation copy keeps Astra first and changes its three-reply score from 98.27% to 88.43%.
* **Round 2, prompt 3.** Plus showed a quota notice and its message carried `gpt-instant-fallback`. Its nearest match was still Astra. The corresponding Pro message carried `gpt-6.3-astra-wm` and `extended`, and matched Luna most closely. [Message fields](results/message-labels.csv) show which numeric replies could be matched to the saved conversations.

Drop both pairs and the remaining four individual comparisons all point in the same direction. Individual rankings are partial results that reuse the same observations. [Round 1 notes](results/web-round1.md) detail uncontrolled settings, including personalization. The [metadata comparison](results/exp_c_netcheck.md) covers different prompts and lacks a Plus request body.

## Cross-checks

* [API calibration](results/round1-report.md) matched the requested label in 12 of 12 three-reply groups and 35 of 36 individual rankings. [Six effort settings](results/exp_a_effort.csv) across Astra and Luna also matched by group. The API and web app can differ.
* In a [separate browser](results/exp_c_matrix.csv), Pro returned Luna-like results for Astra High, Astra Pro and Terra, while Sol High ranked Sol first. One Astra Pro reply showed about 288 seconds of thinking. [Further Sol tests](results/exp_c_sol_audit.csv) include a preference dialog and a multi-turn desktop chat, under different conditions.

## Replay locally

With Python 3.12 in a virtual environment, run the following from the repository root.

```sh
python -m pip install -r requirements.txt
python replay.py
```

The replay runs offline after installation. Compare `web-replay.csv` with [the saved rankings](results/web-replay.csv). The [input](results/web-numbers.json) contains twelve number sequences and one alternate capture. The script uses expected counts from [the prompts](plan.json). It verifies the [snapshot checksum](bank.txt) before scoring. The bundled `bank.bin` is the cache for [lmfpd-data 0.0.1798611345159](https://www.npmjs.com/package/lmfpd-data/v/0.0.1798611345159), distributed under its [MIT license](BANK-LICENSE.txt).

Other scripts are for new collection. API experiments incur charges. Keep private captures, headers, credentials and conversation URLs local.

## Questions for OpenAI
Does a manual Astra selection guarantee which model generates the main answer? If a fallback or experiment can change it, how can a subscriber see which model answered each turn, how the turn counted against their limit, and when normal service resumes?
