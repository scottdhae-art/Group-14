# Document approval and data handling

The frozen M2 registry is `data/document_registry.json`. Its original loader, documents, and evaluation results are retained. Production uses `data/production_document_registry.json` and provider folders under `data/production_knowledge_base/`. Production verifies eligibility before extraction and confines files to their provider directory.

| Runtime mode | Eligible data |
| --- | --- |
| `production` | Public documents with `source_type=official_public_document`, `review_status=reviewed` and `approval_status=approved`. The production registry starts empty. |
| `demo` | Registered documents marked `test_only` with source type `fictional_test` or `fictional_demo`. Each provider currently has one fictional test passage. |

`EIDO_MODE` selects a mode for the server process. Users can switch provider routes in that process. Chat history is stored in Streamlit session state under separate provider and mode keys and can be cleared from the chat. The backend uses local files and has no customer account connection, external model or chat-history store. The existing branding images on the Streamlit pages can load from external image hosts in the browser.

The fictional passages cover electricity conservation and air conditioning for JPS, water conservation for NWC, broadband troubleshooting for Flow, and mobile data troubleshooting for Digicel. Their registry URLs are empty. The UI identifies each excerpt by its title, filename, page and passage ID.

`data/demo/sample_jps_bill.json` holds a separate fictional JMD bill fixture. It is read by the calculator and is outside the retrieval corpus. The sample has a JMD 25.00/kWh energy rate, a JMD 300.00 fixed charge and 10% sample tax. The calculator rounds the energy charge and fixed charge to cents, adds them for the subtotal, rounds the tax on the subtotal to cents, and adds tax for the total. Currency rounds half up.

Uploads are processed in memory. The stored analysis contains allowlisted billing fields and their evidence. Account IDs, contact details and arbitrary surrounding text are excluded from extraction, summaries and retrieval. The app keeps bill answers without saving the raw question text to bill history. Recognized account-specific public prompts are replaced with a placeholder. On clear, replacement, provider change or Home, the app drops the analysis and releases the active upload from the pinned Streamlit runtime's in-memory file manager.

Use fictional material during development. Keep customer bills outside the repository and the production corpus. Deployment access, infrastructure logs, temporary buffer retention and transport security require verification before real bills are accepted.

The separate fictional monthly series uses six JPS periods with deliberately invented usage. It uses the original fictional fee and tax assumptions to calculate and validate each amount. Fictional payment dates cover early, on-time, late and outstanding patterns, and the contact marker is nondialable. The demo toggle exposes charts and payment state only. For private histories, a session-keyed digest matches labelled identifiers and the raw labels stay out of chart and evidence data. Provider changes and Home clear those records and the matching key.
