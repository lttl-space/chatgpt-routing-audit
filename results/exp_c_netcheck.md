# Experiment C · Request and conversation metadata

The two saved conversations cover different prompts. For account A (Pro 5×), the comparison includes the request and response for round 2, prompt 3. For account B (Plus), only the response for round 2, prompt 2 was available. Its number sequence differs from the one in the collection log. See the [message-level comparison](message-labels.csv).

The tables include selected fields for model labels, effort, routing, limits and status. Headers, cookies, credentials, identifiers and conversation text are excluded. A dash means the field was unavailable.

## Fields that differ or appear in only one capture

| Field | A (Pro 5×) | B (Plus) |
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

## Fields with matching values

| Field | Shared value |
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

Both responses carry the same Astra label and effort setting. The missing Plus request prevents a comparison of outgoing requests. The visible labels alone cannot identify which model generated the answer.
