# Prototype limitations

- The fixture contains four fictional passages and the frozen evaluation contains 20 questions. Only one passage per provider is available, so top-k ranking is exercised primarily in synthetic regression tests.
- The threshold and lexical normalization were developed with visibility into this dataset. A separate labelled set and a larger approved corpus are needed to measure generalization, refusal performance and latency under representative conditions.
- Lexical coverage and account detection are conservative rules. They can reject supported paraphrases and can mistake shared topical words for an answer. Extractive output limits claims to source text, and it can still select an irrelevant excerpt. Each turn is evaluated independently.
- Production needs reviewed, approved source documents. Live outages, private account lookups, actual JPS tariff calculations and LLM integration are outside the prototype's current capabilities.
- The Streamlit path rebuilds indexes on submission so registry changes take effect without restarting the app. The reported retrieval latency measures scoring with prebuilt indexes and excludes registry loading, indexing and response construction.
- Streamlit AppTest exercises provider navigation and widget interactions headlessly. Browser-specific appearance, including the floating popover layout and remote logo loading, still needs a visual check on the presentation machine.
