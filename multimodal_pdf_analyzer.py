"""
Multimodal PDF Research Paper Analyzer
--------------------------------------
Add this file to the existing Scientific_Discovery_Agent project.
It does not modify or replace any existing project file.

Features:
- Reads PDF links from research_papers.csv (PDF column).
- Downloads papers into research_pdfs/.
- Extracts page text and embedded images using PyMuPDF.
- Saves extracted text, image files, and a JSON analysis report.
- Uses only the standard library plus PyMuPDF.
"""

import csv
import json
import re
import urllib.request
from pathlib import Path
from urllib.parse import urlparse

BASE_DIR = Path(__file__).resolve().parent
CSV_FILE = BASE_DIR / "research_papers.csv"
PDF_DIR = BASE_DIR / "research_pdfs"
OUTPUT_DIR = BASE_DIR / "multimodal_output"
MAX_PAPERS = 5
MAX_PDF_BYTES = 40 * 1024 * 1024
DOWNLOAD_TIMEOUT = 30


def safe_filename(value, fallback="research_paper"):
    value = re.sub(r"[^A-Za-z0-9._-]+", "_", str(value)).strip("._")
    return (value[:90] or fallback)


def load_pdf_records():
    if not CSV_FILE.exists():
        raise FileNotFoundError(
            f"{CSV_FILE.name} was not found. Keep this analyzer in the project folder."
        )

    records = []
    with CSV_FILE.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if not reader.fieldnames or "PDF" not in reader.fieldnames:
            raise ValueError("research_papers.csv must contain a 'PDF' column.")

        for row in reader:
            url = (row.get("PDF") or "").strip()
            if url.lower().startswith("https://") or url.lower().startswith("http://"):
                records.append({
                    "title": (row.get("Title") or "Untitled paper").strip(),
                    "url": url,
                    "source": (row.get("Source") or "Unknown").strip()
                })

            if len(records) >= MAX_PAPERS:
                break

    return records


def download_pdf(record, index):
    PDF_DIR.mkdir(parents=True, exist_ok=True)

    title_part = safe_filename(record["title"], f"paper_{index}")
    pdf_path = PDF_DIR / f"{index:02d}_{title_part}.pdf"

    if pdf_path.exists() and pdf_path.stat().st_size > 0:
        return pdf_path

    request = urllib.request.Request(
        record["url"],
        headers={"User-Agent": "ScientificDiscoveryAgent/1.0"}
    )

    with urllib.request.urlopen(request, timeout=DOWNLOAD_TIMEOUT) as response:
        content_type = response.headers.get("Content-Type", "").lower()
        data = response.read(MAX_PDF_BYTES + 1)

    if len(data) > MAX_PDF_BYTES:
        raise ValueError("PDF exceeds the 40 MB download limit.")

    if not data.startswith(b"%PDF-"):
        raise ValueError(
            f"Downloaded content does not look like a PDF (content type: {content_type})."
        )

    pdf_path.write_bytes(data)
    return pdf_path


def analyze_pdf(pdf_path, title, source, fitz):
    paper_name = safe_filename(pdf_path.stem)
    paper_output = OUTPUT_DIR / paper_name
    images_dir = paper_output / "images"
    images_dir.mkdir(parents=True, exist_ok=True)

    document = fitz.open(pdf_path)
    page_texts = []
    extracted_images = []
    total_words = 0

    try:
        for page_number, page in enumerate(document, start=1):
            text = page.get_text("text") or ""
            page_texts.append(f"\n--- PAGE {page_number} ---\n{text}")
            total_words += len(text.split())

            for image_number, image_info in enumerate(page.get_images(full=True), start=1):
                xref = image_info[0]
                try:
                    image_data = document.extract_image(xref)
                    extension = image_data.get("ext", "bin")
                    image_bytes = image_data.get("image", b"")

                    if not image_bytes:
                        continue

                    image_name = (
                        f"page_{page_number:03d}_image_{image_number:02d}.{extension}"
                    )
                    image_path = images_dir / image_name
                    image_path.write_bytes(image_bytes)

                    extracted_images.append({
                        "page": page_number,
                        "file": str(image_path.relative_to(BASE_DIR)),
                        "format": extension,
                        "width": image_data.get("width"),
                        "height": image_data.get("height")
                    })
                except Exception as error:
                    extracted_images.append({
                        "page": page_number,
                        "error": str(error)
                    })

        full_text = "\n".join(page_texts)
        text_path = paper_output / "extracted_text.txt"
        text_path.write_text(full_text, encoding="utf-8")

        return {
            "title": title,
            "source": source,
            "pdf_file": str(pdf_path.relative_to(BASE_DIR)),
            "page_count": len(document),
            "word_count": total_words,
            "embedded_image_count": len(
                [item for item in extracted_images if "file" in item]
            ),
            "images": extracted_images,
            "text_file": str(text_path.relative_to(BASE_DIR)),
            "text_preview": full_text[:1500]
        }
    finally:
        document.close()


def run_multimodal_analysis():
    print("\n========================================")
    print("MULTIMODAL PDF RESEARCH PAPER ANALYZER")
    print("========================================")

    try:
        import fitz
    except ImportError:
        print("Missing dependency: PyMuPDF")
        print("Install it inside your project virtual environment:")
        print("python -m pip install pymupdf")
        return False

    try:
        records = load_pdf_records()
    except Exception as error:
        print("Could not load research papers:", error)
        return False

    if not records:
        print("No downloadable PDF links found in research_papers.csv.")
        return False

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    report = {
        "module": "Multimodal PDF Research Paper Analyzer",
        "note": (
            "This module extracts PDF text and embedded images. "
            "It does not yet interpret chart meaning or perform OCR."
        ),
        "papers": [],
        "errors": []
    }

    for index, record in enumerate(records, start=1):
        print(f"\n[{index}/{len(records)}] Processing: {record['title']}")

        try:
            pdf_path = download_pdf(record, index)
            result = analyze_pdf(
                pdf_path,
                record["title"],
                record["source"],
                fitz
            )
            report["papers"].append(result)

            print("Pages:", result["page_count"])
            print("Words extracted:", result["word_count"])
            print("Images extracted:", result["embedded_image_count"])

        except Exception as error:
            message = {
                "title": record["title"],
                "url": record["url"],
                "error": str(error)
            }
            report["errors"].append(message)
            print("Paper processing failed:", error)

    report_path = OUTPUT_DIR / "multimodal_analysis_report.json"
    report_path.write_text(
        json.dumps(report, indent=4, ensure_ascii=False),
        encoding="utf-8"
    )

    print("\n========================================")
    print("MULTIMODAL PDF ANALYSIS FINISHED")
    print("Successful papers:", len(report["papers"]))
    print("Failed papers:", len(report["errors"]))
    print("Report:", report_path.name)
    print("Output folder:", OUTPUT_DIR.name)
    print("========================================")

    return len(report["papers"]) > 0


if __name__ == "__main__":
    run_multimodal_analysis()
