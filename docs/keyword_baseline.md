# EIDO — Keyword Retrieval Baseline

## 1. Project Information

- Project: EIDO — Smart Utility Assistant
- Group: Group 14
- Development component: Backend and Information Retrieval
- Development milestone: M2
- Algorithm: Keyword-based retrieval
- Experiment date: November 26, 2026
- Development status: Implemented and tested

## 2. Purpose

The keyword retrieval baseline was developed to establish
an initial performance benchmark for EIDO's information
retrieval system.

Rather than immediately implementing TF-IDF and cosine
similarity, we first developed a simpler retrieval algorithm
to establish measurable performance and identify weaknesses
that subsequent development could address.

The baseline provides a controlled reference for comparing
future retrieval algorithms.

## 3. Experimental Objectives

The objectives of this experiment were to:

1. Evaluate keyword-based information retrieval.
2. Verify provider-specific document filtering.
3. Measure relevant passage retrieval performance.
4. Identify inappropriate retrieval behaviour.
5. Evaluate retrieval latency.
6. Establish a reproducible experimental benchmark.
7. Preserve results for future algorithm comparisons.

## 4. Knowledge Base

The experimental knowledge base contains four fictional
test documents representing the following utility providers:

| Provider | Document | Subject |
|---|---|---|
| JPS | sample_jps_energy.txt | Energy conservation |
| NWC | sample_nwc_water.txt | Water conservation |
| Flow | sample_flow_service.txt | Broadband troubleshooting |
| Digicel | sample_digicel_service.txt | Mobile data troubleshooting |

These documents are explicitly identified as fictional
software-testing resources.

They do not represent official provider policies and are
excluded from production document retrieval.

The experimental corpus contains four searchable passages.

## 5. Retrieval Methodology

The keyword retrieval pipeline consists of the following
processing stages:

1. Load registered experimental documents.
2. Extract document text.
3. Divide documents into searchable passages.
4. Preserve document and provider metadata.
5. Preprocess the user's question.
6. Preprocess passage text.
7. Filter passages by the selected utility provider.
8. Calculate keyword relevance scores.
9. Rank relevant passages.
10. Return the highest-ranked passages.

### 5.1 Text Preprocessing

Text preprocessing converts input into lowercase word
tokens and removes punctuation through tokenisation.

Numerical tokens are retained.

This establishes a consistent representation of questions
and document passages.

### 5.2 Keyword Relevance Scoring

The keyword baseline calculates relevance using the
proportion of unique question tokens appearing within
a passage.

The relevance score is calculated as:

Score = Number of matching unique question tokens /
        Total number of unique question tokens

Scores range from 0 to 1.

A higher score indicates greater lexical overlap between
the question and the passage.

### 5.3 Provider Filtering

Retrieval is restricted to documents associated with
the utility provider selected by the user.

This prevents documents belonging to unrelated providers
from being returned directly by the retrieval engine.

Provider filtering does not independently establish
whether a question is answerable.

## 6. Evaluation Dataset

The evaluation dataset consists of 20 prepared questions.

| Question classification | Count |
|---|---:|
| Answerable questions | 12 |
| Questions requiring decline | 8 |
| Total | 20 |

Each question includes an expected action and relevant
passage identifiers where applicable.

The evaluation dataset is stored in:

tests/test_questions.json

## 7. Evaluation Metrics

The following information retrieval metrics were used:

### Precision@K

Measures the number of relevant passages retrieved
within the first K positions, divided by K.

### Recall@K

Measures the proportion of known relevant passages
retrieved within the first K positions.

### Hit Rate@K

Measures the proportion of answerable questions for
which at least one relevant passage was retrieved
within the first K positions.

### Mean Reciprocal Rank (MRR)

Measures how early the first relevant passage appears
within the ranked retrieval results.

### Cross-Provider Leakage Rate

Measures the proportion of evaluated questions that
returned passages belonging to an incorrect provider.

### Unsupported Retrieval Rate

Measures the proportion of questions requiring decline
for which the retrieval engine nevertheless returned
one or more passages.

### Retrieval Latency

Measures the execution time associated with retrieval.

Latency is dependent on the execution environment and
may vary between experimental runs.

## 8. Experimental Results

The keyword retrieval baseline produced the following
results using a top-K value of 3.

| Metric | Result |
|---|---:|
| Precision@1 | 0.916667 |
| Precision@3 | 0.305556 |
| Recall@1 | 0.916667 |
| Recall@3 | 0.916667 |
| Hit Rate@1 | 0.916667 |
| Hit Rate@3 | 0.916667 |
| MRR@3 | 0.916667 |
| Cross-provider leakage count | 0 |
| Cross-provider leakage rate | 0.000000 |
| Unsupported retrieval count | 6 |
| Unsupported retrieval rate | 0.750000 |

The retrieval engine successfully identified relevant
passages for 11 of the 12 answerable questions.

However, it returned passages for six of the eight
questions that should ultimately receive a decline
response.

These results describe retrieval performance rather
than final customer-facing answer accuracy.

## 9. Provider-Specific Performance

| Provider | Hit Rate@1 | Unsupported Retrieval Rate | Leakage Count |
|---|---:|---:|---:|
| JPS | 100% | 50% | 0 |
| NWC | 100% | 100% | 0 |
| Flow | 66.67% | 100% | 0 |
| Digicel | 100% | 50% | 0 |

Provider isolation operated successfully across all
20 experimental questions.

However, provider filtering alone was insufficient
to prevent inappropriate retrieval.

## 10. Retrieval Error Analysis

### 10.1 Vocabulary Mismatch

One answerable Flow question failed to retrieve its
relevant passage:

Question ID: FLOW-Q03

Question:

"What basic steps can I take when I cannot get
online at home?"

Highest relevance score: 0.0

The question used vocabulary that did not sufficiently
overlap with the corresponding knowledge-base passage.

This demonstrates a limitation of exact keyword matching.

### 10.2 Unsupported Retrieval

Six unsupported questions returned passages.

| Question ID | Highest Score |
|---|---:|
| JPS-Q04 | 0.2500 |
| NWC-Q04 | 0.1250 |
| NWC-Q05 | 0.1429 |
| FLOW-Q04 | 0.3000 |
| FLOW-Q05 | 0.2222 |
| DIGICEL-Q04 | 0.1250 |

These results demonstrate that lexical overlap does
not necessarily establish answerability.

### 10.3 Correct Non-Retrieval

Two unsupported questions returned no passages:

- JPS-Q05
- DIGICEL-Q05

### 10.4 Relevance Score Overlap

Supported and unsupported questions demonstrated
overlapping relevance scores.

Consequently, a relevance threshold cannot be selected
solely by examining unsupported question scores.

Threshold selection requires balancing successful
retrieval against inappropriate retrieval.

## 11. Automated Testing

The backend regression suite contains 77 automated tests.

| Testing Component | Tests |
|---|---:|
| Document processing | 14 |
| Keyword retrieval | 25 |
| Evaluation metrics | 12 |
| Evaluation runner | 14 |
| CSV export | 12 |
| Total | 77 |

All 77 tests passed during local execution.

The tests verify functional behaviour, mathematical
correctness, provider isolation, evaluation execution
and experimental results export.

Passing automated tests does not establish that the
application is production-ready.

## 12. Experimental Results Preservation

The original experimental results are stored in:

- tests/results/keyword_baseline_results.csv
- tests/results/keyword_baseline_summary.csv

File integrity information is stored in:

- tests/results/keyword_baseline_manifest.json

The baseline integrity module uses SHA-256 checksums
to detect modifications to recorded experimental files.

Initial integrity verification produced:

- Total recorded files: 14
- Verified files: 14
- Modified files: 0
- Missing files: 0
- Integrity verification: PASSED

The original baseline source version must also be
preserved through Git version control.

## 13. Experimental Limitations

The keyword baseline has the following limitations:

1. Exact keyword matching is sensitive to vocabulary
   differences and alternative expressions.

2. Common words can contribute to relevance scores
   without providing meaningful evidence.

3. Keyword relevance does not independently establish
   whether a question can be answered.

4. The experimental corpus contains only four fictional
   documents.

5. The evaluation dataset contains only 20 questions.

6. Each provider has only one experimental passage,
   limiting the evaluation of passage ranking.

7. Precision@3 is affected by the limited number of
   available passages.

8. Retrieval performance has not been validated against
   a complete production knowledge base.

9. The current experiment does not evaluate final
   response accuracy or hallucination prevention.

10. Latency measurements are dependent on hardware
    and execution conditions.

11. SHA-256 checksums detect file modifications but
    do not prevent deliberate tampering.

## 14. Justification for TF-IDF

Term Frequency-Inverse Document Frequency (TF-IDF)
will be introduced to improve the representation of
questions and document passages.

Unlike simple keyword coverage, TF-IDF assigns
different weights to terms according to their
frequency and importance within the corpus.

Cosine similarity will subsequently be used to
measure similarity between question vectors and
document passage vectors.

The expected benefits include:

- More informative term weighting.
- Reduced influence of common vocabulary.
- Improved passage relevance ranking.
- More meaningful similarity measurements.
- A stronger foundation for relevance thresholding.

These are expected benefits and must be verified
experimentally.

TF-IDF remains a lexical retrieval technique and
does not automatically understand synonyms,
context or semantic meaning.

## 15. Future Comparative Evaluation

The TF-IDF retrieval engine will initially be evaluated
using the same experimental corpus and question dataset.

| Metric | Keyword Baseline | TF-IDF + Cosine |
|---|---:|---|
| Precision@1 | 0.916667 | Pending |
| Precision@3 | 0.305556 | Pending |
| Recall@1 | 0.916667 | Pending |
| Recall@3 | 0.916667 | Pending |
| Hit Rate@1 | 0.916667 | Pending |
| MRR@3 | 0.916667 | Pending |
| Provider Leakage Rate | 0.000000 | Pending |
| Unsupported Retrieval Rate | 0.750000 | Pending |

A separate validation dataset should subsequently be
used to assess relevance threshold performance and
reduce evaluation bias.

## 16. Conclusion

The keyword retrieval baseline establishes a functional
and measurable foundation for EIDO's information
retrieval architecture.

The experiment demonstrated strong initial retrieval
performance for answerable questions and successful
provider isolation.

However, vocabulary mismatch and inappropriate retrieval
remain significant limitations.

These findings provide the technical justification
for implementing TF-IDF, cosine similarity and
relevance-based refusal mechanisms in subsequent
development milestones.