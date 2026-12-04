# EIDO retrieval optimization and production release readiness

**4 December 2026 · Branch `feature/Morgan-Contribution-development`**

The retrieval changes are ready for project review. **Defer public release.** The development set met its 85% goal, but the new frozen independent set reached 35%, below its 80% goal. Approval is a separate decision. The production registry still contains zero documents, zero passages are live, and supported production accuracy remains unmeasured.

## Checkpoint and implementation

The original working tree was preserved at `3ff5d55`. All 160 original tests passed before changes. The previous system returned complete evidence on 17/31 development questions and 4/13 previously evaluated holdout questions. All 14 former development misses had the right document in the top three at or above 0.35. The [earlier case-by-case investigation](retrieval_validation.md#development-set-misses) records their original ranks and symptoms. This round did not edit the pending source text or the previous datasets.

- **Normalization.** Production uses the same scoped TF-IDF and cosine index with case, punctuation, bounded word forms and utility phrase mappings. Examples include *light bill*, *power cut*, *water lock-off*, *light reconnection* and *AC*. Digicel+ retains its product identity in Home and provider retrieval. Generic spellings or interpretations that would erase the service scope remain explicit. The fictional pipeline retains its original tokenizer and retrieval engines.
- **Ranking and context.** The threshold is **0.35** and each lookup still selects the top three cosine matches. A small set of recognized procedural questions can retry with a focused lexical variant. Final evidence still has to satisfy the original request with its applicable conditions. Prepared summaries index one sentence once and retain links to neighbors in the same paragraph, PDF page, source and provider. A qualifying linked window can quote at most two original sentences. Independently retrieved sentences, separate paragraphs and distinct providers cannot be combined to establish one claim.
- **Response construction.** Explicit question parts are routed independently and share one lazily built index. The app returns sourced excerpts for supported parts and identifies missing parts in the same response. Each quoted sentence has its own passage identifier and source URL, original section and page. Amount, timing and causal requests retain additional checks. A higher-scoring paragraph can never supply facts by similarity alone.
- **Safety and privacy.** Urgent triage still runs before retrieval. A recognized account-identifier request in any explicit part prevents document retrieval. The public bill-extension exception permits narrowly phrased informational requests while protecting account details. The existing upload, chart, calculator, demonstration and session lifecycle were exercised by the regression suite and retained.

Prepared summaries improve evidence span control. Original PDFs and TXT documents continue to use the existing 100-word chunks with 20-word overlap and preserve PDF page references. Citation displays keep original section references for prepared summaries. This implementation does not infer arbitrary heading hierarchy from a PDF or join qualifications across pages. Exact legal scope, effective dates, units and terms still require source-level review.

## Evaluation

Run `python -B -m modules.activation_evaluation` from the repository root. Candidate evaluation uses the same routing and evidence logic with a separate in-memory index. Every cited candidate retains pending status. Full credit requires the expected source IDs and all required factual elements. Approved production answers are evaluated separately. The independent dataset has 20 supported prompts and 14 guardrails. It was written and frozen before scoring at SHA-256 `37f77fe8d8c1897deeae788d30d5c39c266fe7541a32a2e183148c1cf351b031`. The evaluator validates the exact bytes. The earlier holdout was already inspected during development and is a replay. [Frozen independent questions](../tests/retrieval_optimization_holdout.json).

| Dataset and stage | Complete | Partial | Missed | Guardrails | Matching citation references |
|---|---:|---:|---:|---:|---:|
| Development, previous evidence method | 17/31 | 0 | 14 | 12/12 at prior checkpoint | 17/17 |
| Development, optimized lookup without linked context | 28/31 | 1 | 2 | 12/12 | 30/30 |
| Development, optimized lookup with linked context | **30/31** | 1 | 0 | **12/12** | **34/34** |
| Development, limited to the 22 recommended drafts | **30/31** | 0 | 1 | **12/12** | **33/33** |
| Previous holdout, prior replay | 4/13 | 0 | 9 | 7/7 at prior checkpoint | 4/4 |
| Previous holdout, optimized replay | **11/13** | 1 | 1 | **7/7** | **13/13** |
| New independent set, previous evidence method | 1/20 | 0 | 19 | See optimized evaluation | See optimized evaluation |
| New independent set, optimized | **7/20** | 0 | 13 | **14/14** | **10/10** |

No wrong-provider response was observed in any optimized set. Reference validation checks the quote against the emitted passage and checks the URL, section, page and provider against the pending manifest. Full-answer correctness is scored separately. The independent guards included seven unsupported queries with no excerpts, two urgent escalations, two private-account requests, a live-status referral, an incorrect-provider request and one partially answerable query. That partial reply cited the JPS payment source and withheld the requested export rate. Across all sets, 33/33 empty-production guardrails passed, including six urgent cases. The separate fictional comparison remained 3/5 keyword and 5/5 TF-IDF.

In the independent run the warm candidate response mean was 2.456 ms and the median 2.008 ms. The development mean was 2.032 ms with context and 1.670 ms without it. These local measurements include routing and evidence selection and exclude file loading and network/browser time. Scoring the same development set with separate TF-IDF features for adjacent word pairs produced **26/31**, and adding within-word character trigrams produced **29/31**. Both retained the same 0.35 threshold and passed 12/12 guards. The unigram method reached **30/31** in that comparison and remains the runtime method.

### Remaining misses

| Set | Case | Findings |
|---|---|---|
| Development | P19 · Water bill components and PAM | The held draft can support the water bill portion, but the standalone definition part did not pass retrieval. With only recommended drafts the needed water-bill facts are unavailable. Keep the source on hold. |
| Previous holdout | H01 · Correcting an electricity estimate | The source discusses meter reads and corrections in successive statements. Its correction sentence leaves *electricity* implicit and the two-statement rule does not recover the complete evidence. |
| Previous holdout | H05 · Showerheads and conservation | The correct draft and quotation appeared. The unchanged exact-text rubric requires *reduce* and the quoted source says *reducing*. Scored partial. |
| Independent | I02 · Reporting a power cut | JPS-02 ranked first at 0.728. The reporting statement does not repeat the generic actor *customer*. |
| Independent | I03 · Actual meter reading following an estimate | JPS-03 ranked first at 0.783. The measurement sentence outranked the correction statement and the wording *follows* did not align with the source. |
| Independent | I04 · Renewable generators selling unused electricity | JPS-08 ranked first at 0.539. The evidence uses singular *generator*, and its qualifying conditions need to stay attached. |
| Independent | I05 · Required net-billing drawings | Best JPS-09 score was 0.337, below threshold. The programme and drawing requirements are split between statements. |
| Independent | I06 · Reducing air-conditioner runtime | JPS-04 ranked first at 0.608. The generic usage sentence outranked the timer advice and *cut down running time* was not mapped to *reducing runtime*. |
| Independent | I08 · Who to contact during a water lock-off | NWC-03 ranked first at 0.453. The water lock-off alias applied. The question uses *during* while the service notice uses *for a water interruption*. |
| Independent | I10 · Containers for water before a storm | NWC-07 ranked first at 0.394. The emergency-water and container statements are adjacent. The wording *keep* and *storm* did not establish the supported storage action. |
| Independent | I11 · Using less water in the shower | NWC-04 ranked first at 0.496. The source says *at home* and the question uses *household*. |
| Independent | I12 · Paying a Flow bill at a kiosk | FLOW-05 ranked second at 0.357. Its in-person sentence lists kiosks without repeating *bill* or *household*. |
| Independent | I13 · Who to tell about a fixed-service interruption | FLOW-03 ranked first at 0.558. *Tell* and *interrupted* did not align with *report* and *interruptions*. |
| Independent | I15 · Whether Digicel+ puts two bill sections together | DIG-02 ranked first at 0.593. The source explicitly says *separate*. The gate does not paraphrase that contrast into a yes-or-no answer. |
| Independent | I16 · What can show up on a postpaid bill | DIG-01 ranked first at 0.656. The source uses *charges beyond* where the question uses *show up* and *exceeded*. The adjacent text supplies mobile scope. |
| Independent | I18 · What belongs in a hurricane kit | GEN-02 ranked first at 0.410. The guidance uses *include* and *hurricane emergency kit*. The question adds *belongs* and *season*. |

Twelve of the 13 independent misses surfaced the expected source above threshold. The required phrases were present in the expected drafts for all 13. The independent target miss therefore reflects intent and evidence limitations more than document acquisition. A broad reduction in the threshold would address only one of these examples and would leave the other evidence restrictions in place. Keep prospective improvements tied to product scope, temporal logic and necessary qualifiers. Continue to reject unsupported fees, private account lookup, live restoration promises, and unsafe questions.

## Approval and release procedure

The machine-readable [activation manifest](../data/pending_document_metadata.json) records IDs, titles, SHA-256 values, publishers, official URLs, Jamaica scope, topics, recommendations and limitations. All 23 draft files still match their checksums. The [approval table](source_review_manifest.md) links the reviewer to every draft and official section. **22 are recommended for human review. NWC-05 remains held.** The [coverage matrix](production_coverage.md) identifies missing granular billing, reconnection and standing telecom hurricane guidance. Existing safety referrals provide official contact routes where live information is needed.

1. Obtain explicit approval for the selected draft IDs and exact SHA-256 versions. The project reviewer should record the decision, approver and date alongside the version and its supported scope.
2. Check each approved file with `Get-FileHash -Algorithm SHA256 -LiteralPath <draft-path>`. Copy the verified bytes, preserving the basename, into `data/production_knowledge_base/<scope-lowercase>/`.
3. Add only the approved entries to `data/production_document_registry.json`. Preserve recorded origin, official URL, source section, content kind and digest. Use `source_type: official_public_document`, `review_status: reviewed`, and `approval_status: approved`. The [registry contract](production_activation.md#registry-and-retrieval) specifies required fields and supported scopes.
4. Run the activation evaluator and the complete test suite. Check registered IDs, provider-local counts, cited facts and approval flags. The next application question rebuilds the index. No provider-page changes are needed to activate the authorized records.
5. Complete the [manual browser checks](production_activation.md#tests-browser-and-final-demonstration) and rerun approved-corpus evaluation with a new independent set before a public release. The current answerable production sample is **0/64**. Keep the holdout target and human source approvals distinct.

## Verification and files

All **166 automated tests** passed, including six new regressions for linked evidence, boundaries, multipart routing, privacy, qualifications and normalization. The **14/14** frozen checksums and **440/440** deterministic values matched. Dependency checks and Git diff validation passed. Browser acceptance remains open from the prior phase. Test fixtures use temporary registries and contain no real bills. No credentials, private documents or external generative services were used.

This round changed `.gitattributes`, `modules/activation_evaluation.py`, `modules/backend.py`, `modules/production_corpus.py`, `modules/production_evidence.py`, `modules/response_handler.py`, `modules/support_routing.py`, `tests/retrieval_optimization_holdout.json`, `tests/test_optimized_retrieval.py`, and the linked documentation. The final working tree has 17 tracked modifications and 64 untracked files, including earlier work. The branch remains `feature/Morgan-Contribution-development` at `3ff5d55`, 30 commits ahead of the local upstream reference. The ignored pre-scope backup still matches its recorded digest. No changes were staged, committed, pushed or merged.
