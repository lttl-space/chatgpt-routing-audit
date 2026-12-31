# Round 1 · API calibration

On December 31, 2026, I sent the same three prompts to 12 models through the OpenAI API. I used default reasoning settings, disabled tools and capped output at 4,096 tokens per request. All 36 requests completed, using 7,863 input tokens and 50,608 output tokens. The log from the resumed session covers the last 19 requests.

I scored the replies with lmfpd 0.4.0 and the [reference snapshot](../bank.txt) dated 2026-12-30T05:56:00.421Z. I compared each prediction with the requested model label, grouping dated versions with their base model. I had no independent way to verify the model weights used by the server.

## Results

The requested model ranked first for all 12 groups of three replies. It also ranked first in 35 of 36 individual replies and all 36 two-reply combinations. These checks reuse the same replies, so the counts cannot be pooled as independent trials.

The one miss was the first GPT-5.4 reply. The classifier ranked `deepseek-v4.1-flash-1017` first and GPT-5.4 seventh. GPT-5.4 ranked first in the other six subsets, with a score of 99.39% for the full group. See [all subset rankings](round1-subsets.csv).

This calibration is too small to estimate per-model error rates. It cannot establish how the web app routed a specific request.

| Requested model | Closest match across three replies | Runner-up | Reference score |
|---|---|---|---|
| gpt-6.3-astra | gpt-6.3-astra | gpt-6-astra/6.1-sol | 98.271% |
| gpt-5.4 | gpt-5.4 | kimi-k3.1-pro | 99.391% |
| gpt-6.1-terra | gpt-6.1-terra | gpt-6-sol | 99.921% |
| gpt-6.2-sol | gpt-6.2-sol | gpt-6.2-astra | 99.870% |
| gpt-6-luna | gpt-6-luna | gpt-5.6-luna | 99.997% |
| gpt-5.6-luna | gpt-5.6-luna | gpt-6-luna | 100.000% |
| gpt-4o | gpt-4o | gpt-6.2-sol | 99.960% |
| gpt-5.5 | gpt-5.5 | gpt-5.6-sol | 99.950% |
| gpt-6-sol | gpt-6-sol | gpt-5.5 | 99.931% |
| gpt-5.6-terra | gpt-5.6-terra | gpt-6.1-terra | 99.999% |
| gpt-5.6-sol | gpt-5.6-sol | gpt-5.5 | 99.222% |
| gpt-6.2-astra | gpt-6.2-astra | gpt-6.3-astra | 99.689% |
