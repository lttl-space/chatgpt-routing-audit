# 同选 Astra，谁写了正文？

[English](README.md) · [逐题排名](results/web-replay.csv) · [数字序列](results/web-numbers.json) · [公开讨论与原帖](SOURCES.md)

2026 年 12 月 31 日，我在两个 ChatGPT 网页账号上都选了 GPT-6.3 Astra 高。每轮给两个账号相同的三道数字选择题，共两轮。我只拿**回答正文里的数字**做指纹比对。标题、进度提示、用量面板都没有参与评分。

![两个账号各测两轮，Plus 两轮首选 Astra，Pro 5× 两轮首选 Luna](assets/paired-zh.png)

| 账号 | 第一轮三题合并首选 | 第二轮三题合并首选 |
|---|---|---|
| Plus（B） | GPT-6.3 Astra，94.74% | GPT-6.3 Astra，98.27% |
| Pro 5×（A） | GPT-5.6 Luna，99.98% | GPT-5.6 Luna，99.52% |

百分比是 [Dubias](https://github.com/Ikaleio/dubias) 在固定参考库内的分值。它能回答这组数字更像哪个候选模型，无法证明后台调用了哪个模型，更无法推断计费、动机或其他用户的情况。每个套餐只有一个账号，[两轮配对的探索性检验](results/pairs.csv) p = 0.5。账号差异和套餐差异也无法分开。

## 两条需要单独说明的记录

- **第二轮第 2 题**，Plus 采集稿和保存的会话使用同一道题，但两份数字序列不同，原因未明。用会话版本替换后，这轮合并首选仍为 Astra，分值从 98.27% 变为 88.43%。两个版本均保留，复算表以 alternate 标识会话版本。
- **第二轮第 3 题**，Plus 出现额度提示，消息标为 `gpt-instant-fallback`，单题排名仍以 Astra 为首。相同题目的 Pro 消息标为 `gpt-6.3-astra-wm` 和 `extended`，单题首选却是 Luna。可对照[逐条会话标签](results/message-labels.csv)。

剔除这两组，余下四组的单题排名仍全部是 Plus 最像 Astra、Pro 最像 Luna。单题只有初步排名，与合并结果共用样本。[首轮记录](results/web-round1.md)说明了个性化等未统一的条件。[会话字段比较](results/exp_c_netcheck.md)比的是不同题，且缺少 Plus 请求体，不能据此声称两边全部元数据一致。

## 其他对照

- [官方 API 校准](results/round1-report.md)中，三题合并首选与请求标签相符的有 12/12 组，单题为 35/36。[Astra、Luna 各三档推理强度](results/exp_a_effort.md)共 6 组，合并首选均吻合。网页端可能存在额外变量。
- [换浏览器复测 Pro](results/exp_c_matrix.csv)时，Astra 高、Astra Pro 和 Terra 的三题合并首选均为 Luna。Astra Pro 有一题显示思考约 288 秒。同账号切至 Sol 高，合并首选就是 Sol。
- [Sol 补充测试](results/exp_c_sol_audit.md)里，网页偏好弹窗中的两条回答分别最像 Luna 和 Sol。桌面端的三次回答来自同一段多轮对话，不能直接归因于客户端。

## 离线复算

建议在 Python 3.12 虚拟环境中，从仓库根目录执行以下命令。

```sh
python -m pip install -r requirements.txt
python replay.py
```

安装依赖后，复算无需联网或 API 密钥。将根目录生成的 `web-replay.csv` 与[存档](results/web-replay.csv)对照。脚本读取[题目](plan.json)和 12 条数字序列及 1 条备选记录，先校验[参考库摘要](bank.txt)。随附参考库来自 [lmfpd-data 0.0.1798611345159](https://www.npmjs.com/package/lmfpd-data/v/0.0.1798611345159)，见 [MIT 许可](BANK-LICENSE.txt)。

其他采集脚本可用于新实验，调用 API 会产生费用。请勿上传私有目录、会话链接、凭据、原始网络记录或未经检查的截图。

## 想请 OpenAI 回答

手选 Astra 后，哪种情况会由别的模型生成正文？如果发生回退或实验分流，用户在哪能逐条查到实际模型、额度扣法和恢复时间？
