#!/usr/bin/env python3
"""Convert an ECE syllabus between Word (.docx), Markdown (.md) and LaTeX (.tex)."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
from zipfile import BadZipFile

from lxml import etree
from word_layout import MARKER, build_docx, package_to_markdown

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE / "templates/Syllabus.docx"
FORMATS = {".docx", ".md", ".tex"}
NOTE = "<!-- Edit the text and table rows. Keep the block markers in order. -->"
MD_READER = "markdown+pipe_tables-raw_tex-smart"
MD_WRITER = "markdown+pipe_tables-simple_tables-multiline_tables-grid_tables"


def pandoc(source, reader, writer, *options):
    result = subprocess.run(
        ["pandoc", "-f", reader, "-t", writer, "--wrap=none", *options],
        input=source, capture_output=True, encoding="utf-8", timeout=90,
    )
    if result.returncode or result.stderr.strip():
        raise ValueError(result.stderr.strip() or "Pandoc conversion failed")
    return result.stdout


def to_latex(markdown):
    return pandoc(markdown, MD_READER, "latex", "--standalone",
                  f"--template={HERE / 'latex_layout.tex'}",
                  f"--lua-filter={HERE / 'latex_layout.lua'}")


def code_for(path):
    match = re.search(r"(?<![A-Za-z0-9])(?:CPEN|ELEC)\d{3}(?![A-Za-z0-9])", path.stem, re.I)
    return match[0].upper() if match else None


def split_markdown(markdown):
    matches = list(MARKER.finditer(markdown))
    ids = [match[1] for match in matches]
    if not ids or len(set(ids)) != len(ids):
        raise ValueError("Use the syllabus Markdown block markers once each and in order")
    if ids != sorted(ids):
        raise ValueError("Keep the syllabus Markdown block markers in order")
    preamble = markdown[:matches[0].start()].strip()
    if not re.fullmatch(r"---\ncourse_code: \w+\nsyllabus_schema: 1\n---\n\n"
                        + re.escape(NOTE), preamble):
        raise ValueError("Retain the syllabus YAML header and editing note")
    blocks = [markdown[match.end():matches[i+1].start() if i+1 < len(matches)
                       else len(markdown)].strip() for i, match in enumerate(matches)]
    if any(not block for block in blocks):
        raise ValueError("Keep text or a placeholder in each syllabus block")
    return blocks


def read_table(table):
    # Strip the visual cell wrappers, retaining LaTeX markup inside each cell.
    header, separator, body = table.partition(r"\endfirsthead")
    if separator:
        _, marker, body = body.partition(r"\endlastfoot")
        if not marker:
            raise ValueError("The LaTeX table header is incomplete")
        table = header + body
    table = re.sub(r"\\(?:hline|endfoot|endlastfoot)|\\rowcolor\{[^{}]+\}", "", table)
    prefix = (r"\\begin\{minipage\}\[t\]\{\\linewidth\}"
              r"\\setlength\{\\parskip\}\{0pt\}\\vspace\{1\.5pt\}"
              r"\\(?:raggedright|raggedleft|centering) (?:\\color\{white\}\\bfseries )?")
    suffix = r"\\par\\vspace\{1\.5pt\}\\end\{minipage\}"
    cell = re.compile(prefix + r"(.*?)" + suffix, re.S)
    first_row = re.split(r"\\\\[ \t]*\n", cell.sub("\x00", table).strip(), maxsplit=1)[0]
    columns = first_row.count("\x00")
    if not columns:
        raise ValueError("Unrecognized LaTeX syllabus table")
    # Pandoc's tabular reader treats literal row separators and in-cell line breaks
    # differently. Use a temporary command for the latter.
    table = cell.sub(lambda m: re.sub(r"\\\\[ \t]*\n", r"\\SyllabusCellBreak{}", m[1]), table)
    if r"\begin{minipage}" in table:
        raise ValueError("Unsupported LaTeX syllabus cell layout")
    first_end = re.search(r"\\\\[ \t]*\n", table)
    if first_end is None:
        raise ValueError("Expected a header and body in a LaTeX syllabus table")
    table = table[:first_end.end()] + "\\hline\n" + table[first_end.end():]
    return "\\begin{tabular}{" + "l" * columns + "}\n" + table + "\\end{tabular}"


def from_latex(source, code):
    _, begin, body = source.partition(r"\begin{document}")
    body, end, _ = body.rpartition(r"\end{document}")
    if not begin or not end or r"\syllabustitle{" not in body:
        raise ValueError("Use a LaTeX syllabus generated from the ECE template")
    table_pattern = (r"\{\\small[^\n]*\s*\\begin\{longtable\}\{[^\n]*\}\s*"
                     r"(.*?)\\end\{longtable\}\s*\}")
    body = re.sub(table_pattern, lambda m: read_table(m[1]), body, flags=re.S)
    if r"\begin{longtable}" in body:
        raise ValueError("Unsupported LaTeX syllabus table layout")
    body = re.sub(r"\\syllabuslabel\{(\d\d)\}\{([^{}]+)\}", r"\1  /  \2", body)
    for old, new in (("subsubsection", "paragraph"), ("subsection", "subsubsection"),
                     ("syllabusheading", "subsection"), ("syllabustitle", "section")):
        body = body.replace("\\" + old + "{", "\\" + new + "{")
    body = re.sub(r"\\Needspace\{[^{}]+\}|\\clearpage\b|\\label\{[^{}]+\}", "", body)
    body = body.replace(r"\syllabusphoneticfont ", "").replace(r"\syllabuscredits{", "{")
    body = body.replace(r"\SyllabusCellBreak{}", "SYLLABUSCELLBREAK")
    body = re.sub(r"(?m)^% syllabus:block (b\d{3})[ \t]*$", r"\\section{SYLLABUSBLOCK-\1}", body)
    # An unconsumed raw command would otherwise disappear in the Markdown writer.
    ast = json.loads(pandoc(body, "latex+raw_tex", "json"))

    def clean_ast(node):
        if isinstance(node, dict):
            tag, contents = node.get("t"), node.get("c")
            if tag in {"RawBlock", "RawInline"}:
                raise ValueError(f"Unsupported LaTeX command or environment: {contents[1]}")
            if tag == "Str":
                node["c"] = contents.replace("---", "—").replace("--", "–")
            if tag == "Link" and len(contents[1]) == 1:
                label = contents[1][0]
                if label["t"] == "Code" and contents[2][0].removeprefix("mailto:") == label["c"][1]:
                    contents[1] = [{"t": "Str", "c": label["c"][1]}]
            clean_ast(node.get("c"))
        elif isinstance(node, list):
            for child in node:
                clean_ast(child)

    def latex_marker(block):
        if block["t"] == "Header":
            _, _, inlines = block["c"]
            if len(inlines) == 1 and inlines[0]["t"] == "Str":
                return re.fullmatch(r"SYLLABUSBLOCK-(b\d{3})", inlines[0]["c"])
        return None

    def markdown_marker(identifier):
        return {"t": "RawBlock", "c": ["html", f"<!-- syllabus:block {identifier} -->"]}

    blocks = ast["blocks"]
    clean_ast(blocks)
    ast["blocks"] = []
    if any(latex_marker(block) for block in blocks):
        for block in blocks:
            match = latex_marker(block)
            ast["blocks"].append(markdown_marker(match[1]) if match else block)
    else:
        # Earlier course files have no markers. Their list items were stored
        # as separate Word paragraphs.
        items = []
        for block in blocks:
            if block["t"] == "BulletList":
                items.extend({"t": "BulletList", "c": [item]} for item in block["c"])
            else:
                items.append(block)
        for i, block in enumerate(items):
            ast["blocks"].extend((markdown_marker(f"b{i:03d}"), block))

    markdown = pandoc(json.dumps(ast), "json", MD_WRITER).replace("SYLLABUSCELLBREAK", "<br>")
    document = f"---\ncourse_code: {code}\nsyllabus_schema: 1\n---\n\n{NOTE}\n\n" + markdown
    split_markdown(document)
    return document


def role(markdown):
    if markdown.startswith("|"):
        return "table"
    if heading := re.match(r"^#{1,6} ", markdown):
        return heading[0]
    if section := re.match(r"^\d\d\s+/\s+[^\n]+", markdown):
        return " ".join(section[0].split())
    if re.match(r"^[-*+] ", markdown):
        return "bullet"
    return "paragraph"


def to_word(markdown, layout, code):
    data = layout.read_bytes()
    _, blocks = package_to_markdown(data, code)
    values = split_markdown(markdown)
    if len(values) != len(blocks):
        raise ValueError("The input and Word reference have different structures. "
                         "Supply the matching Word syllabus with --reference")
    edits = {}
    for block, value in zip(blocks, values):
        if role(block["markdown"]) != role(value):
            raise ValueError(f"The Word reference expects {block['markdown'].splitlines()[0]!r}, "
                             f"but the input has {value.splitlines()[0]!r}")
        edits[block["id"]] = value
    return build_docx(data, blocks, edits)


def convert(source, target, reference):
    if source.suffix.lower() not in FORMATS or target.suffix.lower() not in FORMATS:
        raise ValueError("Choose .md, .docx or .tex for both filenames")
    if source.suffix.lower() == target.suffix.lower():
        raise ValueError("Choose different input and output formats")
    if target.exists() or target.is_symlink():
        raise ValueError(f"Output already exists: {target}")
    if reference and target.suffix.lower() != ".docx":
        raise ValueError("--reference applies only to Word output")

    filename_code = code_for(source) or code_for(target) or "TEMPLATE"
    if source.suffix.lower() == ".docx":
        markdown, _ = package_to_markdown(source.read_bytes(), filename_code)
    elif source.suffix.lower() == ".tex":
        markdown = from_latex(source.read_text(encoding="utf-8"), filename_code)
    else:
        markdown = source.read_text(encoding="utf-8")
        split_markdown(markdown)

    # The title establishes the course even when the file has been renamed.
    title = re.search(r"^# (CPEN|ELEC)[ \u00a0]*(\d{3})\b", markdown, re.M)
    code = "".join(title.groups()) if title else filename_code
    if source.suffix.lower() != ".md":
        markdown = markdown.replace(f"course_code: {filename_code}\n", f"course_code: {code}\n", 1)
    bundled = HERE.parent / "courses" / code / f"{code}_Syllabus.docx"
    layout = reference or (bundled if bundled.is_file() else TEMPLATE)

    if target.suffix.lower() == ".docx":
        output = to_word(markdown, layout, code)
    elif target.suffix.lower() == ".tex":
        output = to_latex(markdown).encode("utf-8")
    else:
        output = markdown.encode("utf-8")

    # Finish the conversion before publishing, and never overwrite a destination
    # another process created while Pandoc was running.
    with tempfile.NamedTemporaryFile(dir=target.parent) as stage:
        stage.write(output)
        stage.flush()
        Path(stage.name).chmod(0o644)
        os.link(stage.name, target)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path, help="New file in an existing directory")
    parser.add_argument("--reference", type=Path, help="Word layout for DOCX output")
    args = parser.parse_args()
    try:
        convert(args.input, args.output, args.reference)
    except (ValueError, OSError, subprocess.SubprocessError, BadZipFile, etree.XMLSyntaxError) as error:
        parser.exit(1, f"Conversion failed: {error}\n")
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
