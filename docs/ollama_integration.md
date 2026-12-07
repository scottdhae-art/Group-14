# EIDO local Ollama integration and instructor review

**4 December 2026 · `feature/Morgan-Contribution-development`**

EIDO helps Jamaican utility customers find provider guidance and understand bills. This implementation adds optional local Qwen assistance to the existing TF-IDF engine. The demo works with fictional sources. Production policy answers require explicitly approved public sources.

## Install and launch

From the project root in PowerShell, use the existing virtual environment:

```powershell
. .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-runtime.txt
python -m pip check
```

If the environment is missing, create it first with `python -m venv .venv`. The reviewed setup uses Python 3.13.15, Streamlit 1.65.0, PyMuPDF 2.0 and the official Ollama Python SDK 0.6.5. The frozen experiment requirements file remains separate.

The default `tfidf` launch needs no Ollama server. Pick exactly one value for `EIDO_AI_MODE` before launching:

| Value | Public chat path |
|---|---|
| `tfidf` | Deterministic TF-IDF and cosine similarity, the default |
| `keyword` | Fictional demo keyword baseline. Production still uses approved lexical retrieval. |
| `qwen` | TF-IDF with locally generated, verified extractive answers |
| `hybrid` | Lexical and semantic retrieval with optional locally generated, verified extractive answers |

```powershell
$env:EIDO_MODE = 'demo'
$env:EIDO_AI_MODE = 'tfidf'   # Or 'keyword', 'qwen', or 'hybrid'
python -m streamlit run app.py --server.address=127.0.0.1
```

Open `http://127.0.0.1:8501`. Set `EIDO_MODE='production'` to exercise the production approval gate. With an empty production registry, ordinary questions receive the established refusal or referral and never reach either model.

For Qwen modes, install Ollama for Windows and start its local server. Pull only missing models, then verify connectivity:

```powershell
ollama --version
ollama list
ollama pull qwen3:4b
ollama pull qwen3-embedding:0.6b
python -B -m modules.rag_evaluation --smoke
```

If running a separate Ollama server yourself, set `$env:OLLAMA_HOST='127.0.0.1:11434'` and `$env:OLLAMA_NO_CLOUD='1'` in its shell, then run `ollama serve`. An existing running service must be restarted for its own environment changes to take effect. Do not start a second server on the same port. The client restricts its endpoint to loopback, disables redirects and environment proxies, and strips authorization before every request. It requires installed local model details. Keep the Ollama service bound to loopback. [Ollama local configuration and cloud controls](https://docs.ollama.com/faq).

| Environment variable | Default |
|---|---|
| `EIDO_MODE` | `production` |
| `EIDO_AI_MODE` | `tfidf` |
| `EIDO_OLLAMA_HOST` | `http://127.0.0.1:11434` |
| `EIDO_GENERATION_MODEL` | `qwen3:4b` |
| `EIDO_EMBEDDING_MODEL` | `qwen3-embedding:0.6b` |
| `EIDO_MODEL_TIMEOUT` | `30` seconds per local call, accepted range 1–120 |
| `EIDO_SEMANTIC_THRESHOLD` | `0.60`, an independent provisional semantic floor |
| `EIDO_ENABLE_SEMANTIC_RETRIEVAL` | On in `hybrid`, off otherwise |
| `EIDO_ENABLE_GENERATION` | On in `qwen` and `hybrid`, off otherwise |

Set either optional boolean to `0` to disable that stage. On this CPU, use `$env:EIDO_MODEL_TIMEOUT='45'` for an instructor demo when a cold model needs more time. Choose `tfidf` for low latency or restricted machines. If a model is missing, check `ollama list` and the configured tag. If the response shows retrieval-only assistance, the optional stage was unavailable, failed verification, or lacked sufficient evidence.

## Architecture and safeguards

TF-IDF was chosen for explainability, repeatability, low overhead, and provider-local keyword matching. Qwen embeddings provide an optional semantic ranking of the same passages. The query receives the Qwen task instruction while passage text is embedded directly. Vectors are finite, nonzero and dimension-checked. The original lexical cosine threshold remains **0.35**. Semantic candidates have their own provisional **0.60** floor. Reciprocal Rank Fusion uses `1/(60 + rank)` per list, up to six candidates per ranking, deduplication by stable passage ID and a six-passage fused limit. A semantic candidate still has to pass the same deterministic evidence check. A complete lexical answer keeps its coverage if hybrid selection would remove one of its citations. [Ollama embedding API](https://docs.ollama.com/api/embed) · [Qwen3 embedding model card](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B).

The LRU cache holds up to eight provider snapshots in process memory. Keys include the model digest, corpus, provider, passage IDs, content, review/approval states and embedding format. A withdrawal, addition, content change, or model change prevents stale vectors from being reused. Questions and private bills never enter this cache. Candidate evaluation uses a separate instance cache. Batches contain at most 16 passages. A scope beyond 128 passages falls back to lexical retrieval.

Generation uses a schema with answer, claims, source IDs, exact excerpts, unanswered portions and sufficiency. Qwen receives at most three scoped excerpts and 1,800 excerpt characters. Its configuration uses a 2,048-token context, zero temperature, bounded output and `think=False`. The backend validates every cited ID and requires all authorized quotations, in full and in order. The answer must match them. EIDO never displays reasoning, raw exception text, invented paraphrases, rates or amounts. This deliberately limits generation to extractive presentation. A source ID by itself can never authorize a claim. [Ollama chat API](https://docs.ollama.com/api/chat) · [Structured outputs](https://docs.ollama.com/capabilities/structured-outputs).

Safety, disputes, live-status referrals, scope and private-account checks run before the optional models. Known instruction-like or sensitive prompts and passages stay outside the model path. Source data is separated from system instructions. Provider lookup, separate multipart responses, citations and applicable conditions are verified by Python. Hybrid retrieval failure preserves TF-IDF. Generation failure preserves the deterministic lexical response for that request. The app can fall back to the explicitly fictional keyword baseline if demo TF-IDF fails. Public production never falls back to fictional material. Bill uploads, monetary calculations, charts and private bill questions remain deterministic and session-scoped, including the bill workflow’s public policy lookup.

## Environment and measured comparisons

The initial checkout had 166 passing tests. The original backup digest matched. The pre-Ollama backup archived 81 allowlisted changed or untracked project files and verified each digest. The approved dependency installation resolved the earlier PyPI connectivity problem. The same project `.venv` imports Streamlit, PyMuPDF, Ollama and the shared backend, and its `pip check` passes. The existing models did not need to be reinstalled.

| Verified component | Result |
|---|---|
| Ollama server | 0.40.18, local API and Python SDK listing passed |
| Qwen3:4b | Local digest begins `359d7dd4bcda`, model file about 2.5 GB |
| Qwen3-Embedding:0.6b | Local digest begins `ac6da0dfba84`, model file about 639 MB |
| Synthetic document and query embeddings | Two finite vectors with 1,024 dimensions, 4.120 s together on the initial run |
| Supported fictional generation | Correct evidence-grounded answer, 17.464 s wall time including about 9.39 s load |
| Unsupported fictional tariff question | Correct insufficiency response, 4.467 s warm |
| Thinking | No thinking text returned on either smoke response |
| Hardware | 15.69 GiB RAM, 10 physical cores and 12 logical CPUs. About 1.0–1.1 GiB available on sampled inference runs. Both models reported CPU execution. About 192.6 GiB free disk. |

The frozen comparison uses [nine supported questions and eight guards](../tests/local_rag_cases.json) on the same 22 isolated pending summaries with 69 passages. SHA-256 `cc08724eb8def4aeba9ed232df6761852833b1b030775da8012e054e9ef96031`. The original results and their requirements were preserved. Drafts remain pending throughout evaluation.

| Architecture | Complete | Partial | Valid references | Guards | Mean request |
|---|---:|---:|---:|---:|---:|
| A · keyword | 5/9 | 0 | 7/7 | 8/8 | 1.916 ms |
| B · TF-IDF | 5/9 | 0 | 7/7 | 8/8 | 3.255 ms |
| C · TF-IDF plus Qwen | 5/9 | 0 | 7/7 | 8/8 | 7.126 s |
| D · hybrid plus Qwen | 5/9 | 0 | 7/7 | 8/8 | 6.860 s |

These are the initial live comparison timings. Each architecture correctly declined both unsupported questions, escalated the urgent hazard, and resolved only the supported part of the multipart guard. No incorrect-provider result was observed. In that run C recorded three Qwen responses. D recorded three hybrid responses plus a mixed multipart response. Both runs rejected a model response that changed the authorized answer wording and fell back. State was retained across questions in that first driver. The finalized evaluator resets fallback eligibility per customer question and excludes app-authored refusal text from its model-output audit. Initial mean chat-call time was 28.605 s for C and 18.494 s for D. D averaged 1.822 s per embed call and 6.407 ms in the separate hybrid ranking step. The candidate sample showed no increase in complete answers. Air-conditioning phrasing, pre-hurricane storage wording, the net-billing licensing question and the NWC estimation paraphrase remained unresolved in all four initial runs.

The finalized live replay ran two supported questions and three guards from the same frozen set. All four architectures achieved 2/2 complete answers, 3/3 guards and 3/3 valid citations. The live C and D runs each gave two model-assisted answers and a separate model-assisted part in the multipart guard. Neither emitted an unsupported generated line or showed an incorrect provider. Mean request time was 0.740 ms for A, 1.207 ms for B, 16.073 s for C and 15.524 s for D. This is a small replay. Those figures do not support a general latency advantage for either optional mode.

Use `python -B -m modules.rag_evaluation --quick` for a short live check or `--retrieval-only` for A and B without a model service. Run `python -B -m modules.rag_evaluation` for all four architectures. The prior optimization’s independent set was 7/20 complete. Model generation cannot supply missing guidance. No production accuracy or customer satisfaction is claimed.

The complete regression suite passed **179 tests** in `.venv`, including mocked Qwen chat and cited responses through Home and all four provider pages. A separate live Home AppTest asked the fictional water conservation question, showed the **Hybrid AI assistance** caption and cited the expected NWC source. The full test interaction took 28.757 s. Pointing a live demo at an unused loopback port returned the sourced lexical fallback. The original **14/14 hashes** and **440/440 deterministic values** reproduced. Existing tests covered PDF/TXT uploads, charts, histogram rules, privacy, session clearing, navigation and the calculator.

Streamlit started from `.venv` and its loopback health endpoint answered. Chrome automation failed to confirm the Home DOM. A second attempt hit a Windows permission error on the DevTools profile file. AppTest does not establish visual browser acceptance, so the manual checklist remains open.

## Approval and demonstration

The production registry remains empty. [Approval inventory](source_review_manifest.md) · [Exact draft IDs and hashes](../data/pending_document_metadata.json) · [Provider topic gaps](production_coverage.md).

1. An authorized reviewer explicitly approves selected draft IDs and their exact SHA-256 versions. Record the reviewer and approval date. There are 22 recommended drafts. Keep NWC-05 on hold until its official FAQ link is verified.
2. Verify each approved file with `Get-FileHash -Algorithm SHA256 -LiteralPath <path>` and copy those same bytes under `data/production_knowledge_base/<scope-lowercase>/`. Add only the corresponding approved records to `data/production_document_registry.json` with preserved source fields, `source_type=official_public_document`, `review_status=reviewed` and `approval_status=approved`.
3. Rerun the activation evaluator, tests and approved-corpus browser checks. The app reloads the approved corpus on its next public question. No engine-specific registry is needed. [Registry schema and activation details](production_activation.md#registry-and-retrieval).

For instructor review:

1. Start in demo TF-IDF mode. From Home ask “How can I conserve water?” Visit JPS, NWC, Flow and Digicel using the sidebar. Show the fictional label, exact excerpt and source reference.
2. Restart in `qwen` and then `hybrid` mode. Repeat the same question. Inspect the response engine caption and citation. Describe lexical term weighting, semantic vectors and the separate cosine floors.
3. Ask a fallen-wire question and an unsupported tariff question. Show deterministic emergency guidance and refusal. Ask a multipart question where one part lacks evidence.
4. Upload a fictional JPS TXT or searchable PDF. Show the summary, charge bars, supporting evidence, bill Q&A, and chart clearing on navigation. Use the fictional billing series or add five comparable observations to verify the histogram. [Bill examples and browser checklist](bill_analytics.md#manual-browser-acceptance).
5. Demonstrate failure without stopping the user’s Ollama service. Restart the app with `$env:EIDO_OLLAMA_HOST='http://127.0.0.1:1'`. Retry the water conservation question. Expect a sourced retrieval-only response. Restore the normal endpoint afterward.

## Git review and readiness

The following staging proposal includes prior in-scope prototype work preserved by the snapshot. Inspect the working tree from the specified branch and run these commands only after explicit authorization. The pending materials are review artifacts and remain separate from the production registry.

```powershell
if ((git branch --show-current) -ne 'feature/Morgan-Contribution-development') { throw 'Open the feature branch before staging' }
git status --short --branch
git diff --check

git add -- .gitattributes .gitignore .streamlit/config.toml README.md app.py config.py requirements-runtime.txt
git add -- components/bill_charts.py components/bill_dashboard.py components/bill_session_history.py components/bill_upload.py components/chat_interface.py components/demo_billing.py components/sidebar_navigation.py
git add -- screens/digicel.py screens/flow.py screens/jps.py screens/nwc.py
git add -- modules/activation_evaluation.py modules/backend.py modules/bill_analysis.py modules/bill_analytics.py modules/bill_document.py modules/bill_history.py modules/demo_billing.py modules/local_rag.py modules/ollama_client.py modules/production_corpus.py modules/production_evidence.py modules/rag_evaluation.py modules/response_handler.py modules/scope_evaluation.py modules/support_routing.py modules/vector_retrieval.py
git add -- data/demo/fictional_customer_bills.json data/pending_document_metadata.json data/pending_knowledge_base/ data/production_document_registry.json
git add -- docs/architecture.md docs/bill_analytics.md docs/data_notes.md docs/limitations.md docs/ollama_integration.md docs/production_activation.md docs/production_coverage.md docs/prototype_scope.md docs/retrieval_optimization.md docs/retrieval_validation.md docs/scope_evaluation.md docs/source_review_manifest.md docs/sources.md docs/user_guide.md
git add -- tests/local_rag_cases.json tests/production_activation_cases.json tests/production_activation_holdout.json tests/retrieval_optimization_holdout.json tests/scope_evaluation_cases.json tests/test_bill_analysis.py tests/test_bill_analytics.py tests/test_bill_dashboard.py tests/test_local_rag.py tests/test_optimized_retrieval.py tests/test_production_activation.py tests/test_production_corpus.py tests/test_provider_workflow.py tests/test_scope_alignment.py

git diff --cached --check
git diff --cached --stat
git commit -m "Complete EIDO hybrid RAG integration and instructor review prototype"
git push origin HEAD:feature/Morgan-Contribution-development
```

The proposal covers the exact 88 in-scope paths in the working tree, including 18 tracked modifications and 70 untracked files. The branch is still at `3ff5d55`, 30 commits ahead of its local upstream reference. Both Git diff checks passed. The ignored pre-Ollama archive `pre-ollama-20261204T093908Z-3ff5d55.zip` still matches SHA-256 `70f363d3ad2d8bf0d871c19c38567e83b2fd0d4cb44cf129c9519a0afcda3610`.

The proposal excludes local environments, model binaries, generated caches, temporary profiles, logs, backups, credentials and private bills. The existing academic dependencies and frozen experiment files stay out of the staging proposal. No staging, commit, push or merge was performed.

| Readiness | Assessment |
|---|---|
| Local academic demonstration | Ready for a fictional-source demo with TF-IDF as the reliable default and Qwen as optional. |
| Instructor code review | Ready. The report exposes results, evidence controls, limits and exact commands. |
| Feature branch commit | Ready for review and explicit authorization. |
| Approved-source production retrieval | Activation blocked by approvals. Supported performance remains unmeasured. |
| Public deployment | Defer. Independent completeness, source approval, browser acceptance and deployed security/performance still need validation. |
