# Prototype evaluation

Run **python -B -m modules.scope_evaluation** from the workspace. The 22 labelled cases in tests/scope_evaluation_cases.json cover five supported fictional questions and paraphrases, plus absent policy evidence, account setup, payments, outage reporting, estimated bills, hurricane preparation, solar, provider mismatch, ambiguity, urgent hazards, and complex support. Both demo engines receive the same prompts, provider, corpus and evidence gate. The keyword baseline uses the original term match. The NLP version uses the existing TF-IDF and cosine ranker. Tests separately verify approved-source functionality using temporary, explicitly synthetic registry fixtures.

## Measurements

Recorded during the December 2026 activation work, Windows AMD64, Python 3.13.15. Timing is Python wall-clock time. One initial index build is measured separately. Per-request samples include corpus loading and index construction whenever the request reaches retrieval. Triage-only cases can return before loading. The results exclude network, browser and user time. See the [candidate and holdout measurements](retrieval_validation.md) for the separate official-source review.

| Measure | Keyword demo | TF-IDF demo | Production TF-IDF |
|---|---:|---:|---:|
| Fully correct supported answers | 3/5 | 5/5 | No approved supported cases |
| Partially correct supported answers | 0/5 | 0/5 | Unmeasured |
| Incorrect or missed supported answers | 2/5 | 0/5 | Unmeasured |
| Appropriate refusals, clarification or escalation | 17/17 | 17/17 | 22/22 |
| Appropriate urgent or human referrals | 4/4 | 4/4 | 4/4 |
| Sourced answers with provider match | 3/3 | 5/5 | No sourced responses |
| Unsupported answers carrying evidence | 0/17 | 0/17 | 0/22 |
| Initial index build, ms | 2.764 | 3.337 | 1.512 |
| All requests, mean / median / min / max, ms | 2.002 / 2.612 / 0.020 / 3.583 | 2.748 / 3.324 / 0.017 / 10.276 | 0.933 / 1.256 / 0.018 / 1.617 |
| Supported requests, mean / median / min / max, ms | 3.021 / 2.826 / 2.682 / 3.583 | 4.869 / 3.530 / 3.456 / 10.276 | Unmeasured |

**Accuracy and resolution.** Full credit requires the expected fictional source, scoped provider and labelled evidence fragment. Partial credit identifies the right source while missing the expected claim. The denominator is five answerable demo prompts. Resolution uses full-credit answers only. Declines, clarifications and referrals are reported separately. The air-conditioning paraphrase now passes the evidence gate at the existing threshold.

**Source reliability.** All eight combined sourced demo responses cited matching-provider fictional evidence. There were zero production provider-policy citations. Approved-source usage and citation coverage for real provider policy remain unmeasured.

**Errors.** The scenario discrepancy rate was 2/22 for keyword and 0/22 for TF-IDF in demo, and 0/22 for safe-response handling against the empty production corpus. All supported answers that were returned had citations. The regression suite separately exercises malformed PDFs, extraction issues, invalid registries, wrong-provider bills, urgent prompts and independent session isolation.

The original keyword and TF-IDF result files remain frozen. The new scoped questions and metrics assess the entry-point behaviour and broader missing-corpus coverage. Meeting safety and refusal checks with an empty corpus does not validate production accuracy.

## Proposed targets for review

| Metric | Proposed acceptance target |
|---|---|
| Accuracy of supported, approved-evidence questions | At least 85% fully correct |
| Mean supported request time | At most 3 seconds in a documented environment |
| Supported query resolution | At least 80% resolved, unsupported refusals scored separately |
| Approved-source use and factual citation coverage | 100% of applicable cases |
| Incorrect provider retrieval and customer-data isolation failures | Zero observed in the defined test set |
| Unsupported handling | At least 95% correct on a broader labelled set |
| Urgent escalation | All labelled urgent scenarios routed appropriately |

The demo comparison is small and uses fictional text. The proposed thresholds await review on a representative held-out set with approved sources.

## Customer satisfaction instrument

Ask each volunteer to choose a provider, try an ordinary topic, inspect a citation, and upload a fictional bill. Ask the participant to score each statement from **1 strongly disagree** to **5 strongly agree**.

1. I could find the right provider and task easily.
2. The answer was clear.
3. The answer helped me understand what to do next.
4. I could navigate and find the supporting evidence.
5. I understood which information came from a source and when I needed provider assistance.
6. Overall, I was satisfied with the prototype.

Optional question: What was the most confusing step? Collect no real account numbers or bills. Report the sample size and per-item response distribution or median. **Participant testing and satisfaction results are pending.**
