# Bill analysis and optional history

Open **Analyse a bill** on a provider page. Upload a text PDF or UTF-8 TXT bill. EIDO checks the issuer and file contents, then shows validated billing fields, a provider-specific bar chart, supporting evidence and a bill question box. A bill stays a single-bill analysis when there is no comparable history.

## What the charts show

The bar chart covers individually validated charges. Totals, subtotals, potentially overlapping aggregates and usage do not enter the same monetary series. Values with an unspecified currency appear separately from each confirmed currency. Credits and payments appear in a separate table. Exact amounts are available in chart tooltips and **View Supporting Bill Evidence**. Balances, due dates, dates and usage are shown as extracted. Missing information is never assigned a zero amount.

In **Historical distribution (optional)**, add an earlier bill with a matching issuer, account or service identifier, and confirmed currency. The two bills must have nonoverlapping periods. Comparable usage values require matching units, with equivalent spellings normalized. The active bill plus earlier bills produce a line chart when at least two observations exist. Choosing average usage per day accounts for differing period lengths. The histogram requires five validated observations and uses floor of the square root of the sample size for equal-width numeric bins. The last bin includes the maximum. Equal observations produce one interval.

Use the saved-period control to replace or remove an earlier bill. **Clear bill** clears the active bill, and **Clear entire bill history** clears the active bill and saved history. Replacing or removing an earlier bill clears old bill answers tied to the prior dashboard state. Provider switching and Home clear the private bill session.

Bill questions use the current upload or approved public documents, with the source shown. Historical charts are optional. Advanced statistical classifications and analytical reports are outside the final prototype.

## Manual browser acceptance

1. Launch demo mode. Check landing branding, all four provider cards, the sidebar's ability to collapse and expand, active-provider highlighting and Home. Visit each direct provider URL, refresh, and try Back and Forward.
2. On Home, open utility assistance. Ask "How can I conserve water?" Confirm the NWC fictional citation. On JPS, submit **Energy conservation** under suggested questions. Repeat with the partial keyword fallback switched on. Verify the label and citation.
3. On provider pages, try bills and payments, outage reporting, hurricane preparation and JPS solar suggestions. With the empty production registry, verify the explanation and official navigation links. Repeat with authorised indexed material once available and verify the actual excerpts.
4. Upload a synthetic TXT bill and a text PDF for each provider. Check valid fields, exact bar tooltips, currency and usage units, page or line evidence, and an amount-due question. Try a wrong-provider file, scan, corrupt file and oversized upload. Check the error and the absence of stale charts.
5. In demo JPS, turn on **Show fictional JPS usage and bills** and verify the six fictional periods and histogram. For private history, add four earlier matching bills and verify the histogram appears. Replace or remove one and verify the history and chart update. Test a duplicate, overlap, mismatched identifier and differing units.
6. Ask a synthetic fallen-wire question and a billing dispute. Verify urgent guidance goes straight to the human channels. Ask for a live outage restoration estimate and confirm no estimate is given.
7. Clear the bill, switch providers, return Home and open an independent browser session. Verify that private bill fields, charts, questions and identifiers from the original session are absent. Repeat at desktop and mobile widths.

For a quick TXT test, save these fictional lines:

    JPS
    Account number: DEMO-1042
    Billing period: 2026-11-01 to 2026-11-30
    Total amount due: JMD 145.30
    Current charges: JMD 145.30
    Energy charge: JMD 100.00
    Fuel charge: JMD 25.00
    Taxes: JMD 20.30
    Electricity consumption: 90 kWh

Make an earlier file with the same fictional identifier, a nonoverlapping October period and independently documented synthetic values. Use the November file as active. Keep these demonstration files separate from the public source directory.
