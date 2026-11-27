# EIDO backend architecture

`app.py` selects the runtime mode and routes to the existing JPS, NWC, Flow and Digicel screens. The shared chat component sends each question to `answer_question`. The backend validates the document registry, extracts eligible TXT and PDF text, constructs passages, builds provider-local indexes and ranks the selected provider's passages. A response cites only the passages that pass the relevance and evidence checks.

## TF-IDF and cosine similarity

The vectorizer reuses the baseline's lowercase word tokenizer. It retains numbers, removes a fixed stop-word list and applies the same explicit utility phrase and term aliases to documents and questions. For example, `air conditioner` and `air-conditioning` produce the same tokens. Terms such as `get online` and `accessing` can normalize to `connectivity`. Each provider's vocabulary is sorted for stable vector dimensions and is fitted only on that provider's eligible passages.

For term `t` and passage `p`:

```text
TF(t, p)  = count of the normalized term t in p
DF(t)     = number of indexed passages containing t
IDF(t)    = 1 + ln((1 + N) / (1 + DF(t)))
v_p[t]    = TF(t, p) × IDF(t)
cos(q, p) = dot(v_q, v_p) / (norm(v_q) × norm(v_p))
```

`N` counts passages for the selected provider. Thus each fitted IDF is 1 when that provider has a single passage, as in this demo. The query uses the same IDF weights as the passages. Out-of-vocabulary terms contribute no vector weight, and the separate evidence check still considers their meaning-bearing tokens. A zero vector has cosine score 0. Mismatched dimensions raise `ValueError`. The index removes zero scores and sorts by descending cosine, then ascending passage ID. The implementation uses Python's standard library and adds no project dependencies.

## Response decisions

The backend checks for supported provider names and question length first, and declines recognizable private account requests before retrieval. It then requires at least one candidate at or above the configured threshold and checks the question against the evidence. In demo mode, this requires coverage of at least two substantive normalized terms in the same fictional passage, with a few classroom phrasing allowances. In production, it requires coverage in a single approved sentence. Responses reproduce the eligible source text as excerpts. Fictional document headers and footers are removed from excerpts for readability and replaced by a prominent demonstration label.

## Python interfaces

```python
from modules.backend import EidoBackend, answer_question

response = answer_question("How can I conserve water?", "NWC", mode="demo")

backend = EidoBackend.from_registry(mode="demo", threshold=0.35, top_k=3)
response = backend.answer("How can I conserve water?", "NWC")
```

- `answer_question` is the Streamlit entry point and reloads the registry on submission. `EidoBackend.from_registry` is available for callers that want to reuse an index and choose a threshold, top-k or registry location. Rebuild a reused instance after approval or source changes.
- `Response` contains `answer`, `found`, `reason`, `sources` and `mode`. An answer has `found=True` and `reason=None`. A refusal has a stable reason code and an empty source list. Reasons cover invalid input, account requests, unavailable or empty sources, zero relevance, below-threshold matches and unsupported questions.
- Each source includes an evidence excerpt, cosine score, passage and document IDs, provider, filename, title, page, version, source type, approval status and registry URL when available.
- `ProviderIndex.retrieve(question, provider, top_k=3)` exposes raw ranked matches for experiments. `modules.retrieval.retrieve_by_provider` remains the keyword baseline entry point.
- `SampleBill.load().calculate(usage_kwh)` returns an energy charge, fixed charge, subtotal, sample tax and total as `Decimal` values.
