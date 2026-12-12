"""Download and preprocess SEC 10-K filings from SEC EDGAR for the Financial Document RAG Engine."""

import argparse
import csv
import json
import re
import time
import urllib.request
import warnings
from pathlib import Path
from bs4 import BeautifulSoup, XMLParsedAsHTMLWarning

warnings.filterwarnings("ignore", category=XMLParsedAsHTMLWarning)

SEC_HEADERS = {"User-Agent": "GenAIProjects sheshanth@techvariable.com"}

COMPANIES = [
    {"ticker": "AAPL", "name": "Apple Inc.", "cik": "0000320193"},
    {"ticker": "MSFT", "name": "Microsoft Corporation", "cik": "0000789019"},
    {"ticker": "NVDA", "name": "NVIDIA Corporation", "cik": "0001045810"},
    {"ticker": "AMZN", "name": "Amazon.com, Inc.", "cik": "0001018724"},
    {"ticker": "GOOGL", "name": "Alphabet Inc.", "cik": "0001652044"},
]

BLOCK_TAGS = {"p", "div", "tr", "li", "h1", "h2", "h3", "h4", "h5", "h6", "section", "blockquote"}
CELL_TAGS = {"td", "th"}


def fetch_bytes(url: str) -> bytes:
    req = urllib.request.Request(url, headers=SEC_HEADERS)
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read()


def get_latest_10k_metadata(cik: str) -> dict:
    sub_url = f"https://data.sec.gov/submissions/CIK{cik}.json"
    data = json.loads(fetch_bytes(sub_url).decode("utf-8"))
    recent = data["filings"]["recent"]
    for i, form in enumerate(recent["form"]):
        if form == "10-K":
            acc = recent["accessionNumber"][i]
            acc_nodash = acc.replace("-", "")
            doc = recent["primaryDocument"][i]
            cik_int = str(int(cik))
            return {
                "accession_number": acc,
                "filing_date": recent["filingDate"][i],
                "report_date": recent["reportDate"][i],
                "primary_document": doc,
                "edgar_url": f"https://www.sec.gov/Archives/edgar/data/{cik_int}/{acc_nodash}/{doc}",
            }
    raise RuntimeError(f"No 10-K filing found for CIK {cik}")


def html_to_clean_text(html_bytes: bytes) -> str:
    """Convert SEC iXBRL/HTML filing into clean line-oriented text without splitting inline spans."""
    soup = BeautifulSoup(html_bytes, "lxml")
    for tag in soup(["script", "style", "ix:header", "ix:hidden"]):
        tag.decompose()

    for br in soup.find_all("br"):
        br.replace_with("\n")
    for tag in soup.find_all(CELL_TAGS):
        tag.append(" ")
    for tag in soup.find_all(BLOCK_TAGS):
        tag.insert_before("\n")
        tag.append("\n")

    raw_text = soup.get_text()
    lines = []
    for line in raw_text.splitlines():
        cleaned = re.sub(r"\s+", " ", line).strip()
        if cleaned:
            lines.append(cleaned)
    return "\n".join(lines)


def extract_item_1a_risk_factors(full_text: str) -> str:
    """Extract the body Item 1A (Risk Factors) section from cleaned 10-K text."""
    start_pattern = re.compile(r"(?im)^item\s+1a[.\:\-\u0020\t]*risk\s+factors\b.*$")
    end_pattern = re.compile(r"(?im)^item\s+1b[.\:\-\u0020\t]*unresolved\s+staff\s+comments\b.*$")

    starts = [m.start() for m in start_pattern.finditer(full_text)]
    ends = [m.start() for m in end_pattern.finditer(full_text)]

    # Pick the last Item 1A heading that precedes a body Item 1B heading by >5,000 chars
    # (skips Table of Contents entries that appear earlier in the document).
    for s in reversed(starts):
        following_ends = [e for e in ends if e > s + 5000]
        if following_ends:
            return full_text[s : following_ends[0]].strip()
    return ""


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch and preprocess SEC EDGAR 10-K filings.")
    parser.add_argument("--force-download", action="store_true", help="Re-download raw HTML filings even if cached.")
    args = parser.parse_args()

    base_dir = Path(__file__).resolve().parent
    raw_dir = base_dir / "raw"
    text_dir = base_dir / "processed_text"
    rf_dir = base_dir / "risk_factors"
    for d in (raw_dir, text_dir, rf_dir):
        d.mkdir(parents=True, exist_ok=True)

    existing_meta = {}
    meta_path = base_dir / "metadata.json"
    if meta_path.exists() and not args.force_download:
        for item in json.loads(meta_path.read_text(encoding="utf-8")):
            existing_meta[item["ticker"]] = item

    manifest = []
    for comp in COMPANIES:
        ticker = comp["ticker"]
        cik = comp["cik"]
        cached = existing_meta.get(ticker)
        cached_raw = (base_dir / cached["raw_file"]) if cached else None

        if cached and cached_raw and cached_raw.exists() and not args.force_download:
            meta = {
                "accession_number": cached["accession_number"],
                "filing_date": cached["filing_date"],
                "report_date": cached["report_date"],
                "edgar_url": cached["edgar_url"],
            }
            html_bytes = cached_raw.read_bytes()
            raw_filename = cached_raw.name
            raw_path = cached_raw
        else:
            meta = get_latest_10k_metadata(cik)
            time.sleep(0.2)
            html_bytes = fetch_bytes(meta["edgar_url"])
            time.sleep(0.2)
            raw_filename = f"{ticker}_10K_{meta['report_date']}.htm"
            raw_path = raw_dir / raw_filename
            raw_path.write_bytes(html_bytes)

        clean_text = html_to_clean_text(html_bytes)
        text_filename = f"{ticker}_10K_{meta['report_date']}.txt"
        text_path = text_dir / text_filename
        text_path.write_text(clean_text, encoding="utf-8")

        rf_text = extract_item_1a_risk_factors(clean_text)
        rf_filename = f"{ticker}_10K_{meta['report_date']}_item1a_risk_factors.txt"
        rf_path = rf_dir / rf_filename
        rf_path.write_text(rf_text, encoding="utf-8")

        row = {
            "ticker": ticker,
            "company": comp["name"],
            "cik": cik,
            "form": "10-K",
            "filing_date": meta["filing_date"],
            "report_date": meta["report_date"],
            "accession_number": meta["accession_number"],
            "edgar_url": meta["edgar_url"],
            "raw_file": f"raw/{raw_filename}",
            "raw_bytes": len(html_bytes),
            "text_file": f"processed_text/{text_filename}",
            "text_bytes": text_path.stat().st_size,
            "risk_factors_file": f"risk_factors/{rf_filename}",
            "risk_factors_bytes": rf_path.stat().st_size,
            "risk_factors_chars": len(rf_text),
        }
        manifest.append(row)
        print(
            f"{ticker}: raw={row['raw_bytes']:,}B | "
            f"text={row['text_bytes']:,}B | "
            f"item1a_chars={row['risk_factors_chars']:,}"
        )

    meta_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    with (base_dir / "manifest.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(manifest[0].keys()))
        writer.writeheader()
        writer.writerows(manifest)


if __name__ == "__main__":
    main()
