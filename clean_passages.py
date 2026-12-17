
import json
import re
import argparse


def clean_text(text, chapter_title, page_number):
    # Remove reprint footer
    text = re.sub(
        r"(?m)^\s*Reprint\s+20\d{2}-\d{2}\s*$",
        "",
        text
    )

    lines = text.splitlines()

    # Remove leading blank lines
    while lines and not lines[0].strip():
        lines.pop(0)

    # Remove printed page number
    while lines and re.fullmatch(r"\d+", lines[0].strip()):
        lines.pop(0)

    # Remove BIOLOGY running header
    if lines and lines[0].strip().upper() == "BIOLOGY":
        lines.pop(0)

    # Remove chapter-title running header after opening page
    if page_number > 1 and chapter_title:
       for i in range(min(3, len(lines))):
          if lines[i].strip().casefold() == chapter_title.strip().casefold():
             lines.pop(i)
             break

    while lines and re.fullmatch(r"\d+", lines[0].strip()):
        lines.pop(0)
    # Remove consecutive duplicate non-empty lines
    cleaned = []
    for line in lines:
        if line.strip():
            if not cleaned or line.strip() != cleaned[-1].strip():
                cleaned.append(line)
        else:
            if cleaned and cleaned[-1] != "":
                cleaned.append("")

    text = "\n".join(cleaned)

    # Rejoin words split by line-end hyphens
    text = re.sub(
        r"([A-Za-z]{2,})-\s*\n\s*([a-z]{2,})",
        r"\1\2",
        text
    )

    # Join lowercase sentence continuations
    text = re.sub(
        r"(?<![.!?:;])\n(?=[a-z])",
        " ",
        text
    )

    return text.strip()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument(
        "--manifest",
        default="data/manifest.json"
    )
    args = parser.parse_args()

    with open(args.manifest, encoding="utf-8") as f:
        manifest = json.load(f)

    titles = {
        doc["document_id"]: doc["chapter_title"]
        for doc in manifest["documents"]
    }

    with open(args.input, encoding="utf-8") as f:
        records = [json.loads(line) for line in f]

    for record in records:
        title = titles.get(record["document_id"], "")
        record["text"] = clean_text(
            record["text"],
            title,
            record["physical_page_number"]
        )

    with open(args.output, "w", encoding="utf-8") as f:
        for record in records:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")

    print("Passages cleaned:", len(records))


if __name__ == "__main__":
    main()
