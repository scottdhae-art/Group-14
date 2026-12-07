# EIDO backend architecture

`app.py` selects the runtime mode and routes to the existing JPS, NWC, Flow and Digicel screens. The sidebar updates the same provider query parameter used by the landing page. All five entry points send public questions to `answer_utility_question`. The backend loads the mode's registry, extracts eligible TXT and PDF text, constructs passages, builds scoped indexes and ranks passages by cosine similarity. A response cites only evidence that passes the relevance and content checks. See the [production registry contract](production_activation.md#registry-and-retrieval).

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

- `answer_utility_question` is the shared Streamlit entry point and reloads the mode's registry on each submission that reaches retrieval. `answer_question` remains a provider-specific wrapper. `EidoBackend.from_registry` supports a reusable index, threshold, top-k and explicit registry location. Rebuild a reused instance after approval or source changes.
- `Response` contains `answer`, `found`, `reason`, `sources` and `mode`. An answer has `found=True` and `reason=None`. A refusal has a stable reason code and an empty source list. Reasons cover invalid input, account requests, unavailable or empty sources, zero relevance, below-threshold matches and unsupported questions.
- Each source includes an evidence excerpt, cosine score, passage and document IDs, provider, filename, title, page, version, source type, approval status and registry URL when available. A prepared summary also includes the original heading or PDF page. The UI labels it as a project-prepared summary and links to the publisher.
- `ProviderIndex.retrieve(question, provider, top_k=3)` exposes raw ranked matches for experiments. `modules.retrieval.retrieve_by_provider` remains the keyword baseline entry point.
- `SampleBill.load().calculate(usage_kwh)` returns an energy charge, fixed charge, subtotal, sample tax and total as `Decimal` values.

## Uploaded bill answers

The shared upload component calls `analyze_bill` with bytes. `bill_document` validates and extracts text with positions. `bill_analysis` identifies the issuer, parses billing fields and builds an in-memory index from validated, allowlisted document excerpts. The bill question service uses exact fields first, then ranks other supported bill lookups using TF-IDF, cosine and the same threshold. A separate answer label identifies approved public evidence, calculated results and unavailable information.

The app clears bill state before rendering a different provider or Home. Uploader changes discard the previous analysis and answer history. Public chat remains scoped by provider and mode.

## Shared support and fallback

Home utility assistance and the provider chats submit through the same backend. The provider pages supply their own provider. Home routes named providers separately and can infer an unambiguous electricity or water topic. Explicit national preparedness or OUR appeal questions use the production-only `GENERAL` scope when no provider is named. The deterministic safety gate handles urgent hazards, live-status requests and billing disputes before corpus loading. Public human-support links remain separate from indexed evidence. The prototype does not make payments, fetch live account information, or submit outage and solar requests.

The legacy loader splits original documents into 100-word passages with 20-word overlap. Prepared summaries use sentence-level passages to keep short statements focused. Production applies a small list of utility word-form mappings to both query and evidence. The existing threshold remains 0.35. A relationship question can quote a clause that identifies the subject and outcome on either side of a supported directional verb. Negative, separate-sentence and unsupported causal matches are tested.

Production also links adjacent prepared sentences within their original paragraph and page. An explicit same-source relationship can support a two-sentence excerpt with separate passage citations. The core ranker still uses provider-local TF-IDF and cosine. Explicit multi-part requests use one shared index and preserve provider scope per part. If only part has evidence the structured response is labelled `partial_question_evidence`. See the [optimization and readiness report](retrieval_optimization.md).

The demo-only keyword option is a partial classroom fallback that uses the original keyword provider filter, threshold and evidence gate. TF-IDF and cosine remain the default path. Public chat can opt into local Qwen generation or hybrid retrieval through Ollama. The model only receives provider-scoped public or explicitly fictional evidence. Private bill analysis and its policy lookups use deterministic Python and local retrieval. The bill view combines validated fields, charge bars, an optional comparable-history trend and histogram, and per-field evidence. See the [local integration report](ollama_integration.md).
