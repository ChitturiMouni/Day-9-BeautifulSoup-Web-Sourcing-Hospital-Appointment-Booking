# Trade-offs and Security Notes

- Only public, non-authenticated pages should be sourced. Do not bypass logins, CAPTCHAs, access controls, or anti-bot protections.
- Extract only public structural information such as department names, published OPD days, timings, and room labels.
- Never scrape patient names, appointment records, phone numbers, medical records, tokens, or other personal/sensitive information.
- Public schedules can change. Extracted data is a snapshot and must be checked against the official hospital portal before use.
- Some sites render tables with JavaScript or provide PDFs instead of HTML tables; this basic parser will not extract those sources.
- Use conservative request rates and follow the portal's published policies. This educational project makes a single request per run and does not crawl links.
