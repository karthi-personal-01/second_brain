import os
import sys
import uuid
import argparse
import datetime
import json
import requests
from bs4 import BeautifulSoup

def clean_text(text):
    # Normalize spacing and linebreaks
    lines = (line.strip() for line in text.splitlines())
    chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
    return "\n".join(chunk for chunk in chunks if chunk)

def scrape_link(url):
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    response = requests.get(url, headers=headers, timeout=15)
    response.raise_for_status()
        
    soup = BeautifulSoup(response.text, "html.parser")
    
    # Remove script and style elements
    for script in soup(["script", "style", "header", "footer", "nav"]):
        script.decompose()
        
    title = soup.title.string.strip() if soup.title else "Scraped Link"
    raw_text = soup.get_text()
    content = clean_text(raw_text)
    
    return title, content

def read_pdf(file_path):
    import pypdf

    file_path = os.path.normpath(os.path.abspath(file_path))
    reader = pypdf.PdfReader(file_path)
    text_content = []
    for page in reader.pages:
        try:
            text = page.extract_text(extraction_mode="layout")
        except Exception:
            text = page.extract_text()
        if text:
            text_content.append(text)
    result = "\n".join(text_content)
    if not result.strip():
        raise RuntimeError(f"No text could be extracted from PDF: {file_path}")
    return result

def read_text_file(file_path):
    file_path = os.path.normpath(os.path.abspath(file_path))
    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()

def main():
    parser = argparse.ArgumentParser(description="SecondSelf Capture Ingestion Tool")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--note", help="Capture a simple text note")
    group.add_argument("--link", help="Capture and scrape a web link")
    group.add_argument("--file", help="Capture and extract text from a file (txt, md, pdf)")
    
    args = parser.parse_args()
    
    capture_id = str(uuid.uuid4())
    timestamp = datetime.datetime.utcnow().isoformat() + "Z"
    
    capture_type = ""
    source = ""
    title = ""
    content = ""
    
    if args.note:
        capture_type = "note"
        source = "CLI capture"
        # Use first 30 chars of the note as a fallback title
        title = args.note[:30] + ("..." if len(args.note) > 30 else "")
        content = args.note
        
    elif args.link:
        capture_type = "link"
        source = args.link
        print(f"Scraping link: {source} ...")
        title, content = scrape_link(source)
        
    elif args.file:
        capture_type = "file"
        source = os.path.normpath(os.path.abspath(args.file))
        if not os.path.exists(source):
            print(f"Error: File '{source}' does not exist.", file=sys.stderr)
            sys.exit(1)
            
        title = os.path.basename(source)
        print(f"Reading file: {source} ...")
        if source.lower().endswith(".pdf"):
            content = read_pdf(source)
        else:
            content = read_text_file(source)
            
    # Save captured JSON
    output_data = {
        "id": capture_id,
        "timestamp": timestamp,
        "type": capture_type,
        "source": source,
        "title": title,
        "content": content
    }
    
    os.makedirs("raw", exist_ok=True)
    output_filename = f"raw/capture_{capture_id}.json"
    
    try:
        with open(output_filename, "w", encoding="utf-8") as f:
            json.dump(output_data, f, indent=2, ensure_ascii=False)
        print(f"Successfully captured {capture_type}!")
        print(f"Title: {title}")
        print(f"ID: {capture_id}")
        print(f"Saved to: {output_filename}")
    except Exception as e:
        print(f"Error writing raw capture: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
