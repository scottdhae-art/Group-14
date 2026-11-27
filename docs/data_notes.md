# Document approval and data handling

The registry is `data/document_registry.json`. The existing loader validates each registry record and reads its exact TXT or PDF file from the provider's folder before passing document metadata to the passage splitter. The original loader, registry, demonstration documents and approval controls remain part of the frozen M2 experiment.

| Runtime mode | Eligible data |
| --- | --- |
| `production` | Registered documents marked `approved` with source type `official_public_document`. The current registry yields an empty index. |
| `demo` | Registered documents marked `test_only` with source type `fictional_test` or `fictional_demo`. Each provider currently has one fictional test passage. |

`EIDO_MODE` selects a mode for the server process. Users can switch provider routes in that process. Chat history is stored in Streamlit session state under separate provider and mode keys and can be cleared from the chat. The backend uses local files and has no customer account connection, external model or chat-history store. The existing branding images on the Streamlit pages can load from external image hosts in the browser.

The fictional passages cover electricity conservation and air conditioning for JPS, water conservation for NWC, broadband troubleshooting for Flow, and mobile data troubleshooting for Digicel. Their registry URLs are empty. The UI identifies each excerpt by its title, filename, page and passage ID.

`data/demo/sample_jps_bill.json` holds a separate fictional JMD bill fixture. It is read by the calculator and is outside the retrieval corpus. The sample has a JMD 25.00/kWh energy rate, a JMD 300.00 fixed charge and 10% sample tax. The calculator rounds the energy charge and fixed charge to cents, adds them for the subtotal, rounds the tax on the subtotal to cents, and adds tax for the total. Currency rounds half up.
