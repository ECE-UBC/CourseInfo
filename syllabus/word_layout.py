"""Read syllabus content and apply edits to the retained Word layout."""
from __future__ import annotations

import copy
import json
import re
import shutil
import subprocess
from zipfile import ZipFile

from lxml import etree as ET

NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
      "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships"}
REL = "http://schemas.openxmlformats.org/package/2006/relationships"
DOC = "word/document.xml"
RELS = "word/_rels/document.xml.rels"
MARKER = re.compile(r"^<!-- syllabus:block (b\d{3}) -->\s*$", re.M)


def q(name):
    return "{%s}%s" % (NS["w"], name)


def escape(text):
    return re.sub(r"([\\`*_\[\]<>|])", r"\\\1", text)


def run_md(run, table=False):
    text = ""
    for child in run:
        if child.tag == q("t"):
            text += escape(child.text or "")
        elif child.tag in (q("br"), q("cr")):
            text += "<br>" if table else "  \n"
        elif child.tag == q("tab"):
            text += "&#9;"
        elif child.tag == q("lastRenderedPageBreak"):
            pass  # Word's cached pagination marker is not document content.
        elif child.tag != q("rPr"):
            raise ValueError("Unsupported run feature: " + ET.QName(child).localname)
    if not text.strip():
        return text
    props = run.find(q("rPr"))
    def enabled(name):
        e = props.find(q(name)) if props is not None else None
        return e is not None and e.get(q("val"), "1") not in ("0", "false", "off")
    # Keep whitespace outside emphasis delimiters so Markdown parses labels correctly.
    leading = text[:len(text) - len(text.lstrip())]
    trailing = text[len(text.rstrip()):]
    core = text.strip()
    if enabled("i"):
        core = "*" + core + "*"
    if enabled("b"):
        core = "**" + core + "**"
    if enabled("strike"):
        core = "~~" + core + "~~"
    vertical = props.find(q("vertAlign")) if props is not None else None
    if vertical is not None and vertical.get(q("val")) in {"superscript", "subscript"}:
        delimiter = "^" if vertical.get(q("val")) == "superscript" else "~"
        core = delimiter + core + delimiter
    return leading + core + trailing


def paragraph_md(p, urls, table=False):
    pieces = []
    for child in p:
        if child.tag == q("r"):
            pieces.append(run_md(child, table))
        elif child.tag == q("hyperlink"):
            label = "".join(run_md(r, table) for r in child.findall(q("r")))
            url = urls.get(child.get("{%s}id" % NS["r"]))
            if not url:
                anchor = child.get(q("anchor"))
                url = "#" + anchor if anchor else None
            if not url:
                raise ValueError("Cannot represent a hyperlink without a target")
            pieces.append("[" + label + "](<" + url.replace(">", "%3E") + ">)")
        elif child.tag not in {q("pPr"), q("bookmarkStart"), q("bookmarkEnd"),
                               q("proofErr"), q("commentRangeStart"), q("commentRangeEnd")}:
            raise ValueError("Unsupported paragraph feature: " + ET.QName(child).localname)
    text = "".join(pieces).strip()
    style = p.find("w:pPr/w:pStyle", NS)
    name = style.get(q("val")) if style is not None else ""
    prefix = {"Title": "# ", "Pageheading": "## ", "Heading1": "### ",
              "Heading2": "#### "}.get(name, "")
    if name == "ListParagraph" and p.find("w:pPr/w:numPr", NS) is not None:
        prefix = "- "
    return prefix + text if text else ""


def table_md(table, urls):
    rows = []
    for row in table.findall(q("tr")):
        cells = []
        for cell in row.findall(q("tc")):
            if cell.find("w:tcPr/w:gridSpan", NS) is not None or cell.find("w:tcPr/w:vMerge", NS) is not None:
                raise ValueError("Merged cells require a richer Markdown representation")
            if cell.find(q("tbl")) is not None:
                raise ValueError("Nested tables cannot be represented as pipe tables")
            cells.append("<br><br>".join(paragraph_md(p, urls, True) for p in cell.findall(q("p"))))
        rows.append(cells)
    if not rows or any(len(row) != len(rows[0]) for row in rows):
        raise ValueError("Expected a rectangular table")
    lines = ["| " + " | ".join(row) + " |" for row in rows]
    lines.insert(1, "| " + " | ".join("---" for _ in rows[0]) + " |")
    return "\n".join(lines)


def package_to_markdown(data, code):
    from io import BytesIO
    with ZipFile(BytesIO(data)) as z:
        root = ET.fromstring(z.read(DOC))
        rels = ET.fromstring(z.read(RELS))
    urls = {r.get("Id"): r.get("Target") for r in rels if r.get("Type", "").endswith("/hyperlink")}
    blocks = []
    for index, e in enumerate(root.find(q("body"))):
        if e.tag == q("p"):
            md = paragraph_md(e, urls)
        elif e.tag == q("tbl"):
            md = table_md(e, urls)
        elif e.tag in {q("sectPr"), q("bookmarkStart"), q("bookmarkEnd")}:
            continue  # Body-level Word range markers carry no editable text.
        else:
            raise ValueError("Unsupported body feature: " + ET.QName(e).localname)
        if md:
            blocks.append({"id": f"b{index:03d}", "index": index,
                           "kind": ET.QName(e).localname, "markdown": md})
    front = f"---\ncourse_code: {code}\nsyllabus_schema: 1\n---\n\n"
    note = "<!-- Edit the text and table rows. Keep the block markers in order. -->\n\n"
    content = front + note + "\n\n".join(
        f'<!-- syllabus:block {b["id"]} -->\n{b["markdown"]}' for b in blocks) + "\n"
    return content, blocks


def pandoc_blocks(markdown):
    exe = shutil.which("pandoc")
    if not exe:
        raise ValueError("Install Pandoc to export edited Markdown")
    p = subprocess.run([exe, "--from=markdown+pipe_tables-raw_tex-smart", "--to=json"],
                       input=markdown, text=True, capture_output=True, check=True)
    return json.loads(p.stdout)["blocks"]


def plain_inlines(items):
    text = ""
    for item in items:
        t, c = item["t"], item.get("c")
        if t == "Str": text += c
        elif t in ("Space", "SoftBreak"): text += " "
        elif t == "LineBreak": text += "\n"
        elif t in ("Strong", "Emph", "Strikeout", "Superscript", "Subscript"):
            text += plain_inlines(c)
        elif t == "Link": text += plain_inlines(c[1])
        elif t == "Code": text += c[1]
        elif t == "RawInline" and c[0] == "html" and c[1].lower() in ("<br>", "<br/>", "<br />"):
            text += "\n"
        else: raise ValueError("Unsupported inline Markdown: " + t)
    return text


def inline_nodes(items, prototype, rels, flags=()):
    result = []
    for item in items:
        t, c = item["t"], item.get("c")
        if t in ("Strong", "Emph", "Strikeout", "Superscript", "Subscript"):
            result.extend(inline_nodes(c, prototype, rels, flags + (t,)))
            continue
        if t == "Link":
            url = c[2][0]
            link = ET.Element(q("hyperlink"))
            if url.startswith("#"):
                link.set(q("anchor"), url[1:])
            else:
                existing = next((r.get("Id") for r in rels if r.get("Target") == url
                                 and r.get("Type", "").endswith("/hyperlink")), None)
                if not existing:
                    ids = {r.get("Id") for r in rels}
                    number = 1
                    while f"rId{number}" in ids: number += 1
                    existing = f"rId{number}"
                    ET.SubElement(rels, "{%s}Relationship" % REL, Id=existing, Target=url,
                                  Type=NS["r"] + "/hyperlink", TargetMode="External")
                link.set("{%s}id" % NS["r"], existing)
            link.extend(inline_nodes(c[1], prototype, rels, flags + ("Link",)))
            result.append(link)
            continue
        # Validate every inline rather than dropping unsupported Markdown silently.
        value = plain_inlines([item])
        r = ET.Element(q("r"))
        props = copy.deepcopy(prototype) if prototype is not None else ET.Element(q("rPr"))
        for tag in ("b", "i", "strike", "vertAlign", "rStyle", "u"):
            for e in props.findall(q(tag)): props.remove(e)
        for flag, tag in (("Strong", "b"), ("Emph", "i"), ("Strikeout", "strike")):
            if flag in flags: ET.SubElement(props, q(tag))
        for flag, value_align in (("Superscript", "superscript"), ("Subscript", "subscript")):
            if flag in flags: ET.SubElement(props, q("vertAlign"), {q("val"): value_align})
        if "Link" in flags: ET.SubElement(props, q("rStyle"), {q("val"): "Hyperlink"})
        if t == "Code": ET.SubElement(props, q("rFonts"), {q("ascii"): "Consolas", q("hAnsi"): "Consolas"})
        if len(props): r.append(props)
        if value == "\n": ET.SubElement(r, q("br"))
        elif value == "\t": ET.SubElement(r, q("tab"))
        else:
            e = ET.SubElement(r, q("t"))
            e.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
            e.text = value
        result.append(r)
    return result


def replace_paragraph(p, inlines, rels):
    unsafe = p.xpath(".//w:drawing | .//w:fldChar | .//w:ins | .//w:del | .//w:sdt | .//w:commentReference", namespaces=NS)
    if unsafe:
        raise ValueError("This paragraph contains complex Word features; edit it in Word and re-import")
    prototype = p.find("w:r/w:rPr", NS)
    small = next(
        (props for props in p.findall(".//w:rPr", NS)
         if props.find(q("sz")) is not None and props.find(q("sz")).get(q("val")) == "20"), None)
    split = None
    style = p.find("w:pPr/w:pStyle", NS)
    if small is not None and style is not None:
        name = style.get(q("val"))
        last = len(inlines) - 1
        value = plain_inlines(inlines)
        is_credit_title = name == "Title" and re.search(r" \([^()]+ credits?\)$", value)
        is_calendar_heading = name == "Heading1" and value.startswith("Course description (")
        if is_credit_title or is_calendar_heading:
            split = next((i for i in range(last, 0, -1)
                          if inlines[i]["t"] == "Str" and inlines[i]["c"].startswith("(")), None)
    for child in list(p):
        if child.tag in (q("r"), q("hyperlink")): p.remove(child)
    if split is None:
        p.extend(inline_nodes(inlines, prototype, rels))
    else:
        p.extend(inline_nodes(inlines[:split], prototype, rels))
        p.extend(inline_nodes(inlines[split:], small, rels))



def ast_paragraphs(ast, original, rels, table=False):
    output = []
    for i, block in enumerate(ast):
        kind, c = block["t"], block.get("c")
        if kind == "BulletList" and original.find("w:pPr/w:numPr", NS) is not None:
            for item in c:
                if len(item) != 1 or item[0]["t"] not in ("Para", "Plain"):
                    raise ValueError("Only simple paragraphs are supported in retained Word bullet lists")
                output.extend(ast_paragraphs(item, original, rels, table))
            continue
        if kind in ("Para", "Plain", "Header"):
            p = copy.deepcopy(original)
            # Bookmarks/comment ranges belong to the original paragraph only.
            if i:
                for child in list(p):
                    if child.tag != q("pPr"): p.remove(child)
            inlines = c[2] if kind == "Header" else c
            if i and not table:
                props = p.find(q("pPr"))
                if props is not None:
                    for tag in ("pageBreakBefore", "pStyle", "keepNext"):
                        for e in props.findall(q(tag)): props.remove(e)
            replace_paragraph(p, inlines, rels)
            output.append(p)
        else:
            raise ValueError("Unsupported block Markdown: " + kind + ". Use paragraphs, headings, or pipe tables.")
    return output


def ast_rows(block):
    c = block["c"]
    rows = list(c[3][1])
    for body in c[4]: rows.extend(body[2] + body[3])
    rows.extend(c[5][1])
    result = []
    for row in rows:
        cells = []
        for cell in row[1]:
            if cell[2:4] != [1, 1]: raise ValueError("Merged Markdown cells are unsupported")
            cells.append(cell[4])
        result.append(cells)
    return result


def patch_table(table, block, original_block, rels):
    rows = ast_rows(block)
    original_values = ast_rows(original_block)
    originals = table.findall(q("tr"))
    if len(rows) < 2 or any(len(r) != len(originals[0].findall(q("tc"))) for r in rows):
        raise ValueError("Keep table columns and at least one body row; rows may be added or removed")
    # Keep existing rows/cells; additions inherit the matching body stripe.
    output = []
    for index, values in enumerate(rows):
        prototype_index = index if index < len(originals) else 1 + ((index - 1) % min(2, len(originals) - 1))
        row = copy.deepcopy(originals[prototype_index])
        for column, (cell, ast) in enumerate(zip(row.findall(q("tc")), values)):
            if index < len(original_values) and ast == original_values[index][column]:
                continue
            ps = cell.findall(q("p"))
            prototype = ps[0]
            if not ast: ast = [{"t": "Plain", "c": []}]
            new_ps = ast_paragraphs(ast, prototype, rels, table=True)
            for p in ps: cell.remove(p)
            cell.extend(new_ps)
        # Only the first row repeats; rows expand instead of imposing exact heights.
        props = row.find(q("trPr"))
        if props is None:
            props = ET.Element(q("trPr")); row.insert(0, props)
        for e in list(props):
            if e.tag == q("trHeight") or (index and e.tag == q("tblHeader")): props.remove(e)
        if index == 0 and originals[0].find("w:trPr/w:tblHeader", NS) is not None and props.find(q("tblHeader")) is None:
            ET.SubElement(props, q("tblHeader"))
        output.append(row)
    for row in originals: table.remove(row)
    table.extend(output)


def build_docx(data, blocks, edits):
    """Return bytes. An unchanged round trip returns the entire original byte stream."""
    changed = [b for b in blocks if edits[b["id"]] != b["markdown"]]
    if not changed: return data
    from io import BytesIO
    with ZipFile(BytesIO(data)) as source:
        root = ET.fromstring(source.read(DOC))
        rels_bytes = source.read(RELS)
        rels = ET.fromstring(rels_bytes)
        body = root.find(q("body"))
        targets = list(body)
        for block in changed:
            original = targets[block["index"]]
            ast = pandoc_blocks(edits[block["id"]])
            if not ast: raise ValueError("Empty Markdown block: " + block["id"])
            if block["kind"] == "tbl":
                if len(ast) != 1 or ast[0]["t"] != "Table": raise ValueError("Keep a pipe table in " + block["id"])
                patch_table(original, ast[0], pandoc_blocks(block["markdown"])[0], rels)
            else:
                replacements = ast_paragraphs(ast, original, rels)
                index = body.index(original)
                body.remove(original)
                for offset, p in enumerate(replacements): body.insert(index + offset, p)
        replacements = {DOC: ET.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)}
        # Preserve relationship part byte-for-byte if no link target was added.
        if ET.tostring(rels) != ET.tostring(ET.fromstring(rels_bytes)):
            replacements[RELS] = ET.tostring(rels, xml_declaration=True, encoding="UTF-8", standalone=True)
        output = BytesIO()
        with ZipFile(output, "w") as dest:
            dest.comment = source.comment
            for info in source.infolist(): dest.writestr(info, replacements.get(info.filename, source.read(info.filename)))
    return output.getvalue()
