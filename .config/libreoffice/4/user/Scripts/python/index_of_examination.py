# -*- coding: utf-8 -*-
# index_of_examination.py
import re
import uno

# ------------------------------------------------------------------
# Recognised party keywords and their preferred output order.
# Add new parties here — no other code needs to change.
# ------------------------------------------------------------------
PARTY_KEYWORDS = [
    "PLAINTIFF", "DEFENDANT",
    "PETITIONER", "RESPONDENT",
    "EMPLOYEE", "CARRIER",
]
PARTY_ORDER = {name: idx for idx, name in enumerate(PARTY_KEYWORDS)}

# ------------------------------------------------------------------
# Compiled patterns
# ------------------------------------------------------------------
# Witness sworn-in trigger line
_WITNESS_SWORN = re.compile(r'was\s+called\s+as\s+a\s+witness', re.IGNORECASE)

# ALL-CAPS witness name line: "BARBARA KONICKI," or "RAY ANTHONY LINAJA"
# Must contain at least one space (two words) and no court/exam keywords.
_WITNESS_NAME = re.compile(r'^[A-Z][A-Z\s\.\-]+,?$')
_NOT_A_NAME   = re.compile(
    r'\b(THE|COURT|WITNESS|DIRECT|CROSS|REDIRECT|RECROSS|EXAMINATION|'
    r'THEREUPON|EXAMINATION|PLAINTIFF|DEFENDANT|PETITIONER|RESPONDENT)\b',
    re.IGNORECASE,
)

# Examination type heading (matches the standalone heading line in the body)
_EXAM_HEADING = re.compile(
    r'^(RE[-\s]?DIRECT|RE[-\s]?CROSS|DIRECT|CROSS)\s+EXAMINATION\s*$',
    re.IGNORECASE,
)

# "BY MR. SMITH:" line that follows an exam heading
_BY_ATTORNEY = re.compile(
    r'^BY\s+((?:MR\.|MS\.|MRS\.|DR\.)?\s*[A-Z][A-Z\s\.]+?)\s*:?\s*$',
    re.IGNORECASE,
)

# Witness-section party heading, e.g. "PETITIONERS' WITNESS:"
_PARTY_SECTION = re.compile(r'(' + '|'.join(PARTY_KEYWORDS) + r")'?S?\s+WITNESS", re.IGNORECASE)


# ------------------------------------------------------------------
# Helpers
# ------------------------------------------------------------------
def _detect_party(text):
    """Return the UPPERCASE party keyword found in text, or None."""
    for kw in PARTY_KEYWORDS:
        if re.search(rf'\b{kw}\b', text, re.IGNORECASE):
            return kw
    return None


def _normalize_exam_type(raw):
    """Return a canonical exam-type string."""
    up = re.sub(r'\s+', ' ', raw.upper()).strip()
    if re.search(r'RE.?DIRECT', up):  return "RE-DIRECT EXAMINATION"
    if re.search(r'RE.?CROSS',  up):  return "RE-CROSS EXAMINATION"
    if 'DIRECT' in up:                return "DIRECT EXAMINATION"
    if 'CROSS'  in up:                return "CROSS EXAMINATION"
    return up


def _proper_case(name):
    """'BARBARA KONICKI' → 'Barbara Konicki'   |   'MR. SMITH' → 'Mr. Smith'"""
    return ' '.join(w.capitalize() for w in name.split())


def _get_page(controller, text_range):
    """Select a text range and return its page number via the view cursor."""
    controller.select(text_range)
    return controller.getViewCursor().getPage()


# ------------------------------------------------------------------
# Main macro
# ------------------------------------------------------------------
def build_index_of_examination(*args):
    doc        = XSCRIPTCONTEXT.getDocument()
    controller = doc.getCurrentController()
    text       = doc.getText()

    # ------------------------------------------------------------------
    # Step 1: Walk every paragraph and collect examination entries.
    #
    # Each entry dict:
    #   { witness, party, exam_type, attorney, page }
    #
    # Detection sequence for each witness block:
    #   "WITNESS NAME,"          ← ALL-CAPS paragraph
    #   "was called as a witness"← triggers look-back for the name
    #   "DIRECT EXAMINATION"     ← saves pending_exam paragraph + type
    #   "BY MR. SMITH:"          ← resolves attorney + commits the entry
    # ------------------------------------------------------------------
    entries         = []
    current_party   = "PETITIONER"   # default; updated from section headings
    current_witness = ""
    pending_exam    = None           # paragraph object for the exam heading
    pending_type    = ""

    para_buffer = []                 # rolling look-back: [(text, par_object)]
    BUFFER_SIZE = 6

    enum = text.createEnumeration()
    while enum.hasMoreElements():
        elem = enum.nextElement()
        if not elem.supportsService("com.sun.star.text.Paragraph"):
            continue

        line = elem.getString().strip()
        if not line:
            continue

        # ── Witness-section party heading ─────────────────────────────
        # e.g. "PETITIONERS' WITNESS:" or "RESPONDENT'S WITNESS:"
        pm = _PARTY_SECTION.search(line)
        if pm:
            current_party = _detect_party(line) or current_party

        # ── Witness sworn-in trigger ──────────────────────────────────
        # Look back through the buffer for the ALL-CAPS witness name.
        if _WITNESS_SWORN.search(line):
            for prev_text, _ in reversed(para_buffer):
                clean = prev_text.strip().rstrip(',').strip()
                if (len(clean.split()) >= 2
                        and _WITNESS_NAME.match(clean)
                        and not _NOT_A_NAME.search(clean)):
                    current_witness = clean
                    break

        # ── Examination type heading ──────────────────────────────────
        if _EXAM_HEADING.match(line):
            pending_type = _normalize_exam_type(line)
            pending_exam = elem         # keep reference for page lookup

        # ── Attorney line "BY MR. SMITH:" ────────────────────────────
        # Commit the pending exam entry when we find the attorney.
        bm = _BY_ATTORNEY.match(line)
        if bm and pending_exam is not None:
            raw_name = bm.group(1).strip()
            attorney = _proper_case(raw_name)
            page     = _get_page(controller, pending_exam)

            entries.append({
                "witness"  : current_witness or "(Unknown Witness)",
                "party"    : current_party,
                "exam_type": pending_type,
                "attorney" : attorney,
                "page"     : page,
            })
            pending_exam = None
            pending_type = ""

        # ── Maintain rolling look-back buffer ────────────────────────
        para_buffer.append((line, elem))
        if len(para_buffer) > BUFFER_SIZE:
            para_buffer.pop(0)

    if not entries:
        _show_message(doc, "No examination sections found in the document.")
        return None

    # ------------------------------------------------------------------
    # Step 2: Group entries — party → witness → [(exam_type, attorney, page)]
    #         Preserve document order throughout.
    # ------------------------------------------------------------------
    party_order_seen   = []   # parties in first-appearance order
    witness_order_seen = {}   # { party: [witness, ...] in order }
    grouped            = {}   # { party: { witness: [ (exam_type, attorney, page) ] } }

    for e in entries:
        p, w = e["party"], e["witness"]
        if p not in grouped:
            grouped[p] = {}
            party_order_seen.append(p)
            witness_order_seen[p] = []
        if w not in grouped[p]:
            grouped[p][w] = []
            witness_order_seen[p].append(w)
        grouped[p][w].append((e["exam_type"], e["attorney"], e["page"]))

    # ------------------------------------------------------------------
    # Step 3: Build formatted index text
    #
    # Output format (mirrors the transcript convention):
    #
    #   PETITIONER'S WITNESS:
    #                                                    Page
    #   Barbara Konicki
    #   DIRECT EXAMINATION
    #       By Mr. Smith                                   55
    #   CROSS EXAMINATION
    #       By Mr. Rock                                    85
    # ------------------------------------------------------------------
    multiple_parties = len(grouped) > 1
    COL_WIDTH        = 65   # total width of "    By Attorney…page" line

    sorted_parties = sorted(
        party_order_seen,
        key=lambda p: PARTY_ORDER.get(p, len(PARTY_ORDER)),
    )

    def build_section(party):
        lines = []

        # Section header
        header = f"{party}'S WITNESS:" if multiple_parties else "WITNESS:"
        lines.append(header)

        # Column label — "Page" right-aligned
        page_label = "Page"
        lines.append(f"{'':>{COL_WIDTH - len(page_label)}}{page_label}")
        lines.append("")

        for witness in witness_order_seen[party]:
            lines.append(_proper_case(witness))
            for exam_type, attorney, page in grouped[party][witness]:
                lines.append(exam_type)
                by_line  = f"    By {attorney}"
                page_str = str(page)
                pad      = max(2, COL_WIDTH - len(by_line) - len(page_str))
                lines.append(f"{by_line}{' ' * pad}{page_str}")
            lines.append("")   # blank line between witnesses

        return "\n".join(lines)

    index_text = "\n\n".join(build_section(p) for p in sorted_parties)

    # ------------------------------------------------------------------
    # Step 4: Replace the [INDEX OF EXAMINATION] placeholder
    # ------------------------------------------------------------------
    marker_search = doc.createSearchDescriptor()
    marker_search.setPropertyValue("SearchRegularExpression", False)
    marker_search.setSearchString("[INDEX OF EXAMINATION]")
    marker_range = doc.findFirst(marker_search)

    if marker_range is None:
        _show_message(
            doc,
            "Could not find [INDEX OF EXAMINATION] tag in the document.\n\n"
            "Add the tag exactly as shown where you want the index to appear, "
            "then run this macro again.",
        )
        return None

    cursor = text.createTextCursorByRange(marker_range)
    cursor.setString(index_text)

    # ------------------------------------------------------------------
    # Step 5: Summary
    # ------------------------------------------------------------------
    total   = len(entries)
    summary = ", ".join(
        f"{len(grouped[p])} witness(es) [{p.capitalize()}]"
        for p in sorted_parties
    )
    _show_message(doc, f"Done! {total} examination section(s) indexed — {summary}.")
    return None


# ------------------------------------------------------------------
def _show_message(doc, msg):
    ctx     = uno.getComponentContext()
    smgr    = ctx.ServiceManager
    toolkit = smgr.createInstanceWithContext("com.sun.star.awt.Toolkit", ctx)
    msgbox  = toolkit.createMessageBox(
        doc.getCurrentController().getFrame().getContainerWindow(),
        uno.Enum("com.sun.star.awt.MessageBoxType", "MESSAGEBOX"),
        1,
        "Index of Examination",
        msg,
    )
    msgbox.execute()


g_exportedScripts = (build_index_of_examination,)
