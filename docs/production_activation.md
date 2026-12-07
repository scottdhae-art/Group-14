# EIDO production knowledge base activation report

**4 December 2026 · Branch `feature/Morgan-Contribution-development`**

See the [final retrieval optimization](retrieval_optimization.md) and [optional local Ollama integration](ollama_integration.md) for algorithm and evaluation results. The approval and activation procedure below applies to every engine.

The production retrieval path is wired across Home, JPS, NWC, Flow and Digicel. The registry contains **zero approved or registered documents**. Research yielded **23** source-linked, reviewed or held summaries outside the production index. **22** drafts are recommended for explicit human review and approval. One draft remains held until its citation can be verified. The [approval table](source_review_manifest.md) gives the exact decision and evidence for every source. The [topic matrix](production_coverage.md) records which parts of the pitch can be covered and what evidence is still missing.

## Repository and scope

The initial checkout was at `3ff5d55d79e972bee6dfb4db7c904b7e485aa034`, 30 commits ahead of the local upstream reference. The initial working tree already contained 16 modified tracked files and 29 untracked files. No changes were staged. All 150 original tests passed. The baseline integrity check matched all 14 hashes and the reproducibility check matched all 440 deterministic values. The ignored pre-scope backup `.eido-local-backups/pre-scope-20261203T232855Z-3ff5d55.zip` matched SHA-256 `69dc0f49dd7330608b33c0239993a9c3bde1b2ef2a023d89aad140c100b15368` before and after this work.

The recovered checkout still had all 23 pending drafts and the updated source manifest. Sentence segmentation and utility word-form matching had already reached 17/31 offline. The complete recovered suite passed 158 tests. This continuation verified the draft inventory and added a separate holdout, failure diagnostics, and targeted evidence and privacy regressions.

The [pitch traceability](prototype_scope.md) covers the five customer-support objectives in the available five-slide file `EIDO_Group14_5_Slide_Pitch_Aligned.pptx`. The requested `(2)` filename was absent from the available workspace and adjacent project directory. Slide equivalence with a separate copy is unverified.

## Registry and retrieval

| Field | Contract enforced for production |
|---|---|
| Root | UTF-8 JSON object with a `documents` list. The configured live file is [production_document_registry.json](../data/production_document_registry.json). |
| `document_id`, `title`, `category`, `source_origin`, `version` | Required nonblank strings for each eligible source. Document IDs must be unique across eligible records. |
| `provider` | JPS, NWC, FLOW, DIGICEL or GENERAL, case-insensitive in the registry. Use the documented uppercase spelling. |
| `filename` | Required flat name ending in `.txt` or `.pdf`, under `data/production_knowledge_base/<scope-lowercase>/`. Paths, traversal, symlink redirects and repeat names within a scope are excluded. |
| `source_type`, `review_status`, `approval_status` | The exact eligible tuple is `official_public_document`, `reviewed`, `approved`. Other records are excluded ahead of file access. Authorization remains a human project decision. |
| `source_url` | Optional for originals. If supplied, an HTTP or HTTPS URL with a hostname and no user information. Public summaries require a URL. All recommended drafts supply an official HTTPS URL. |
| `content_kind`, `source_section` | Optional `original` or `prepared_summary`. A summary requires a nonblank original heading or PDF page reference and URL. |
| `sha256` | Optional lowercase, 64-character SHA-256 for the exact approved bytes. All prepared drafts have a recorded digest. |
| Additional provenance | `jurisdiction`, `publication_date`, `revision_date`, `effective_date` and `accessed_on` are recorded in the pending metadata where known. They are review metadata. A valid source can still age out or change. |

The shared entry point is [backend.py](../modules/backend.py), around line 110. Safety, explicit provider scope and recognized private-account questions are decided before corpus loading. Home uses named providers, clear electricity/water inference, or a separate GENERAL partition for explicit national preparedness or OUR appeals. Named providers are ranked independently. A partial response labels which provider had no evidence, and provider pages enforce their own scope. The GENERAL partition is available on Home and does not mix into a provider’s corpus. Dotted provider abbreviations are recognized by [support_routing.py](../modules/support_routing.py), around line 81.

The production loader uses the existing TXT and PyMuPDF PDF extraction. It retains page, original section and other citation metadata. Original files use the legacy 100-word chunks and 20-word overlap. Prepared summaries use one complete sentence per passage. The loader filters out text with no indexable terms, detects repeated IDs and names, and keeps the first eligible copy of duplicate normalized content within a scope. Invalid approved documents affect only the associated provider. An unreadable registry produces a safe unavailable response. A usable source and a corrupt source can coexist within a provider. See [production_corpus.py](../modules/production_corpus.py), around lines 22 and 92.

Each scope gets its own TF-IDF vocabulary. The cosine threshold remains **0.35** and default depth remains **three**. The production normalizer aligns explicit utility word forms, such as applications/apply and interruption/interruptions. Extracted evidence preserves original wording. The answer gate requires a supporting statement and separately checks time and amount requests. Citation details include publisher title, document and passage IDs, URL and local page. The help UI labels summaries and points to the original section or PDF page. [Vector index](../modules/vector_retrieval.py) · [Evidence gate](../modules/response_handler.py) · [Chat citations](../components/chat_interface.py).

Streamlit rebuilds the public index on questions that reach retrieval. A changed registry, removed record or updated authorized file is visible on the next question. When a digest is declared, changed file bytes fail until re-reviewed and recorded. A Python caller that holds an `EidoBackend` instance must explicitly rebuild it. There is no shared cache for private uploads. The configured production path is independent of the four fictional TXT documents and demo-only billing records. Demo can use the partial keyword fallback. There is no external LLM.

## Sources and index counts

| Scope | Local pending TXT summaries | Offline searchable passages | Production documents | Production searchable passages |
|---|---:|---:|---:|---:|
| JPS | 9 | 30 | 0 | 0 |
| NWC | 5 | 14 | 0 | 0 |
| Flow | 4 | 13 | 0 | 0 |
| Digicel | 3 | 9 | 0 | 0 |
| General | 2 | 6 | 0 | 0 |
| Total | 23 | 72 | 0 | 0 |

The full inventory covers 33 source decisions, including all 15 original candidates and 18 supplements. Local acquisition used factual prepared text. Original public HTML and PDF sources remain linked for provenance. No original binary documents were retained. Five sources were rejected or replaced, three require clarification including the locally drafted NWC FAQ, and three are reference-only. No pending document was added to the production registry. The pending metadata pins each locally prepared TXT file by SHA-256.

Major remaining coverage gaps include itemized Flow and Digicel mobile billing, detailed NWC disconnection/reconnection conditions, mobile reconnection terms, and current provider-specific hurricane guidance for Flow and Digicel. The Ministry's application form and instructions support a bounded net-billing summary. Exact fees, capacity limits, submission/payment timing and current rates require additional confirmation. The [coverage matrix](production_coverage.md) has provider and topic detail.

## Retrieval evaluation

Run the two reports from the root:

```powershell
python -B -m modules.scope_evaluation
python -B -m modules.activation_evaluation
```

The [43-case activation reference set](../tests/production_activation_cases.json) contains 31 supported questions with expected evidence and facts, including cross-provider queries, and 12 guardrails. The pending dry run tested top-three ranking and sentence evidence outside the runtime approval path. Complete evidence improved from **9/31** with whole summaries to **15/31** with sentence passages and **17/31** with production word-form alignment. The [20-case holdout](../tests/production_activation_holdout.json) initially returned complete evidence on **3/13** supported questions. A targeted relationship fix raised the replay to **4/13**. See the [measurements and every unresolved question](retrieval_validation.md).

Every expected document for the 14 remaining reference-set misses ranked in the top three at or above 0.35. Most cases fail the lexical or single-statement evidence check. One holdout miss also scored below threshold. Broadening the gate without verifying predicates, context and scope risks unsupported answers. The former air-conditioning miss passes because the evidence explicitly relates the appliance or practice to the outcome. Separate-sentence mentions and negated or unrelated claims still decline. The [scope evaluation](scope_evaluation.md) reports comparable demo metrics.

In production, **0/44 supported questions were eligible for measurement**. Production accuracy, supported resolution, response time, citation coverage, source reliability and wrong-provider rate for approved evidence remain unmeasured. **19/19** guardrails passed against the empty registry, including four urgent hazards. The 22-scenario empty-corpus run passed 22/22 safe-response checks. Customer satisfaction remains pending real participants using the existing [feedback instrument](scope_evaluation.md#customer-satisfaction-instrument).

With controlled temporary approval fixtures, Streamlit AppTest sent each provider’s suggested billing question, rendered a source reference and verified that only the corresponding provider link appeared. Home returned independent Flow and Digicel citations for a cross-provider question and identified partial coverage when Digicel was removed. Fresh requests reflected approval and withdrawal. Other fixtures verified PDF page references, TXT extraction, separate national routing, source hashes, duplicate handling, malformed files and missing evidence.

## Contacts, safety and privacy

- Electrical danger routes to fixed advice and links to JPS and the Jamaica Fire Brigade. The Fire Brigade publishes **110**. No dispatch or live human transfer is promised. [JFB emergency services](https://jfb.gov.jm/department/ems/) · [JPS safety](https://www.jpsco.com/jps-hurricane-safety-tips/).
- Current support destinations were verified for Jamaica. Flow’s old support route returned a missing-page message. The NWC link points to the accessible publisher-hosted equivalent. Digicel now links to the Jamaica contact page with mobile and Digicel+ routes. EIDO presents links for users to open when they choose. [JPS](https://www.jpsco.com/jps-home/for-you-home-customer-centre/) · [NWC](https://w.nwcjamaica.com/customer_care.php) · [Flow](https://discoverflow.co/jamaica/support/overview) · [Digicel](https://www.digicelgroup.com/jm/en/contact).
- The Ministry referral is the official catalogue. ODPEM's accessible preparedness guidance replaces the scanned poster as the national referral. OUR appeals are routed to its public appeals page. [Ministry](https://www.mset.gov.jm/document-category/net-billing/) · [ODPEM](https://www.odpem.org.jm/general-safety-tips/) · [OUR](https://our.org.jm/consumer-information/appeals-process/).
- Private bills remain session-scoped under a separate upload, validation and evidence path. Provider switch and Home clear the private session scope. Tested upload safeguards include issuer checks, invalid-file handling, redacted excerpts, raw upload-buffer removal and independent sessions. Recognizable private public-chat prompts are masked in history. The public loader never processes private uploads or fictional billing records. [Bill scope and clearing](../components/bill_upload.py) · [Session isolation tests](../tests/test_provider_workflow.py).
- Deployment verification is outstanding for HTTPS, access controls where required, session routing across workers, upload/request limits, security patching, log redaction, retention and host-level memory or crash-dump policies. Operational chat text should contain no personal data. Host private-bill demonstrations with synthetic files only until deployment checks are complete.

## Tests, browser and final demonstration

All **160** tests passed with `python -B -m unittest discover -s tests`. The separate activation suite passed **10/10**. The baseline check passed **14/14** hashes, and the original experiment reproduced **440/440** values. `python -B -m pip check`, `git diff --check` and `git diff --cached --check` passed. The installed runtime used Streamlit 1.65.0 and PyMuPDF 2.0. Git reported Windows line-ending conversion warnings on some tracked files. The pending TXT drafts are pinned to LF for their checksums.

Loopback health responded successfully to the browser test. Browser acceptance remains pending. The headless Chrome renderer closed/reset the DevTools connection before DOM verification. The alternate DOM dump failed at GPU process startup, and the independent in-process GPU retry timed out. Streamlit AppTest completed the application checks above.

1. Use the [launch commands](user_guide.md) in production mode. On Home, open utility assistance. Ask about an emergency kit, then ask how to pay a bill for both Flow and NWC. In the current empty mode, expect an explanation and current official referrals. After authorized activation, rerun the same tests and inspect the GENERAL reference and the separate provider headings and evidence.
2. On each of the four provider screens, choose **Bills & payments** and click **Ask suggested question**. In a populated environment verify the correct provider’s source, original heading or page and publisher link. From NWC, ask about a Flow service interruption and confirm the scope redirect. Ask an unknown topic, a billing dispute, a fallen-wire question and a restoration-time question. Verify absence of evidence where appropriate, verified referrals and no predicted restoration.
3. Follow the [manual chart and upload steps](bill_analytics.md#manual-browser-acceptance) with synthetic PDF and TXT bills for every provider. Verify issuer, summary, bar tooltips, amount-due evidence, history at two observations and histogram at five. Replace the active bill, remove a historical bill, clear the bill and the history, and confirm the visuals update. Check wrong-provider and invalid files.
4. Switch providers in the sidebar, return Home, use Back and Forward and check a separate browser profile. Confirm old private bill details never appear in another provider or Home. Compare desktop and 390 px mobile layouts, including the chat trigger, scroll direction, cards, sidebar, charge tooltip and citations.
5. Restart in demo mode. Show the energy-conservation suggestion and air-conditioning paraphrase, then compare the keyword fallback label and citations. Show the fictional JPS calculator and demo billing history, including the conditional histogram. Return to production to show official navigation and the separate approval gate.

## Changed files and next actions

- Retrieval and provenance. `config.py`, `modules/backend.py`, `modules/production_corpus.py`, `modules/vector_retrieval.py`, `modules/response_handler.py`, `modules/support_routing.py` and `components/chat_interface.py`.
- Pending data. `data/pending_document_metadata.json`, [23 source TXT files](source_review_manifest.md), and `.gitattributes` for stable reviewed TXT bytes.
- Verification. `modules/activation_evaluation.py`, `tests/production_activation_cases.json`, `tests/production_activation_holdout.json`, and `tests/test_production_activation.py`.
- Documentation. `README.md`, `docs/architecture.md`, `docs/sources.md`, `docs/source_review_manifest.md`, `docs/scope_evaluation.md`, `docs/production_coverage.md`, `docs/retrieval_validation.md`, `docs/user_guide.md`, and this report.

The final working tree has **17 tracked modifications, 60 untracked files and zero staged changes**, including work present at the outset. The branch remains at `3ff5d55`, 30 commits ahead of its local upstream reference.

The approval manifest identifies the decisions by draft ID and SHA-256. After explicit authorization, copy only the selected files into their production scope folders without altering bytes. Transfer the corresponding source fields into the live registry, apply the required eligibility tuple, and run the two evaluation reports and automated suite. Compare per-scope counts against the authorized records and check sample citations in a browser. If a source must be withdrawn, remove its registry record and verify that the next question no longer cites it. Neither review nor registration requires edits to the provider pages. The held NWC citation, improved paraphrase coverage, full browser acceptance and approved-evidence performance remain open. No staging, commit, push or merge was performed.
