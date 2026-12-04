# Retrieval validation and remaining misses

This records the checkpoint before the final optimization. See the [current readiness report](retrieval_optimization.md) for the independent benchmark, updated diagnoses and release decision.

Run `python -B -m modules.activation_evaluation`. The [reference cases](../tests/production_activation_cases.json) cover 31 supported draft questions and 12 guardrails. The [post-change holdout](../tests/production_activation_holdout.json) adds 13 supported questions and seven guardrails. The evaluator reads drafts with their pending status and verified hashes in a separate offline index. It reads the production registry independently. No source approval is simulated or written for the pending documents.

## Measured results

This diagnostic grades routed, top-three evidence at the existing cosine threshold of **0.35**. Full credit requires the expected document IDs and all required facts. Partial credit means the expected evidence appeared but the result missed a required fact or another required source. Cases with no expected evidence are incorrect or unanswered. Routing and privacy prechecks are measured separately. Citation checks compare the emitted document ID, provider, publisher URL and original section to the pending metadata. They do not establish current legal or policy authority.

| Measure | Whole summaries | Sentence passages | Sentences + utility word forms | Holdout replay |
|---|---:|---:|---:|---:|
| Total questions, including guardrails | 43 | 43 | 43 | 20 |
| Supported questions | 31 | 31 | 31 | 13 |
| Complete evidence and correct answer content | 9 | 15 | 17 | 4 |
| Partial answers | 1 | 0 | 0 | 0 |
| Incorrect or unanswered | 21 | 16 | 14 | 9 |
| Partial or missing evidence | 22 | 16 | 14 | 9 |
| Cited responses matching recorded draft metadata | 10/10 | 15/15 | 17/17 | 4/4 |
| Wrong-provider responses observed | 0 | 0 | 0 | 0 |
| Unsupported queries with no offline evidence | 4/4 | 4/4 | 4/4 | 2/2 |
| Warm ranking and evidence mean / median, ms | 0.238 / 0.235 | 0.548 / 0.297 | 0.545 / 0.331 | 0.481 / 0.291 |
| Offline index build, ms | 3.087 | 6.509 | 6.077 | 6.124 |

The first holdout run returned complete evidence for **3/13** supported questions. It exposed an appliance question whose subject and outcome both used the word *usage* and an account-number request that fell through to the empty-corpus response. The subsequent targeted fixes promoted those cases to regressions. Final replay reached **4/13** and **19/19** production guardrails. The original 31 results stayed at **17/31**. Four urgent-safety cases, two live-status requests, two disputes, two private-account cases, two wrong-provider prompts and one ambiguous request passed. Six unsupported-policy or unrelated-topic checks declined in empty production and found no evidence in the offline drafts. Timings measure local Python wall-clock ranking and evidence checks in a loaded index. They exclude parsing, I/O, diagnostic reranking, network and browser work.

Production has no registered documents. **0 of 44** supported reference questions were eligible for production scoring. Accuracy, resolution, citation reliability, wrong-provider rate and supported latency for approved public answers remain unmeasured. There are no satisfaction results. The separate fictional comparison measured **3/5** keyword and **5/5** TF-IDF supported answers, each on the same five questions. [Fictional comparison and feedback instrument](scope_evaluation.md).

## Development-set misses

Scores are the best cosine score for the expected document. All 14 expected sources appeared in the top three above threshold. The recorded factual phrases exist in the expected drafts. This diagnostic found no rank or provider filter failure in these 14 cases. Clause coverage, predicate mismatch, multi-sentence context and intent rules account for the observed refusals.

| Case | Expected draft and score | Diagnosis |
|---|---|---|
| P02 · Why an estimated JPS bill was sent | JPS-03 · 0.395 | The statement gives the condition for estimating. The gate still requires the words *why* and *send*. |
| P03 · What kWh measures on a JPS bill | JPS-03 · 0.487 | The kWh sentence defines the unit without repeating *bill*. It is available in the surrounding source context. |
| P05 · More time to pay a JPS bill | JPS-01 · 0.430 | The generic extension procedure is present. The gate expects *get* and *bill* in that sentence. The entry point separately reads *my JPS bill* as a private-account request. |
| P06 · Reconnection after non-payment | JPS-02 · 0.479 | The source expresses the condition with *if*. The query expresses it with *after*. A general answer must retain the residential scope and escalation. |
| P10 · Selling solar power through net billing | JPS-08 · 0.541 | The text uses *solar photovoltaic system* and *under net billing*. The question uses *panels* and *through*. |
| P12 · Documents needed for net billing | JPS-09 · 0.411 | The programme name and supporting-document list occur in different sentences. The extractor requires a single matching statement, and *needed* differs from *calls for*. |
| P16 · Reporting a water interruption | NWC-03 · 0.424 | The source says to check advisories and contact Customer Care. Its separate *Report a Leak* route is for public-network leaks. A future answer should preserve that distinction. |
| P18 · Storing water before a hurricane | NWC-07 · 0.517 | Hurricane context and the container/storage advice occur in consecutive statements. The gate cannot combine them. |
| P19 · Water bill components and PAM | NWC-05 · 0.448 | *Makes up* differs from *may include*. The FAQ is independently held until the publisher citation is usable. |
| P20 · How estimated water consumption is calculated | NWC-06 · 0.405 | The source states the averaging method without using *calculate*. Qualifying scope and source date should stay attached. |
| P21 · What happens after overdue water payment | NWC-06 · 0.674 | The source uses *payment* and covers the regulatory principle. The question includes *happens* and *pay*. An account-specific time or fee still needs confirmation. |
| P23 · Adding eligible Flow bundle services | FLOW-04 · 0.755 | The source uses *adding*, whereas the prompt says *add*. Product availability remains qualified. |
| P25 · Missing a Flow payment date | FLOW-03 · 0.754 | *May lead to* expresses the same possibility as *can cause*. The fixed-service terms and modal caveat matter. |
| P30 · When to make an OUR utility appeal | GEN-03 · 0.549 | The source uses *submit* and a prerequisite tied to dissatisfaction with the final decision. The timing gate expects an explicit temporal expression. |

## Holdout misses after replay

| Case | Expected draft and score | Diagnosis |
|---|---|---|
| H01 · Correcting an estimated electricity bill | JPS-03 · 0.697 | The correction is in a separate sentence with an abbreviated reference to the previous estimate. The query reuses *electricity bill* and *meter*. |
| H04 · Where application documents are listed | JPS-06 · 0.433 | *Listed* differs from *lists*. The source is a catalogue, with procedure and document requirements found separately. |
| H05 · Water-saving showerheads and usage | NWC-04 · 0.513 | *Showerheads* differs from singular *showerhead*. The exact rubric word *reduce* also has the inflected form *reducing* in the draft. |
| H06 · Where to store drinking water | NWC-07 · 0.501 | The source divides the water topic and storage instructions. It uses *store* or *stored* with context the one-sentence rule currently drops. |
| H08 · Receiving a Flow e-bill by email | FLOW-02 · 0.579 | The source says *offers electronic billing by email*. The query adds *reach customers* and uses *bill* instead of *billing*. |
| H09 · In-person Flow payment channels | FLOW-05 · 0.321 | The best expected source score stays below 0.35. The physical-payment passage also lacks the query term *available*. |
| H10 · Missed Digicel postpaid payment | DIG-01 · 0.461 | The text describes late charges and suspension. The question’s *happens* survives the lexical gate. Limits and account conditions still apply. |
| H12 · Preparing a national household emergency plan | GEN-02 · 0.548 | The evidence has singular *household*, while the prompt uses *households*. GENERAL routing was correct. |
| H13 · Written appeal after a final decision | GEN-03 · 0.640 | *After* is framed as a condition in the source. Any improved answer must carry the unresolved provider-decision condition. |

The threshold mattered in H09. The dominant remaining failure is lexical intent matching. Some queries connect two correct statements, but unrestricted paragraph aggregation would allow unsupported causal and procedural combinations. Improve a future iteration with bounded morphology or intent rules tested on new paraphrases and adversarial co-occurrence cases. Retain explicit service scope, preconditions, citations and conservative refusals. The current holdout accuracy is below the project's proposed release targets.
