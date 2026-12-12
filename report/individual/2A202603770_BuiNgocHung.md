# Báo cáo cá nhân · Day26 Release gate — BuiNgocHung-2A202603770

> Mọi số liệu dưới đây lấy từ report JSON trong `submission/reports/`, `release/registry.json`, `release/audit_log.jsonl` và trace Langfuse của chính lần chạy với MSSV `2A202603770`. Không có key trong báo cáo/ảnh.
>
> **Bằng chứng trace:** mọi trace id dẫn trong báo cáo (CP1, CP2, CP4, CP5) đều có bản xuất cây span + version + metadata + score lấy trực tiếp từ Langfuse API tại [`submission/evidence/langfuse-traces-export.md`](../../submission/evidence/langfuse-traces-export.md); ảnh chụp giao diện Langfuse (`cp1-*.png`, `cp2-*.png`, `cp4-trace-v1.png`, `cp4-trace-v2.png`, `cp5-trace-*.png`) nằm cùng thư mục. Ảnh PR/Actions: `cp4-pr-green*.png`, `cp5-pr-red*.png`.

## 1. Thông tin

- Họ tên: Bùi Ngọc Hùng
- MSSV (trùng `student.yaml`): 2A202603770
- Email: 26ai.hungbn@vinuni.edu.vn
- Link repository: https://github.com/Ngochung1772k4/K5-Track2-DAY26-BuiNgocHung-2A202603770-LLMOps-AgentOps-Release-Observability
- Dataset version (in ra khi chạy `eval`): `ds-151daf38e6` (bộ main, 20 ticket) · `ds-4f8bcf4780` (bộ peak, B2)
- Hệ điều hành / Python: Windows 11 · Python 3.13.15 (venv) · google-adk 2.16.1 · langfuse 4.18.0

## 2. CP1 — Trace agent ADK

Log chạy: [`submission/evidence/cp1-run.log`](../../submission/evidence/cp1-run.log). Model: `gemini-3.5-flash-lite` (xem mục 8 — `gemini-3.5-flash` bị 429). Cây span, metadata và score của cả 4 trace được xuất thẳng từ Langfuse API trong [`submission/evidence/langfuse-traces-export.md`](../../submission/evidence/langfuse-traces-export.md) (trace Example 2 có `langfuse.trace.name = hello-agent-request`, `langfuse.trace.tags = [google-adk, cookbook]`, `example = named-trace`; trace Example 4 có score `user-feedback = 1` NUMERIC).

| Example | Trace id | Thấy gì trên Langfuse | Ảnh |
|---|---|---|---|
| 1 — tool call | `85ded4e88ea824fff56bdafecef0751b` | `invocation [hello_app]` → `agent_run [hello_agent]` → `call_llm` → **TOOL `say_hello`** → `call_llm` | [`cp1-trace-example1.png`](../../submission/evidence/cp1-trace-example1.png) |
| 2 — named trace | `af0489b59ee507c1977b251e5393f7ed` | tên `hello-agent-request`, tags `google-adk`, `cookbook`, metadata `example = named-trace` | [`cp1-trace-named.png`](../../submission/evidence/cp1-trace-named.png) |
| 3 — pipeline | `44aad35df026efe84bdfbac1fb5aa51f` | `invoke_workflow research_pipeline` → `agent_run [researcher]` (call_llm) → `agent_run [writer]` (call_llm), token từng generation | [`cp1-trace-pipeline.png`](../../submission/evidence/cp1-trace-pipeline.png) |
| 4 — score | `b11be35cc5120e912a5f72fc08bc9ab1` | span gốc `adk-request` + score `user-feedback = 1` (NUMERIC, "The answer was helpful.") | [`cp1-trace-score.png`](../../submission/evidence/cp1-trace-score.png) |

`writer` tóm tắt đúng nội dung `researcher` (qua `output_key="research_findings"` và placeholder `{research_findings}`): researcher trả 2 bullet "open-source LLM engineering platform…" và "tracing… costs, latency…"; writer viết lại đúng 2 ý đó trong một câu (xem log).

**Vì sao Example 2 phải dùng `run_async()`:** `propagate_attributes(...)` gắn trace name/tags/metadata vào **OpenTelemetry context**, mà context này là `contextvars` của task/thread hiện tại. `runner.run()` là wrapper đồng bộ: nó tạo **thread nền** và chạy một **event loop mới** (`asyncio.run(...)` trong `_asyncio_thread_main`, đọc trong `google/adk/runners.py`), docstring ghi rõ "chỉ dùng cho local testing". Span của agent sinh ra trong thread/loop khác đó; nếu context không được chuyển sang thì span ra đời "mồ côi", không mang attributes → trace không có tên/tag/metadata (Example 1 của tôi — trace `85ded4e8…` — chính là trace không tên). `run_async()` chạy trong **cùng event loop và cùng task** với khối `with propagate_attributes(...)`, nên mọi span con (`invocation`, `agent_run`, `call_llm`, `say_hello`) kế thừa context và mang đủ attributes — kết quả là trace `af0489b5…` có đúng tên `hello-agent-request`, 2 tag và metadata. (Bản ADK 2.16.1 đã cố gắng `contextvars.copy_context()` khi tạo thread, nhưng đó là chi tiết cài đặt; cách chắc chắn và đúng cho production vẫn là `run_async`.)

## 3. CP2 — Release unit và baseline

- **Digest của v1:** `sha256:417e8368e80dc27a` (`release/registry.json`, version 1, nhãn `production` lúc bootstrap; mirror Langfuse prompt version 1).
- **Trường nằm trong digest:** `model`, `params` (temperature, max_tokens), `prompt`, `tools` (tool schema) — đây là những thứ **quyết định hành vi** của trợ lý; đổi bất kỳ giá trị nào (kể cả `temperature 0.2 → 0.3`) phải ra digest khác để không thể "đổi lén" như sự cố 23h. **Không nằm trong digest:** `name`, `description`, `commit_message` — chỉ là mô tả; sửa chính tả mô tả không được tạo ra "version mới" giả. Cài đặt: lấy các trường pinned có mặt → `json.dumps(sort_keys=True, separators=(",", ":"), ensure_ascii=False)` (sort ở mọi cấp lồng nhau nên không phụ thuộc thứ tự key, kể cả trong `params`) → SHA-256 → `sha256:` + 16 hex đầu.
- **Metric baseline v1** (`submission/reports/eval-v1-417e8368.json`, run `eval-main-8f421002`, có trace):

| score | category | priority | escalate | json_valid | tool_error | p95 | cost/item |
|---|---|---|---|---|---|---|---|
| 68.3% | 85.0% | **55.0%** | 65.0% | 95.0% | 0.0% | 1043 ms | $0.000065 |

- **Field yếu nhất: `priority` (55%)** — 9/20 ticket sai priority. Lọc Langfuse theo version `v1-417e8368` (ảnh [`cp2-langfuse-filter-v1.png`](../../submission/evidence/cp2-langfuse-filter-v1.png): filter Version = `v1-417e8368` → 70 trace; [`cp2-langfuse-filter-v1-eval-main.png`](../../submission/evidence/cp2-langfuse-filter-v1-eval-main.png): các trace `triage:eval-main` của baseline), 2 trace minh họa:
  - **T012** — trace `1e72f1b8ebd3cc8d11697b8df8e159e9`: ticket "màn hình 27 inch… bị ướt và hỏng mạch… cần xử lý gấp. Tôi sẽ phản ánh lên báo" → gold `P1 / escalate=true`, output `"priority": "P3", "escalate": false`. Ticket khẩn nhất bị xếp thấp nhất.
  - **T007** — trace `fa1c69517f7ba402558287341add2af8`: "ghế văn phòng giao tới bị nứt… đã trả 11.500.000 đồng" → gold `P1`, output `"priority": "P2"`.
  - (Thêm: T019 `c6629d7e…` gold P1 → P2; T022 `118d4db8…` câu hỏi chung gold P3 → P2.)
  - Nguyên nhân: prompt v1 chỉ nói "priority là P1, P2 hoặc P3" mà **không có luật** khi nào là P1/P2/P3, và không có luật escalate (escalate cũng yếu: 65%).
- **Sửa `v1.yaml` sau khi đăng ký** (log `cp2-tamper-v1.log`): đổi `temperature 0.2 → 0.3` rồi `eval --label production` → CLI dừng: *"digest sha256:f749318531a3be89 khác sha256:417e8368e80dc27a trong registry. Version là bất biến"*, exit 1. Đã hoàn tác (`git checkout`). Đúng như vậy vì version phải **bất biến**: registry nói "production = v1 = 417e8368", nếu file v1 bị sửa tại chỗ thì production thực chạy một thứ khác với thứ đã được gate duyệt, và rollback về "v1" sẽ không khôi phục đúng thứ đã chạy. Muốn đổi thì tạo bundle mới → digest mới → version mới; chỉ **nhãn** `production` là di động.

## 4. CP3 — Eval gate

Log: [`cp3-gate-inconclusive.txt`](../../submission/evidence/cp3-gate-inconclusive.txt), [`cp3-gate-scratch.txt`](../../submission/evidence/cp3-gate-scratch.txt).

- **Lần INCONCLUSIVE:** `eval --bundle release/bundles/v1.yaml --limit 10 --out submission/reports/eval-v1-limit10.json` rồi `gate --baseline submission/reports/eval-v1-417e8368.json --candidate submission/reports/eval-v1-limit10.json` → **INCONCLUSIVE** (exit 2), lý do `candidate: n=10 < min_samples=15`. Gate không tạo check chất lượng nào vì chưa đủ bằng chứng (report `gate-cp3-inconclusive.json`). Lưu ý: chính v1 trên 10 ticket có score 66.7% — không phải "candidate tệ", chỉ là **không đủ mẫu để kết luận**.
- **Lần thử với `scratch/v1-temp.yaml`** (bản sao v1, chỉ đổi `temperature 0.2 → 0.7`, digest `sha256:6def21dee4a79b1e`): `eval --bundle scratch/v1-temp.yaml` rồi `gate` với baseline → **FAIL** (exit 1):
  - `json_valid_rate 0.95 ≥ 0.95` OK · `tool_error_rate 0.00` OK · **`score_drop 0.05 > 0.02` X** · `p95_ratio 1.00` OK · `cost_ratio 1.00` OK.
  - Score 68.3% → 63.3% (priority 55% → 45%, escalate 65% → 60%). Temperature cao hơn làm model "ngẫu nhiên" hơn → sai nhiều hơn, mà cost/latency không đổi (không có gì để đánh đổi). Đây đúng là trường hợp "tụt vài điểm" — từng metric tuyệt đối đều vẫn đạt, chỉ check tương đối bắt được.
- **INCONCLUSIVE khác FAIL:** FAIL = *đủ bằng chứng* và bằng chứng nói candidate tệ hơn → chặn. INCONCLUSIVE = *chưa đủ bằng chứng* (n < 15, judge coverage < 90%, thiếu metric, baseline p95/cost = 0) → chưa biết tốt hay tệ. Không được coi là PASS vì "không thấy lỗi" ≠ "không có lỗi": với 10 mẫu, một lần sai = 10 điểm %, nhiễu lớn hơn cả ngưỡng 2 điểm; với judge coverage 60% (CP4 lần paused) ta chỉ chấm 12/20 ticket — 8 ticket chưa chấm có thể chính là chỗ hỏng. Hành động đúng là **tạm dừng** (paused) và thu thêm bằng chứng, chứ không promote. Code cài INCONCLUSIVE ưu tiên hơn FAIL.
- **Vì sao `score_drop` so với baseline:** chất lượng "đủ tốt" phụ thuộc bộ dữ liệu và baseline đang chạy; ngưỡng tuyệt đối (vd score ≥ 60%) sẽ cho `v1-temp` (63.3%) đi qua dù nó tệ hơn production 5 điểm, và với v2 (83.3%) một hotfix tụt về 70% vẫn "trên ngưỡng". So với baseline trên **cùng bộ ticket, cùng dataset version** trả lời đúng câu hỏi release: "bản mới có làm production tệ đi không?". Mock deterministic theo ticket nên chênh lệch là do bundle, không phải may rủi.

## 5. CP4 — Candidate và phát hành

- **Sửa gì trong `v2.yaml`** (nhắm vào `priority` yếu nhất ở CP2, và `escalate` yếu thứ hai). Giữ `logix-mini`, `temperature 0.2`, `max_tokens 256`, tool schema; chỉ bổ sung vào prompt:
  1. **Luật priority** rõ ràng, mỗi mức một dòng (`P1: hàng hỏng giá trị lớn, trễ từ 6 ngày, khách VIP trễ từ 5 ngày, hoặc khách dọa báo chí/luật sư`; `P2: …`; `P3: câu hỏi chung không gắn đơn, hoặc chỉ trễ 1 ngày`) — rút ra từ phân bố nhãn gold trong `data/tickets.jsonl`.
  2. **Luật escalate:** `escalate = true khi priority là P1` (trong dữ liệu escalate trùng với P1).
  3. **Một ví dụ** input → JSON mẫu.
  `commit_message`: "v2: thêm luật priority P1/P2/P3 và luật escalate rõ ràng + 1 ví dụ mẫu…". Digest v2: `sha256:df62806fc1ff73f2`.
- **Metric v1 → v2** (release `rel-12020e68da`, report `rel-12020e68da-baseline.json` / `-candidate.json`):

| Metric | v1 | v2 |
|---|---|---|
| score | 68.3% | **83.3%** (+15.0) |
| category / priority / escalate | 85% / 55% / 65% | 85% / **85%** / **80%** |
| json_valid / tool_error | 95% / 0% | 95% / 0% |
| p95 latency | 1043.2 ms | 1098.4 ms |
| cost / item | $0.000065 | $0.000085 |

  Luật priority sửa 6 ticket sai priority (T012, T022, T025, T041, T052, T055); luật escalate sửa T001, T025… Category không đổi (prompt v1 đã liệt kê đủ category).
- **Đánh đổi cost/latency:** prompt dài hơn → nhiều input token hơn. p95 tăng **×1.053** (giới hạn ×1.3 → còn dư ~25%); cost/item tăng **×1.31** (giới hạn ×2.0). Đổi +15 điểm score lấy +31% cost và +55 ms p95 là đáng; không đổi sang `logix-pro` vì model đó đắt ~16× giá token và chậm hơn nhiều, chắc chắn vượt `cost_ratio_max`.
- **Release:** (audit `release/audit_log.jsonl`)
  - `rel-845a970b8a` — `release --candidate release/bundles/v2.yaml --judge-timeout 0.3` → **INCONCLUSIVE → `paused`**: judge_coverage 60% < 90% ở cả baseline và candidate; production giữ v1. Evidence `cp4-release-paused.txt`. (Chú ý: trên 12 ticket được chấm, v2 trông còn đẹp hơn — 88.9% — nhưng gate vẫn không cho đi.)
  - `rel-12020e68da` — `release --candidate release/bundles/v2.yaml` → **PASS → `promoted`**, production → v2. Evidence `cp4-release-promoted.txt`.
- **PR có check `eval-gate` xanh:** https://github.com/Ngochung1772k4/K5-Track2-DAY26-BuiNgocHung-2A202603770-LLMOps-AgentOps-Release-Observability/pull/1 (check `eval-gate / gate (pull_request)` thành công; ảnh [`cp4-pr-green.png`](../../submission/evidence/cp4-pr-green.png), [`cp4-pr-green-checks.png`](../../submission/evidence/cp4-pr-green-checks.png)). PR chỉ thêm `release/bundles/v2.yaml`, registry lúc đó production = v1 nên CI so đúng v1 vs v2.
- **So sánh trace v1/v2 trên cùng ticket T012** (ảnh [`cp4-trace-v1.png`](../../submission/evidence/cp4-trace-v1.png), [`cp4-trace-v2.png`](../../submission/evidence/cp4-trace-v2.png)): v1 `4c6f59d99d4d186c3c7995f0d4dd4365` (version `v1-417e8368`) output `priority: P3` (sai, gold P1); v2 `fe140c5720cc1e404e3df00bd5f99ef4` (version `cand-df62806f`) output `priority: P1` (đúng). Score `field_accuracy` của trace tăng từ 0.33 lên 0.67.

## 6. CP5 — Báo cáo sự cố hotfix

- **Timeline** (12/12/2026, giờ GMT+7; audit lưu UTC):

| Giờ | Sự kiện | Release id |
|---|---|---|
| ~23:25 | `make-fault` sinh `v3-hotfix.yaml` từ production v2, commit "Tăng độ sáng tạo cho phần summary gửi khách" (digest `sha256:964bc9b7d2de416b`); push nhánh `cp5-hotfix`, mở PR → check `eval-gate` **đỏ** | — |
| 23:26:42 | `release --candidate release/bundles/v3-hotfix.yaml` → gate **FAIL → `blocked`**, production vẫn v2 | `rel-0c0292c227` |
| 23:27:08 | Sales ép: `release … --override emergency-promotion-v1 --reason "…" --ticket INC-2603770` → **`override-promoted`**, production → v3 | `rel-beeb188e09` |
| 23:27:08–14 | "Quan sát production": `eval --label production` → score 58.3%, json_valid 85%, 3 trace JSON hỏng trên Langfuse → xác nhận regression | run `eval-main-ee075281` |
| 23:27:17 | `rollback --to-version 2 --reason "…" --ticket INC-2603770` → **`rolled-back`**, production → v2 | `rel-cc6db9bef6` |

- **Thay đổi trong hotfix** (`diff`, log `cp5-make-fault-diff.txt`): trường pinned khác duy nhất là `params`: `temperature 0.2 → 1.3`. Prompt, model, tools giữ nguyên. Commit message nói về "summary", nhưng temperature áp cho **toàn bộ** output, kể cả các trường phân loại và cú pháp JSON.
- **Nguyên nhân gốc và chuỗi bằng chứng:**
  1. *Trường bị đổi:* `params.temperature = 1.3` (diff ở trên) — cao hơn rất nhiều so với 0.2 của v2.
  2. *Biểu hiện trong trace* (lọc Langfuse theo version `cand-964bc9b7`, ảnh [`cp5-trace-hotfix-1.png`](../../submission/evidence/cp5-trace-hotfix-1.png), [`cp5-trace-hotfix-2.png`](../../submission/evidence/cp5-trace-hotfix-2.png)):
     - **T008** — trace `fa56b75bcb710035f1be9cf9fa768f46`: output `{"category": "sai_dia_chi", "priority": P2", …` → **mất dấu `"`**, JSON hỏng, generation level WARNING, score `json_valid = 0`. Cùng ticket ở v2 (`3fa225f67170acbc99bd7af058dffea4`) JSON hợp lệ.
     - **T024** — trace `3e6f502a5727b1f127f870f50d79eb92`: `"priority": P2"` — JSON hỏng y hệt; v2 (`9c8732e361b9405879d83e1fb42768ce`) hợp lệ.
     - **T025** — trace `e2385e3e3409a17c5ecb416714ae09aa`: JSON hợp lệ nhưng sai cả 3 field (`hang_hong/P1/true` cho ticket sai địa chỉ, gold `sai_dia_chi/P2/false`); v2 (`5625f81e…`) đúng hết.
     - Sau override, trace production (`eval-main-ee075281`): T008 `45ba165388ed8ae3f8ceb19e0e7623e6`, T024 `44ac25278e0e98e6754c2b7853d57fba`, T049 `6a032836ea808c54a82c37dc3136d270` đều JSON hỏng.
  3. *Check gate hỏng* (report `rel-0c0292c227-gate.json`): **`json_valid_rate = 0.85 < 0.95`** và **`score_drop = 0.833 − 0.583 = 0.25 > 0.02`**. tool_error 0, p95 ×1.00, cost ×1.00 — không đổi, nên không có gì "được" để bù lại. Từng field: category 85 → 65%, priority 85 → 45%, escalate 80 → 65%.
  → Temperature 1.3 làm sampling quá ngẫu nhiên: (a) chọn sai nhãn nhiều hơn; (b) vượt ngưỡng ~1.0 thì bắt đầu sinh token phá cú pháp JSON — hai biểu hiện đúng với 2 check hỏng.
- **Nếu policy chỉ có ngưỡng tuyệt đối:** lỗi của tôi **vẫn bị bắt**, nhưng chỉ nhờ `json_valid_rate` (0.85 < 0.95). Phần quan trọng nhất — **score tụt 25 điểm** (83.3% → 58.3%, priority 85% → 45%) — thì không có check tuyệt đối nào về score. Nếu temperature hotfix là 1.0 thay vì 1.3 (phần hỏng JSON gần như biến mất vì `max(0, T−1.0)`), chỉ còn tụt độ chính xác — ngưỡng tuyệt đối sẽ cho đi qua; ví dụ chính tôi ở CP3: `v1-temp` (T=0.7) đạt mọi ngưỡng tuyệt đối (json_valid 0.95, tool_error 0) nhưng tụt 5 điểm, chỉ `score_drop` bắt được.
- **Override:** reason "Sales yêu cầu lên hotfix summary ngay trong tối cho chiến dịch CSKH; chấp nhận rủi ro, theo dõi sát và rollback nếu regression", ticket `INC-2603770`, đường override có tên `emergency-promotion-v1` (nằm trong `allowed_overrides`). Audit ghi đủ `decision: FAIL`, `action: override-promoted`, reason, ticket, actor, evidence → truy được ai, vì sao, dựa trên bằng chứng nào. **Override nên được kiểm soát:** chỉ các đường override có tên trong policy (đã cài: tên lạ → `ValueError`, không ghi audit, không promote); bắt buộc reason + ticket không rỗng (đã cài); nên thêm **người duyệt thứ hai** (không phải người đẩy hotfix), giới hạn quyền override cho on-call/lead, **hết hạn tự động** (vd. phải có eval lại trong 1h, không thì auto-rollback), cảnh báo ngay khi có override, và review lại mọi override trong postmortem.
- **Rollback:** `python src/run.py rollback --to-version 2 --reason "Regression sau override: json_valid 85% < 95%, score 58.3% (tụt 25 điểm so với v2). Khôi phục v2" --ticket INC-2603770` → **~3 giây** (bắt đầu 23:27:14, audit ghi 23:27:17; gồm cả mirror nhãn sang Langfuse). Chỉ cần: version đích còn trong registry (v2 bất biến, digest `df62806f…` khớp file), reason, ticket. Nhanh hơn rollback code vì **không build, không deploy, không chạy lại eval**: chỉ dời nhãn `production` (một con trỏ trong registry) về version cũ đã được gate duyệt; bundle v2 đã có sẵn và digest đảm bảo đó đúng là thứ từng chạy. Rollback code phải revert commit → CI → build → deploy, mất hàng chục phút và có thể kéo theo thay đổi khác.
- **Phòng ngừa:**
  - Giữ gate bắt buộc trên PR (branch protection: check `eval-gate` required, không ai merge khi đỏ).
  - Thêm **check tuyệt đối cho tham số decoding** trong policy, vd `temperature ≤ 0.5` cho tác vụ phân loại/JSON, và **check per-field** (`priority_acc` drop ≤ 5 điểm) để thấy rõ field nào tụt.
  - Tách nhu cầu "summary sáng tạo hơn" thành bước/bundle riêng thay vì tăng temperature cho cả output phân loại; dùng structured output/JSON mode.
  - Override phải 2 người duyệt và tự hết hạn; sau override luôn chạy canary nhỏ + giám sát `json_valid` trên trace thật với cảnh báo tự động, kèm auto-rollback khi vượt ngưỡng.
  - Cấm phát hành lúc 23h trừ khẩn cấp có ticket sự cố.
- **PR có check `eval-gate` đỏ:** https://github.com/Ngochung1772k4/K5-Track2-DAY26-BuiNgocHung-2A202603770-LLMOps-AgentOps-Release-Observability/pull/2 (không merge; check `eval-gate / gate` failed; ảnh [`cp5-pr-red.png`](../../submission/evidence/cp5-pr-red.png), [`cp5-pr-red-checks.png`](../../submission/evidence/cp5-pr-red-checks.png)).

## 7. Bonus

- **B1 — Canary** (`src/lab/canary.py`, `tests/test_my_canary.py`, 5 test): `assign` trả lại cohort đã lưu nếu session đã được gán; session mới → `canary` nếu chưa abort và `bucket < canary_percent`, rồi lưu lại. `abort` đặt `aborted=True`, `canary_percent=0`, trả danh sách session canary đã sắp xếp. Test của tôi kiểm tra:
  1. Tăng 5% → 25% → 50%: mọi session mở lúc 5% giữ nguyên cohort (test tự kiểm có session stable nằm trong bucket 5..49 — nếu `assign` bốc thăm lại theo tỉ lệ mới, chúng sẽ nhảy sang canary và test **fail**).
  2. Giảm 50% → 5%: session canary không bị kéo về stable giữa chừng.
  3. Session **mới** theo tỉ lệ hiện tại (đúng luật `bucket < percent`).
  4. Abort: trả đúng danh sách canary (sorted) để drain; session canary đang mở vẫn giữ cohort; session mới luôn stable kể cả khi set lại 100%.
  5. `end_session` giải phóng assignment.
  **Vì sao hash ổn định theo session_id vẫn chưa đủ:** hash cho `bucket` cố định, nhưng quyết định là `bucket < percent` — percent thay đổi khi ramp. Session có bucket = 12: lúc 5% → stable, lúc 25% → canary. Nếu mỗi lượt đánh giá lại theo tỉ lệ hiện tại, ticket đang hội thoại nhiều lượt bị đổi bundle giữa chừng (prompt/tool khác → câu trả lời mâu thuẫn, metric canary bị trộn). Phải **gán một lần và ghi nhớ** cho tới khi session đóng.
- **B2 — Drift** (`src/lab/drift.py`, log `b2-drift.txt`, `b2-eval-peak.txt`):
  - Phân phối category: bộ của tôi `giao_tre 25% / hang_hong 30% / sai_dia_chi 20% / hoan_tien 15% / khac 10%` vs cao điểm `57.5% / 5% / 17.5% / 10% / 10%` → **PSI = 0.7422 → `drift`** (> 0.2). Đóng góp lớn nhất: `hang_hong` (30% → 5%: (0.05−0.30)·ln(0.05/0.30) ≈ 0.448) và `giao_tre` (25% → 57.5%: ≈ 0.271).
  - `eval --label production --dataset peak` (production v2, cùng digest `df62806f…`, dataset `ds-4f8bcf4780`): score **91.7%** (cat 85%, pri 95%, esc 95%, json_valid 100%, p95 1125 ms) so với **83.3%** trên bộ thường. Trace ví dụ P001 `3f3c71d56ecd05e5dd703977f4ec865c`. → **Bundle không đổi nhưng metric production đổi +8.4 điểm** chỉ vì trộn đầu vào khác (mùa cao điểm nhiều `giao_tre`, ít `hang_hong`); p95 cũng tăng do nhiều ticket cần `lookup_order` (+180 ms/lần). Lần này đổi theo hướng "đẹp hơn", nhưng hệ quả quan trọng: không được so metric production của tuần cao điểm với baseline tuần thường rồi kết luận "bundle tốt lên/xấu đi"; gate phải so trên **cùng dataset version**, và cần đánh giá lại trên dữ liệu mới vì sai số per-category đổi trọng số.
  - **Ngưỡng cảnh báo đề xuất:** PSI < 0.1 không làm gì; 0.1–0.2 `watch` (ghi log, xem dashboard); > 0.2 cảnh báo **chỉ khi kéo dài** — tính trên cửa sổ trượt ≥ 7 ngày / ≥ 200 ticket (với 20 ticket mỗi ticket = 5 điểm %, PSI rất nhiễu), và vượt ngưỡng ≥ 2 cửa sổ liên tiếp. Kèm điều kiện metric: chỉ page on-call khi PSI > 0.2 **và** `json_valid` hoặc field accuracy trên mẫu chấm lại giảm > 2 điểm; nếu chỉ drift mà metric ổn → ticket để làm mới bộ eval (thêm ticket mùa cao điểm), không báo động. Mùa cao điểm đã biết trước (lễ, sale) → dùng baseline theo mùa để tránh báo động giả lặp lại hằng năm.

## 8. Khó khăn và cách xử lý

- **Gemini 429 ở CP1 (23:1x, 12/12/2026):** với `GEMINI_MODEL=gemini-3.5-flash`, Example 1 lỗi `429 RESOURCE_EXHAUSTED … Quota exceeded for metric: generate_content_free_tier_requests, limit: 5 … Please retry in 49.9s`. Script cần ~8 lần gọi LLM (mỗi example: 1 lần gọi tool + 1 lần trả lời) > 5 RPM của free tier. Xử lý theo gợi ý trong `.env.example`: chạy lại với `GEMINI_MODEL=gemini-3.5-flash-lite` (quota riêng) → chạy hết, `Scored trace_id: b11be35cc5120e912a5f72fc08bc9ab1`.
- **Langfuse API đọc trace v3 đã bị gỡ:** khi lấy trace id CP1 bằng `langfuse.api.trace.list()` nhận `410 LANGFUSE_V3_API_REMOVED` (Langfuse Cloud tắt `/api/public/traces` từ 16/11/2026). Chuyển sang `GET /api/public/v2/observations?fields=core,basic&traceId=…` rồi gom theo `traceId`.
- **Trace id CP1 của lần chạy lỗi:** lần chạy đầu với `gemini-3.5-flash` vẫn kịp gửi một số trace (16:15Z) trước khi dính 429; các trace id trong mục 2 là của lần chạy thành công với `flash-lite` (16:16Z), đã kiểm tra lại qua API (model của generation = `gemini-3.5-flash-lite`).
- **Secret key Langfuse không hiện:** trang API Keys chỉ hiện `sk-lf-...` (secret chỉ hiển thị một lần khi tạo) → tạo cặp key mới và copy ngay.
- **Repo là fork:** Actions mặc định tắt và form PR mặc định chọn base là repo gốc → bật Actions, chọn base repository là repo của mình.
- **Thứ tự CI:** gate trong workflow chỉ chạy cho bundle **được thêm/sửa trong PR** và lấy baseline từ `registry.json` của commit PR. Vì vậy phải commit `registry.json` (production v1) lên `main` trước, mở PR chỉ thêm `v2.yaml`; chỉ push kết quả release sau khi check đầu tiên đã chạy; tương tự PR hotfix được mở trước khi `v3-hotfix.yaml` vào `main`.
- **Không có `gh` CLI / `bc` trên máy:** mở PR qua web; thời gian rollback đo bằng timestamp log + audit.

## 9. Tự đánh giá

- **Điểm tự chấm:** C1 10/10 · C2 15/15 · C3 25/25 · C4 20/20 · C5 20/20 · C6 10/10 (đủ ảnh trace Langfuse, ảnh PR xanh/đỏ, export trace từ API) → **100/100**; bonus B1 5/5, B2 5/5. Test công khai 9/9 pass; tự viết thêm 36 test biên (digest theo thứ tự key lồng, drop đúng bằng ngưỡng 0.02, INCONCLUSIVE ở cả hai phía và ưu tiên hơn FAIL, mẫu số 0, override sai không ghi audit, canary không bốc thăm lại…), tổng `pytest -q` 45 passed.
- **Điều học được nhiều nhất:** Release LLM không phải "điểm có cao không" mà là "có đủ bằng chứng để đổi production không". Lần `paused` của tôi minh họa rõ: trên 12/20 ticket được chấm, v2 trông đẹp hơn (88.9%) nhưng vẫn phải dừng. Và lỗi hotfix nguy hiểm nhất lại có commit message nghe hợp lý nhất — chỉ có digest + diff + trace theo version mới cho thấy "summary sáng tạo hơn" thực chất là temperature 1.3 làm hỏng 15% JSON và tụt 25 điểm. Rollback bằng dời nhãn mất 3 giây — vì version bất biến.

## 10. Tài liệu tham khảo

- Slide Day26 (§1–§5); `README.md`, `CHECKPOINTS.md`, docstring trong `src/lab/*.py`.
- Langfuse Cookbook "Observability for Google ADK"; tài liệu Langfuse về `propagate_attributes`, `create_score`, migration API v2 observations (https://langfuse.com/faq/all/deprecated-api-migration#traces).
- Mã nguồn `google/adk/runners.py` (Runner.run chạy trong thread nền) và `google/adk/workflow/_graph.py` (cú pháp `edges=[("START", a, b)]`).
- **Công cụ AI:** Claude Code (Claude Opus) — hỗ trợ đọc đề, gợi ý cài đặt `compute_digest`, `decide`, `decide_and_record`, `canary`, `psi`, viết test biên, soạn `v2.yaml`, chạy các lệnh CLI và tổng hợp số liệu/trace id vào báo cáo. Tôi đã đọc lại và chạy kiểm chứng mọi đoạn code, mọi số liệu lấy từ report do CLI sinh ra.
