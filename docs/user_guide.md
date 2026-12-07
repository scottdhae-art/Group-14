# EIDO demo walkthrough

From the repository root in PowerShell, install dependencies and start Streamlit in the fictional demo mode:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-runtime.txt
$env:EIDO_MODE = 'demo'
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address=127.0.0.1
```

Open `http://127.0.0.1:8501` and choose a provider. Open the floating chat bubble and try the corresponding sample question.

| Provider | Question |
| --- | --- |
| JPS | How can I reduce my electricity consumption? |
| NWC | How can I conserve water? |
| Flow | What should I check if my internet stops working? |
| Digicel | How can I troubleshoot mobile data problems? |

Expand **Sources** under an answer to see the supporting document and passage reference. To demonstrate a refusal, ask JPS “What is my current outstanding electricity bill balance?” To demonstrate provider isolation, ask the Flow screen “How can I conserve water?” Use **Clear conversation** to remove that provider's messages. Use the collapsible sidebar to select a different provider or return **Home**.

On the JPS screen, open **Fictional JPS sample bill**. The default 150 kWh gives a fictional total of JMD 4,455.00. Change usage to 200 kWh to see JMD 5,830.00. The calculator uses invented classroom rates.

## Launch production locally

Stop the demo with `Ctrl+C`, then launch in production mode from the repository root:

```powershell
$env:EIDO_MODE = 'production'
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address=127.0.0.1
```

Open `http://127.0.0.1:8501`. The current production registry is empty. Provider questions without eligible evidence receive a refusal or an official referral. Urgent hazards receive fixed guidance. Bill analysis still works with a synthetic upload. Follow the [activation procedure](production_activation.md#registry-and-retrieval) after authorized approval and the [browser checks](production_activation.md#tests-browser-and-final-demonstration) before the final demonstration.

To demonstrate optional local generation, install and verify Ollama using the [local AI walkthrough](ollama_integration.md) and set `EIDO_AI_MODE` to `qwen` or `hybrid` before launch. Use `EIDO_MODE='demo'` for sourced fictional examples while the production registry is empty. The answer caption identifies the engine that actually produced the response.

## Analyse a synthetic bill

1. Choose a provider, then open **Analyse a bill**.
2. Upload a text PDF or UTF-8 TXT file with a clear issuer heading and labelled billing lines. The limit is 10 MB, 25 PDF pages and 120,000 extracted characters. Locked PDFs and scans without readable text need a text export.
3. Review **Bill summary**, then open **View Supporting Bill Evidence** for page or line references. Missing fields show as **Not found**. Conflicting or unreadable values show as **Ambiguous**.
4. Use **Ask about this bill** for a question such as “What is the total amount due?” Expand **Bill answer sources** to see its evidence. Policy questions use the approved public corpus. For documented taxes and service fees in the same explicit currency, try “Add taxes and service fees.”
5. Upload a replacement or choose **Clear bill** to remove the active analysis and its answer history. Switching providers and returning Home also clear the bill.

Use **Historical distribution (optional)** for earlier bills with the same fictional account or service identifier, explicit currency and nonoverlapping billing periods. A histogram becomes available at five comparable observations. The [bill walkthrough](bill_analytics.md) covers chart and evidence checks.

## Five-minute pitch walkthrough

1. Start on Home and choose a provider. Open utility assistance on Home for a general question, or use the sidebar to try a separate provider.
2. In demo mode, choose **Energy conservation** under JPS suggested questions, then open the fictional source. Ask NWC how to conserve water.
3. Try bills and payments, outages, hurricane preparation and solar. The app can show official referral links while approved policy documents are pending. Use the available sourced demonstration for retrieval and show the [review manifest](source_review_manifest.md) for the outstanding policy content.
4. Upload the sample fictional bill and inspect the summary, bar chart, and supporting evidence. Ask for the amount due. In JPS demo mode, open the separate fictional monthly series to show the histogram.
5. Ask a fallen-wire question to show immediate escalation and ask an unrelated question to show refusal. Turn on **Keyword fallback · partial demonstration** and repeat the conservation question. Show the [measured comparison](scope_evaluation.md). Local TF-IDF works with locally available source files.

For a TXT smoke test, create a local UTF-8 file with the fictional lines below. Substitute the provider heading when testing another page.

```text
JPS
Current charges: JMD 100.10
Total amount due: JMD 120.30
Payment due date: 2026-12-18
Taxes: JMD 10.10
Service fees: JMD 2.20
```
