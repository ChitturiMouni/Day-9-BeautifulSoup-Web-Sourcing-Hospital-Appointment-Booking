# Design Notes

- BeautifulSoup parses semantic `<table>`, `<tr>`, `<th>`, and `<td>` elements rather than relying on fragile screen positions.
- Pandas stores extracted tables as DataFrames and writes CSV output.
- The scraper accepts only HTTPS URLs on an explicit configured domain allow-list.
- Network access uses a timeout, a descriptive user agent, and one target per manual run. Respect each portal's robots.txt, terms of use, access restrictions, and published rate limits.
- Tests use a local HTML fixture and mocked HTTP sessions; they do not send requests to a live hospital website.
- `config.json` keeps the target URL, domain allow-list, timeout, and output path outside source code.
