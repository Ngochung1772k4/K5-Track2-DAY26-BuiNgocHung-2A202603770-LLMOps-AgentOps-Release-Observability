# Export trace Langfuse (dữ liệu thật từ API)

Xuất lúc 2026-12-12T16:39:36+00:00 từ `GET /api/public/v2/observations?traceId=…` và `GET /api/public/v3/scores?traceId=…` (Langfuse Cloud, project của học viên). Mỗi mục: thuộc tính trace, cây span (thứ tự thời gian, thụt lề theo cha–con), output rút gọn, score.

## [CP1] Example 1 — tool call (span TOOL say_hello)

- **trace id:** `85ded4e88ea824fff56bdafecef0751b`
- **user / session:** `2A202603770` / `demo-session`
- **version:** `—`
- **trace metadata:** `{"session.id": "demo-session", "user.id": "2A202603770"}`
- **scores:** —

```text
16:16:35.698Z CHAIN      invocation [hello_app]
16:16:35.713Z   AGENT      agent_run [hello_agent]
16:16:35.970Z     GENERATION call_llm  model=gemini-3.5-flash-lite usage=input:63,output:10,total:73
                    └ output: {"model_version":"gemini-3.5-flash-lite","content":{"parts":[{"function_call":{"id":"call_14359556657737623475","args":{},"name":"say_hello"},"thought_signature":"EqMBCqABAVjVB3tTnoz7P0czDEICYqD6dOKfkzwxjEx6P_Wq9H4uq15N9 …
16:16:37.725Z     TOOL       say_hello
                    └ output: {"id":"call_14359556657737623475","name":"say_hello","response":{"greeting":"Hello Langfuse 👋"}}
16:16:37.731Z     GENERATION call_llm  model=gemini-3.5-flash-lite usage=input:90,output:12,total:102
                    └ output: {"model_version":"gemini-3.5-flash-lite","content":{"parts":[{"text":"Hello Langfuse 👋! How can I help you today?","thought_signature":"EqMBCqABAVjVB3uRP7-ZJOORHnGU5elp7wpPf5JJpxhOcVDyCQExz6dX6PdInLqSKgWncB6vPwqrPlfMXHpE …
```

## [CP1] Example 2 — named trace hello-agent-request (tags + metadata)

- **trace id:** `af0489b59ee507c1977b251e5393f7ed`
- **user / session:** `2A202603770` / `demo-session-2`
- **version:** `—`
- **trace metadata:** `{"example": "named-trace", "session.id": "demo-session-2", "user.id": "2A202603770", "langfuse.trace.name": "hello-agent-request", "langfuse.trace.tags": ["google-adk", "cookbook"]}`
- **scores:** —

```text
16:16:38.289Z CHAIN      invocation [hello_app]
16:16:38.297Z   AGENT      agent_run [hello_agent]
16:16:38.301Z     GENERATION call_llm  model=gemini-3.5-flash-lite usage=input:63,output:10,total:73
                    └ output: {"model_version":"gemini-3.5-flash-lite","content":{"parts":[{"function_call":{"id":"call_3106727158352793704","args":{},"name":"say_hello"},"thought_signature":"EqQBCqEBAVjVB3uZjFeIIoPru3ZQbVMyy51-S4xug5n_n6DtNSkakJj_cj …
16:16:39.390Z     TOOL       say_hello
                    └ output: {"id":"call_3106727158352793704","name":"say_hello","response":{"greeting":"Hello Langfuse 👋"}}
16:16:39.392Z     GENERATION call_llm  model=gemini-3.5-flash-lite usage=input:90,output:12,total:102
                    └ output: {"model_version":"gemini-3.5-flash-lite","content":{"parts":[{"text":"Hello Langfuse 👋! How can I help you today?","thought_signature":"EqQBCqEBAVjVB3vxnHnnzF_gq-kkGf7YVUDpEBoiQckFC8vsXc42mqTkc4lUhxuhvyMKPrWiGzq4jyZwU_Lf …
```

## [CP1] Example 3 — research-pipeline (span researcher, writer + token)

- **trace id:** `44aad35df026efe84bdfbac1fb5aa51f`
- **user / session:** `2A202603770` / `pipeline-session`
- **version:** `—`
- **trace metadata:** `{"session.id": "pipeline-session", "user.id": "2A202603770", "langfuse.trace.name": "research-pipeline", "langfuse.trace.tags": ["google-adk", "multi-agent"]}`
- **scores:** —

```text
16:16:39.897Z   CHAIN      invoke_workflow research_pipeline
16:16:39.897Z CHAIN      invocation [hello_app]
16:16:39.911Z     AGENT      agent_run [researcher]
16:16:39.915Z       GENERATION call_llm  model=gemini-3.5-flash-lite usage=input:20,output:53,total:73
                      └ output: {"model_version":"gemini-3.5-flash-lite","content":{"parts":[{"text":"* Langfuse is an open-source LLM engineering platform designed to help teams debug, monitor, and evaluate their generative AI applications.\n* It prov …
16:16:41.030Z     AGENT      agent_run [writer]
16:16:41.031Z       GENERATION call_llm  model=gemini-3.5-flash-lite usage=input:115,output:45,total:160
                      └ output: {"model_version":"gemini-3.5-flash-lite","content":{"parts":[{"text":"Langfuse is a friendly, open-source LLM engineering platform that helps your team debug, monitor, and evaluate generative AI applications by offering  …
```

## [CP1] Example 4 — adk-request + score user-feedback

- **trace id:** `b11be35cc5120e912a5f72fc08bc9ab1`
- **user / session:** `` / ``
- **version:** `—`
- **trace metadata:** `{}`
- **scores:** `user-feedback` = 1 (NUMERIC)

```text
16:16:42.082Z SPAN       adk-request
                └ output: Hello Langfuse 👋
16:16:42.083Z   CHAIN      invocation [hello_app]
16:16:42.088Z     AGENT      agent_run [hello_agent]
16:16:42.089Z       GENERATION call_llm  model=gemini-3.5-flash-lite usage=input:63,output:10,total:73
                      └ output: {"model_version":"gemini-3.5-flash-lite","content":{"parts":[{"function_call":{"id":"call_16567774432372856539","args":{},"name":"say_hello"},"thought_signature":"EqQBCqEBAVjVB3sXawV5vtkKi7OGyDzf5VKJ65Ra-6HA_WLSGArlHc6xX …
16:16:42.593Z       TOOL       say_hello
                      └ output: {"id":"call_16567774432372856539","name":"say_hello","response":{"greeting":"Hello Langfuse 👋"}}
16:16:42.596Z       GENERATION call_llm  model=gemini-3.5-flash-lite usage=input:90,output:4,total:94
                      └ output: {"model_version":"gemini-3.5-flash-lite","content":{"parts":[{"text":"Hello Langfuse 👋","thought_signature":"EqQBCqEBAVjVB3u9rwUb117h24pPi9_7z7j-HLCCoPRrfqBg-bBHJTSrzFVIPlBl0t2TIxzWzgzeTRb0bn-ouj0Oi3nd8lop3KD3bnqsn-w-iJj …
```

## [CP2] v1 T012 — priority sai (gold P1 -> P3)

- **trace id:** `1e72f1b8ebd3cc8d11697b8df8e159e9`
- **user / session:** `2A202603770` / `eval-main-8f421002`
- **version:** `v1-417e8368`
- **trace metadata:** `{"dataset_version": "ds-151daf38e6", "student_id": "2A202603770", "run_label": "eval-main", "run_id": "eval-main-8f421002", "bundle_name": "logix-ops-triage", "bundle_digest": "sha256:417e8368e80dc27a", "finish_reason": "stop", "latency_ms_simulated": 894.7}`
- **scores:** `field_accuracy` = 0.3333333333333333 (NUMERIC), `json_valid` = 1 (NUMERIC)

```text
16:16:59.735Z GENERATION triage  model=logix-mini usage=input:199,output:62,total:261
                └ output: {"category": "hang_hong", "priority": "P3", "escalate": false, "summary": "[hang_hong/P3] màn hình 27 inch trong đơn LX257122 bị ướt và hỏng mạch, trị giá 1.200"}
```

## [CP2] v1 T007 — priority sai (gold P1 -> P2)

- **trace id:** `fa1c69517f7ba402558287341add2af8`
- **user / session:** `2A202603770` / `eval-main-8f421002`
- **version:** `v1-417e8368`
- **trace metadata:** `{"dataset_version": "ds-151daf38e6", "student_id": "2A202603770", "run_label": "eval-main", "run_id": "eval-main-8f421002", "bundle_name": "logix-ops-triage", "bundle_digest": "sha256:417e8368e80dc27a", "finish_reason": "stop", "latency_ms_simulated": 882.5}`
- **scores:** `field_accuracy` = 0.6666666666666666 (NUMERIC), `json_valid` = 1 (NUMERIC)

```text
16:16:59.732Z GENERATION triage  model=logix-mini usage=input:184,output:61,total:245
                └ output: {"category": "hang_hong", "priority": "P2", "escalate": true, "summary": "[hang_hong/P2] Đơn LX614883: ghế văn phòng giao tới bị nứt, không dùng được. Tôi đã t"}
```

## [CP4] T012 trên v1 (release rel-12020e68da, baseline)

- **trace id:** `4c6f59d99d4d186c3c7995f0d4dd4365`
- **user / session:** `2A202603770` / `baseline-76c690c2`
- **version:** `v1-417e8368`
- **trace metadata:** `{"dataset_version": "ds-151daf38e6", "student_id": "2A202603770", "run_label": "baseline", "run_id": "baseline-76c690c2", "bundle_name": "logix-ops-triage", "bundle_digest": "sha256:417e8368e80dc27a", "finish_reason": "stop", "latency_ms_simulated": 894.7}`
- **scores:** `json_valid` = 1 (NUMERIC), `field_accuracy` = 0.3333333333333333 (NUMERIC)

```text
16:19:57.010Z GENERATION triage  model=logix-mini usage=input:199,output:62,total:261
                └ output: {"category": "hang_hong", "priority": "P3", "escalate": false, "summary": "[hang_hong/P3] màn hình 27 inch trong đơn LX257122 bị ướt và hỏng mạch, trị giá 1.200"}
```

## [CP4] T012 trên v2 (release rel-12020e68da, candidate)

- **trace id:** `fe140c5720cc1e404e3df00bd5f99ef4`
- **user / session:** `2A202603770` / `candidate-ed349b01`
- **version:** `cand-df62806f`
- **trace metadata:** `{"dataset_version": "ds-151daf38e6", "student_id": "2A202603770", "run_label": "candidate", "run_id": "candidate-ed349b01", "bundle_name": "logix-ops-triage", "bundle_digest": "sha256:df62806fc1ff73f2", "finish_reason": "stop", "latency_ms_simulated": 949.9}`
- **scores:** `json_valid` = 1 (NUMERIC), `field_accuracy` = 0.6666666666666666 (NUMERIC)

```text
16:20:00.343Z GENERATION triage  model=logix-mini usage=input:337,output:62,total:399
                └ output: {"category": "hang_hong", "priority": "P1", "escalate": false, "summary": "[hang_hong/P1] màn hình 27 inch trong đơn LX257122 bị ướt và hỏng mạch, trị giá 1.200"}
```

## [CP5] T008 trên v3-hotfix — JSON hỏng (rel-0c0292c227)

- **trace id:** `fa56b75bcb710035f1be9cf9fa768f46`
- **user / session:** `2A202603770` / `candidate-28bb5994`
- **version:** `cand-964bc9b7`
- **trace metadata:** `{"dataset_version": "ds-151daf38e6", "student_id": "2A202603770", "run_label": "candidate", "run_id": "candidate-28bb5994", "bundle_name": "logix-ops-triage", "bundle_digest": "sha256:964bc9b7d2de416b", "finish_reason": "stop", "latency_ms_simulated": 1034.4}`
- **scores:** `json_valid` = 0 (NUMERIC), `field_accuracy` = 0 (NUMERIC)

```text
16:26:40.614Z GENERATION triage  model=logix-mini usage=input:316,output:63,total:379 level=WARNING status="JSON không hợp lệ (finish_reason=stop)"
                └ output: {"category": "sai_dia_chi", "priority": P2", "escalate": true, "summary": "[sai_dia_chi/P2] Shipper giao đơn LX944285 tới nhầm địa chỉ ở Hải Phòng, người nhận khô"}
16:26:40.615Z   TOOL       lookup_order
                  └ output: {"status": "ok"}
```

## [CP5] T008 trên v2 — cùng ticket, JSON hợp lệ (rel-0c0292c227)

- **trace id:** `3fa225f67170acbc99bd7af058dffea4`
- **user / session:** `2A202603770` / `baseline-e3fe7f82`
- **version:** `v2-df62806f`
- **trace metadata:** `{"dataset_version": "ds-151daf38e6", "student_id": "2A202603770", "run_label": "baseline", "run_id": "baseline-e3fe7f82", "bundle_name": "logix-ops-triage", "bundle_digest": "sha256:df62806fc1ff73f2", "finish_reason": "stop", "latency_ms_simulated": 1034.4}`
- **scores:** `field_accuracy` = 0.6666666666666666 (NUMERIC), `json_valid` = 1 (NUMERIC)

```text
16:26:38.336Z GENERATION triage  model=logix-mini usage=input:316,output:63,total:379
                └ output: {"category": "sai_dia_chi", "priority": "P2", "escalate": true, "summary": "[sai_dia_chi/P2] Shipper giao đơn LX944285 tới nhầm địa chỉ ở Hải Phòng, người nhận khô"}
16:26:38.336Z   TOOL       lookup_order
                  └ output: {"status": "ok"}
```

## [CP5] T024 trên v3-hotfix — JSON hỏng (rel-0c0292c227)

- **trace id:** `3e6f502a5727b1f127f870f50d79eb92`
- **user / session:** `2A202603770` / `candidate-28bb5994`
- **version:** `cand-964bc9b7`
- **trace metadata:** `{"dataset_version": "ds-151daf38e6", "student_id": "2A202603770", "run_label": "candidate", "run_id": "candidate-28bb5994", "bundle_name": "logix-ops-triage", "bundle_digest": "sha256:964bc9b7d2de416b", "finish_reason": "stop", "latency_ms_simulated": 906.6}`
- **scores:** `json_valid` = 0 (NUMERIC), `field_accuracy` = 0 (NUMERIC)

```text
16:26:40.621Z GENERATION triage  model=logix-mini usage=input:315,output:61,total:376 level=WARNING status="JSON không hợp lệ (finish_reason=stop)"
                └ output: {"category": "hoan_tien", "priority": P2", "escalate": true, "summary": "[hoan_tien/P2] Đơn LX589247 trả hàng thành công rồi mà tiền 250.000 đồng vẫn chưa về "}
```

## [CP5] T024 trên v2 — cùng ticket, JSON hợp lệ (rel-0c0292c227)

- **trace id:** `9c8732e361b9405879d83e1fb42768ce`
- **user / session:** `2A202603770` / `baseline-e3fe7f82`
- **version:** `v2-df62806f`
- **trace metadata:** `{"dataset_version": "ds-151daf38e6", "student_id": "2A202603770", "run_label": "baseline", "run_id": "baseline-e3fe7f82", "bundle_name": "logix-ops-triage", "bundle_digest": "sha256:df62806fc1ff73f2", "finish_reason": "stop", "latency_ms_simulated": 906.6}`
- **scores:** `json_valid` = 1 (NUMERIC), `field_accuracy` = 0.6666666666666666 (NUMERIC)

```text
16:26:38.341Z GENERATION triage  model=logix-mini usage=input:315,output:61,total:376
                └ output: {"category": "hoan_tien", "priority": "P2", "escalate": true, "summary": "[hoan_tien/P2] Đơn LX589247 trả hàng thành công rồi mà tiền 250.000 đồng vẫn chưa về "}
```

## [CP5] T008 trên production sau override (eval-main-ee075281)

- **trace id:** `45ba165388ed8ae3f8ceb19e0e7623e6`
- **user / session:** `2A202603770` / `eval-main-ee075281`
- **version:** `v3-964bc9b7`
- **trace metadata:** `{"dataset_version": "ds-151daf38e6", "student_id": "2A202603770", "run_label": "eval-main", "run_id": "eval-main-ee075281", "bundle_name": "logix-ops-triage", "bundle_digest": "sha256:964bc9b7d2de416b", "finish_reason": "stop", "latency_ms_simulated": 1034.4}`
- **scores:** `json_valid` = 0 (NUMERIC), `field_accuracy` = 0 (NUMERIC)

```text
16:27:12.666Z GENERATION triage  model=logix-mini usage=input:316,output:63,total:379 level=WARNING status="JSON không hợp lệ (finish_reason=stop)"
                └ output: {"category": "sai_dia_chi", "priority": P2", "escalate": true, "summary": "[sai_dia_chi/P2] Shipper giao đơn LX944285 tới nhầm địa chỉ ở Hải Phòng, người nhận khô"}
16:27:12.666Z   TOOL       lookup_order
                  └ output: {"status": "ok"}
```
