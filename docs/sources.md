# Production sources

The production registry has zero documents. The [source approval manifest](source_review_manifest.md) records findings for 33 original and supplemental sources. The [pending metadata](../data/pending_document_metadata.json) identifies 23 local summaries, including one held FAQ draft. Only explicit project authorization permits production registration. See the [topic coverage matrix](production_coverage.md).

The activation report documents the [registry contract and approval steps](production_activation.md#registry-and-retrieval). Put eligible originals or prepared summaries in `data/production_knowledge_base/<scope-lowercase>/` only after authorization. Pending summaries and metadata stay in `data/pending_knowledge_base/` and `data/pending_document_metadata.json`. The public index reads only the production manifest and its registered files.

## Local inventory

| Relative path | Format and provider | Topic and provenance | Status |
|---|---|---|---|
| data/knowledge_base/jps/sample_jps_energy.txt | UTF-8 TXT, JPS | Energy usage and conservation, fictional classroom material | Test only, extractable, indexed in demo |
| data/knowledge_base/nwc/sample_nwc_water.txt | UTF-8 TXT, NWC | Water conservation, fictional classroom material | Test only, extractable, indexed in demo |
| data/knowledge_base/flow/sample_flow_service.txt | UTF-8 TXT, Flow | Broadband troubleshooting, fictional classroom material | Test only, extractable, indexed in demo |
| data/knowledge_base/digicel/sample_digicel_service.txt | UTF-8 TXT, Digicel | Mobile data troubleshooting, fictional classroom material | Test only, extractable, indexed in demo |
| data/demo/sample_jps_bill.json | JSON, fictional JPS | Sample calculator inputs | Demo only, validated by calculator, outside all indexes |
| data/demo/fictional_customer_bills.json | JSON, fictional JPS | Six simulated billing and payment periods | Demo only, validated by demo loader, outside all indexes |

The four fictional sources have no public origin URL or publication date and carry registry version 1.0. They model Jamaican providers for the classroom. The simulated customer dataset uses a training identifier, fictional name, a placeholder address and a nondialable contact marker. Private uploads remain temporary and separate from public and fictional data.

The help interface uses official navigation links for human support. Open the relevant provider’s current support endpoint. [JPS customer care](https://www.jpsco.com/jps-home/for-you-home-customer-centre/) · [NWC customer care](https://w.nwcjamaica.com/customer_care.php) · [Flow Jamaica support overview](https://discoverflow.co/jamaica/support/overview) · [Digicel Jamaica contact](https://www.digicelgroup.com/jm/en/contact).
