# 实验 C：DevTools 请求与会话 元数据脱敏对比

- A（Pro 5×）数据源：`A_req.json, A_resp.txt`
- B（Plus）数据源：`B_resp.txt`
- 脱敏说明：仅提取模型/档位/路由/限额/状态白名单字段，已自动丢弃全部 Headers、Cookies、Token、会话/消息/用户 ID 及对话正文。

## 1. A 与 B 存在差异的字段

| 字段路径 | A（Pro 5×） | B（Plus） |
|---|---|---|
| `req.conversation_origin` | `"tpp"` | `-` |
| `req.is_do_not_remember` | `false` | `-` |
| `req.messages[].status` | `"finished_successfully"` | `-` |
| `req.model` | `"gpt-6.3-astra-wm"` | `-` |
| `req.model_selection.group_id` | `"6.3 Astra"` | `-` |
| `req.model_selection.model` | `"gpt-6.3-astra-wm"` | `-` |
| `req.model_selection.picker` | `"merged"` | `-` |
| `req.model_selection.service_tier` | `"standard"` | `-` |
| `req.model_selection.thinking_effort` | `"extended"` | `-` |
| `req.service_tier` | `"standard"` | `-` |
| `req.thinking_effort` | `"extended"` | `-` |
| `resp.messages[].metadata.finished_duration_sec` | `29` | `-` |
| `resp.messages[].metadata.reasoning_recap_type` | `"collapse"` | `-` |
| `resp.messages[].metadata.reasoning_status` | `"is_reasoning", "reasoning_ended"` | `"is_reasoning"` |

## 2. A 与 B 完全一致的字段

| 字段路径 | 共同取值 |
|---|---|
| `resp.async_status` | `null` |
| `resp.conversation_origin` | `"tpp"` |
| `resp.default_model_slug` | `"gpt-6.3-astra-wm"` |
| `resp.gizmo_id` | `null` |
| `resp.gizmo_type` | `null` |
| `resp.is_do_not_remember` | `false` |
| `resp.is_temporary_chat` | `false` |
| `resp.memory_scope` | `"global_enabled"` |
| `resp.messages[].metadata.cot_version` | `"v5"` |
| `resp.messages[].metadata.model_slug` | `"gpt-6.3-astra-wm"` |
| `resp.messages[].metadata.thinking_effort` | `"extended"` |
| `resp.messages[].status` | `"finished_successfully"` |

缺失字段不代表两边取值不同。会话标签只能说明客户端可见的记录，不能确定实际执行模型。 本表比较的是不同题的会话字段。B 没有请求体，且其数字与采集稿不一致。详见 [逐条复核](message-labels.csv)。
