# What Daily Closing Data Can and Cannot Sharpen: Out-of-Sample Interval Calibration, Variance Saturation, and E-Process Detection Horizons

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25153591.svg)](https://doi.org/10.5281/zenodo.25153591)

**Wenfeng Huang** · ORCID [0009-0002-6075-9476](https://orcid.org/0009-0002-6075-9476) · Working paper, December 2026 · <https://vincenthuang.me>

Zenodo archive: [doi:10.5281/zenodo.25153591](https://doi.org/10.5281/zenodo.25153591) (concept DOI; always resolves to the latest archived version) · Preprint: [SSRN 7820559](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7820559)

This repository contains the LaTeX source, figures, tables and table/figure scripts for the working paper. The compiled paper is `main.pdf`.

## Abstract

Using only daily closing data—S&P 500 index levels from 1975, Cboe implied-volatility indices from 1990, FRED macro-financial series and a licensed gold ETF series—we run three strictly out-of-sample experiments on non-overlapping windows. (I) Gaussian intervals scaled by implied volatility over-cover: at nominal 80% the 5-day interval covers 0.9016 and the 20-day interval 0.9396. Expanding-window conformal rescaling restores nominal coverage with intervals 71.3%–80.0% as wide and improves the mean Winkler score by 3.54%–12.29%, with bootstrap intervals excluding zero. (II) Implied variance exceeds subsequent realized variance on 85.04% of days at 20 days and 79.89% at 5 days, yet a constant discount fails in stress. A one-parameter saturating discount beats the constant discount at 5 days on the long track (QLIKE gain 0.0186, 95% CI [0.0044, 0.0356]); at 20 days no model reliably beats raw VIX. (III) A pre-registered 20-day gold-direction model has a Brier skill score of 0.0003, and none of eleven structural variants improves upon it. Using an exact, untruncated per-window bound on paired Winkler differences, we show that confirming the interval gains prospectively with an e-process would take a median 6.48–8.46 years at 5 days (16.38–32.09 years conservatively) and 12.78–29.52 years at 20 days. Offline statistical significance and prospective verifiability are distinct objects.

## Main findings

| Target | What daily closing data deliver | Key number |
|---|---|---|
| Return intervals (5 and 20 days) | Conformal rescaling of implied-volatility intervals restores nominal coverage with narrower intervals | Widths 71.3%–80.0% of the Gaussian benchmark; mean Winkler score 3.54%–12.29% lower |
| Realized variance level | A saturating discount of implied variance helps at 5 days; raw VIX is hard to beat at 20 days | S1_sat vs constant discount, 1A at 5 days: QLIKE gain 0.0186 [0.0044, 0.0356] |
| 20-day gold direction | Not predictable with real rates, the dollar and momentum | Registered model BSS 0.0003; no structural variant does better |
| Forward verification | An exact predictable bound removes truncation bias from betting e-processes, but confirmation is slow | Median 6.48–8.46 years (5 days), 12.78–29.52 years (20 days) to reach E ≥ 40 |

Experiments I and II are exploratory or post hoc; only the gold-direction model (F-direction v2) was pre-registered. See Section 3 of the paper for the full disclosure.

## Repository layout

```
main.tex            LaTeX source of the paper
main.pdf            compiled paper
references.bib      bibliography (checked against Crossref and arXiv metadata)
tables/             nine booktabs tables (tab1–tab5, tabA1–tabA4), generated
figures/            three vector figures (PDF), generated
scripts/
  extract_data.py   reads the project's result files and writes the aggregate extract
  data.json         aggregate extract used by every table and figure
  make_tables.py    writes tables/*.tex from data.json (Python standard library only)
  make_figures.py   writes figures/*.pdf, plus 300 dpi PNG copies in a local preview/ folder (not tracked), from data.json (needs matplotlib)
CITATION.cff        citation metadata (read by GitHub and Zenodo)
LICENSE             CC BY 4.0 (paper, figures, tables, aggregate data)
LICENSE-CODE        MIT (code in scripts/)
```

## Rebuilding

```bash
python3 -B scripts/make_tables.py scripts/data.json tables
python3 -B scripts/make_figures.py scripts/data.json figures preview
tectonic main.tex
```

`make_figures.py` needs matplotlib. The paper was built with Tectonic 0.17 (XeTeX engine, BibTeX run automatically). The preamble also contains a pdfLaTeX branch, which has not been test-compiled.

## Data sources and licensing

- **Cboe** daily index histories for SPX, VIX, VIX9D and VIX3M (public files from `cdn.cboe.com`), plus Cboe VX futures settlements.
- **FRED** series DFII10, DTWEXBGS, T10YIE and THREEFYTP10.
- **GLD** (gold ETF) adjusted closes from Tiingo, used under a licence that does not permit redistribution. GLD prices were held in memory only during the experiments.

This repository contains **no price or return series**. `scripts/data.json` holds only aggregate statistics (means, coverages, bootstrap intervals, detection horizons, fitted parameters), sample sizes, dates and input digests. `extract_data.py` documents how that extract was built from the result files in the project repository (`research/r47`, `r56`, `r57`, `r62`); those result files store the full double-precision values behind every number in the paper. Reproducing the experiments themselves requires the public Cboe and FRED files and, for the gold experiment, your own licensed GLD data; Appendix B of the paper describes the protocol.

## License (dual licensing)

- **Paper, figures, tables and aggregate data** — `main.tex`, `main.pdf`, `references.bib`, `figures/`, `tables/`, `scripts/data.json` and this README — are licensed under the [Creative Commons Attribution 4.0 International License (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). See [`LICENSE`](LICENSE).
- **Code** — the Python scripts in `scripts/` (`extract_data.py`, `make_tables.py`, `make_figures.py`) — is licensed under the MIT License. See [`LICENSE-CODE`](LICENSE-CODE).

Neither license covers the underlying market data. Cboe, FRED and Tiingo data remain subject to their providers' terms, and this repository contains none of the licensed GLD price or return values.

## Use of generative AI

Generative AI (Claude, Anthropic) was used extensively in this project: to implement the research and evaluation code under the author's direction, to extract aggregate results from the result files, to draft the manuscript text, and to produce the LaTeX typesetting and figures. Gemini (Google) was also used to assist with an independent cross-check of the compiled manuscript against the reported results, a review of its structure and suggestions on wording. The author designed the experiments and the pre-registration, decided which analyses to run and report, checked the reported numbers against the result files, and takes full responsibility for the content and conclusions.

## Citation

```bibtex
@techreport{huang2026daily,
  author      = {Huang, Wenfeng},
  title       = {What Daily Closing Data Can and Cannot Sharpen: Out-of-Sample Interval Calibration, Variance Saturation, and E-Process Detection Horizons},
  institution = {Independent research},
  type        = {Working paper},
  year        = {2026},
  month       = dec,
  doi         = {10.5281/zenodo.25153591},
  url         = {https://vincenthuang.me}
}
```

The paper reports offline, descriptive statistics and does not constitute investment advice.
