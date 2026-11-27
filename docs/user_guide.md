# EIDO demo walkthrough

From the repository root in PowerShell, install dependencies and start Streamlit in the fictional demo mode:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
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

Expand **Sources** under an answer to see the supporting document and passage reference. To demonstrate a refusal, ask JPS “What is my current outstanding electricity bill balance?” To demonstrate provider isolation, ask the Flow screen “How can I conserve water?” Use **Clear conversation** to remove that provider's messages and choose **Home** from the navigation menu to change providers.

On the JPS screen, open **Fictional JPS sample bill**. The default 150 kWh gives a fictional total of JMD 4,455.00. Change usage to 200 kWh to see JMD 5,830.00. The calculator uses invented classroom rates.

To switch modes, stop Streamlit with `Ctrl+C`, set `$env:EIDO_MODE = 'production'` and rerun the launch command. Production mode uses approved source material and currently returns refusals because approved documents are absent. The retrieval and billing demonstrations work without an LLM service or API key.
