# Financial Document RAG Engine

- **Project title:** Financial Document RAG Engine
- **Business problem:** Analysts waste hours parsing dense SEC 10-K filings for risk factors.
- **Dataset:** SEC EDGAR Filings
- **Source / link:** [sec.gov/search-filings/edgar-search-assistance/](https://www.sec.gov/search-filings/edgar-search-assistance/)
- **Core skills & techniques:** Vector DB (Chroma/FAISS), embeddings, LangChain, chunking
- **Concrete success metric:** Cited, hallucination-free summary with the correct chunk for 90% of queries

## Notebooks

- [`sec_edgar_10k_exploration.ipynb`](./sec_edgar_10k_exploration.ipynb) — Google Colab–ready notebook for dynamically resolving CIKs, fetching & cleaning SEC 10-K filings, exploring Item 1A Risk Factors, analyzing risk themes, and previewing RAG chunks.

## Dataset Files

All dataset files are stored under [`dataset/`](./dataset/) and sourced from SEC EDGAR (`https://data.sec.gov/submissions/` and `https://www.sec.gov/Archives/edgar/data/`).

### Index & Reproducibility Scripts

| File | Description |
|------|-------------|
| [`dataset/metadata.json`](./dataset/metadata.json) | JSON manifest containing CIK, filing/report dates, accession numbers, SEC EDGAR URLs, file paths, and byte/character counts. |
| [`dataset/manifest.csv`](./dataset/manifest.csv) | Tabular CSV version of `metadata.json` for quick inspection or pandas loading. |
| [`dataset/fetch_dataset.py`](./dataset/fetch_dataset.py) | Reproducible script to fetch the latest 10-K filings via SEC EDGAR APIs, extract clean text, and isolate Item 1A Risk Factors (`--force-download` to re-fetch raw HTML). |

### SEC 10-K Filings (5 Companies)

| Ticker | Company | Filing Date | Report Date | Raw HTML (`dataset/raw/`) | Full Clean Text (`dataset/processed_text/`) | Item 1A Risk Factors (`dataset/risk_factors/`) | SEC Source |
|--------|---------|-------------|-------------|---------------------------|---------------------------------------------|------------------------------------------------|------------|
| `AAPL` | Apple Inc. | 2026-11-03 | 2026-09-26 | [`AAPL_10K_2026-09-26.htm`](./dataset/raw/AAPL_10K_2026-09-26.htm) (1.65 MB) | [`AAPL_10K_2026-09-26.txt`](./dataset/processed_text/AAPL_10K_2026-09-26.txt) (235.9 KB) | [`AAPL_10K_2026-09-26_item1a_risk_factors.txt`](./dataset/risk_factors/AAPL_10K_2026-09-26_item1a_risk_factors.txt) (87.3 KB) | [EDGAR](https://www.sec.gov/Archives/edgar/data/320193/000032019326000026/aapl-20260926.htm) |
| `MSFT` | Microsoft Corporation | 2026-07-29 | 2026-06-30 | [`MSFT_10K_2026-06-30.htm`](./dataset/raw/MSFT_10K_2026-06-30.htm) (8.59 MB) | [`MSFT_10K_2026-06-30.txt`](./dataset/processed_text/MSFT_10K_2026-06-30.txt) (329.4 KB) | [`MSFT_10K_2026-06-30_item1a_risk_factors.txt`](./dataset/risk_factors/MSFT_10K_2026-06-30_item1a_risk_factors.txt) (81.5 KB) | [EDGAR](https://www.sec.gov/Archives/edgar/data/789019/000119312526323660/msft-20260630.htm) |
| `NVDA` | NVIDIA Corporation | 2026-02-25 | 2026-01-25 | [`NVDA_10K_2026-01-25.htm`](./dataset/raw/NVDA_10K_2026-01-25.htm) (1.97 MB) | [`NVDA_10K_2026-01-25.txt`](./dataset/processed_text/NVDA_10K_2026-01-25.txt) (342.7 KB) | [`NVDA_10K_2026-01-25_item1a_risk_factors.txt`](./dataset/risk_factors/NVDA_10K_2026-01-25_item1a_risk_factors.txt) (115.4 KB) | [EDGAR](https://www.sec.gov/Archives/edgar/data/1045810/000104581026000021/nvda-20260125.htm) |
| `AMZN` | Amazon.com, Inc. | 2026-02-06 | 2025-12-31 | [`AMZN_10K_2025-12-31.htm`](./dataset/raw/AMZN_10K_2025-12-31.htm) (1.97 MB) | [`AMZN_10K_2025-12-31.txt`](./dataset/processed_text/AMZN_10K_2025-12-31.txt) (285.9 KB) | [`AMZN_10K_2025-12-31_item1a_risk_factors.txt`](./dataset/risk_factors/AMZN_10K_2025-12-31_item1a_risk_factors.txt) (61.0 KB) | [EDGAR](https://www.sec.gov/Archives/edgar/data/1018724/000101872426000004/amzn-20251231.htm) |
| `GOOGL` | Alphabet Inc. | 2026-02-05 | 2025-12-31 | [`GOOGL_10K_2025-12-31.htm`](./dataset/raw/GOOGL_10K_2025-12-31.htm) (2.62 MB) | [`GOOGL_10K_2025-12-31.txt`](./dataset/processed_text/GOOGL_10K_2025-12-31.txt) (346.7 KB) | [`GOOGL_10K_2025-12-31_item1a_risk_factors.txt`](./dataset/risk_factors/GOOGL_10K_2025-12-31_item1a_risk_factors.txt) (85.4 KB) | [EDGAR](https://www.sec.gov/Archives/edgar/data/1652044/000165204426000018/goog-20251231.htm) |

