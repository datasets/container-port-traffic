# Provenance

- `US_ContPortThroughput.7z`: UN Trade and Development (UNCTAD) Data Hub, Container port throughput, annual (analytical), as downloaded. URL: https://unctadstat-api.unctad.org/bulkdownload/US.ContPortThroughput/US_ContPortThroughput . First retrieved 23 December 2026; UNCTAD's table metadata gives "lastUpdated" 2026-04-14. sha256 at first retrieval: 8cfa4e3b3c1ab5eff46d1d0280c08830169c46f4f29a0476ada9a62cff8a1511 . `sources.json` holds the date, size and sha256 of the copy now here (the refresh job replaces both).
- `unctad-terms.html`: https://unctadstat.unctad.org/EN/About.html , retrieved 23 December 2026.

Terms, quoted: "All materials provided on this website are copyrighted under the Creative Commons Attribution 3.0 IGO license." and "All data and metadata provided on the UNCTAD Data Hub may be copied freely, duplicated and further distributed provided that United Nations Trade and Development Data Hub is cited as the source."

Access: unctadstat.unctad.org/robots.txt does not bar the pages used; the API host has no robots.txt (404). No login, consent box or key.

Cross-check, 23 December 2026: all 1,822 country-year figures shared with the World Bank's copy (IS.SHP.GOOD.TU, https://api.worldbank.org/v2/country/all/indicator/IS.SHP.GOOD.TU) are identical.

Population used in the README: World Bank SP.POP.TOTL, 2024: Singapore 6,036,860; United States 340,003,797.
