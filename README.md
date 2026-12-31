# Same Astra selection, different answer fingerprints

[Paired results](results/web-replay.csv) · [Numeric replies](results/web-numbers.json) · [Public discussion](SOURCES.md)

I selected GPT-6.3 Astra High on two ChatGPT web accounts and gave them the same six prompts on December 31, 2026. Each prompt asked for a sequence of numbers. I compared those numbers with [Dubias](https://github.com/Ikaleio/dubias) reference samples, scoring three replies at a time. The analysis used only the answers themselves. It excluded chat titles, progress updates and usage statistics.

![The closest match in both rounds was GPT-6.3 Astra on Plus and GPT-5.6 Luna on Pro 5×.](assets/paired.png)

## What the results show

The Plus replies most closely matched Astra in both rounds. The Pro 5× replies most closely matched Luna in both rounds, despite the same selection in the model picker.

**A fingerprint measures similarity.** It cannot tell us which model handled a request or how that request counted against a usage limit. With one account per plan and [two paired rounds](results/pairs.csv) (exploratory exact p = 0.5), the study cannot separate account effects from plan effects or estimate how often other users would see this pattern.

## Two records need extra care

* **Round 2, prompt 2.** The Plus capture and a saved conversation contain different number sequences for the same prompt. I could not determine why. Substituting the conversation copy keeps Astra first and changes its three-reply score from 98.27% to 88.43%.
* **Round 2, prompt 3.** Plus showed a quota notice and its message carried `gpt-instant-fallback`. Its nearest match was still Astra. The corresponding Pro message carried `gpt-6.3-astra-wm` and `extended`, and matched Luna most closely. [Message fields](results/message-labels.csv) show which numeric replies could be matched to the saved conversations.

The other four pairs show the same split when scored individually. Individual rankings are partial results that reuse the same observations. [Round 1 notes](results/web-round1.md) detail uncontrolled settings, including personalization. The [metadata comparison](results/exp_c_netcheck.md) covers different prompts and lacks a Plus request body.

## Cross-checks

* [API calibration](results/round1-report.md) matched the requested label in 12 of 12 three-reply groups and 35 of 36 individual rankings. Both models matched their requested labels at [three reasoning effort settings](results/exp_a_effort.md). One Luna reply was marked incomplete. The API and web app can differ.
* In a [separate browser](results/exp_c_matrix.md), Pro returned Luna-like results for Astra High, Astra Pro and Terra, while Sol High ranked Sol first. One Astra Pro reply showed about 288 seconds of thinking. [Further Sol tests](results/exp_c_sol_audit.md) include a preference dialog and a multi-turn desktop chat, under different conditions.

## Replay locally

With Python 3.12 in a virtual environment, run the following from the repository root.

```sh
python -m pip install -r requirements.txt
python replay.py
```

The replay runs offline after installation. Compare `web-replay.csv` with [the saved rankings](results/web-replay.csv). The [input](results/web-numbers.json) contains twelve number sequences and one alternate capture. The script uses expected counts from [the prompts](plan.json). It verifies the [snapshot checksum](bank.txt) before scoring. The bundled `bank.bin` is the cache for [lmfpd-data 0.0.1798611345159](https://www.npmjs.com/package/lmfpd-data/v/0.0.1798611345159), distributed under its [MIT license](BANK-LICENSE.txt).

Other scripts are for new collection. API experiments incur charges. Keep private captures, headers, credentials and conversation URLs local.

## Questions for OpenAI

When a subscriber selects Astra manually, under what circumstances can a different model generate the answer? How can subscribers check which model handled a specific reply, how much of their allowance it used and when a fallback ended?
