# -*- coding: utf-8 -*-
# exhibit_marker.py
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


def _detect_party(text):
    """Return the UPPERCASE party name found in text, or None."""
    for keyword in PARTY_KEYWORDS:
        if re.search(rf'\b{keyword}\b', text, re.IGNORECASE):
            return keyword
    return None


def mark_exhibits(*args):
    ctx = uno.getComponentContext()
    doc = XSCRIPTCONTEXT.getDocument()
    controller = doc.getCurrentController()
    text = doc.getText()

    # ------------------------------------------------------------------
    # Step 1: Find exhibit tags
    # Supports: Exhibit 1, Exhibit 1A, Exhibit A
    # ------------------------------------------------------------------
    search_desc = doc.createSearchDescriptor()
    search_desc.setPropertyValue("SearchRegularExpression", True)
    search_desc.setPropertyValue("SearchAll", True)
    EXHIBIT_PATTERN = r"\(Thereupon[^)]*?Exhibit\s+(?:\d+[A-Za-z]?|[A-Za-z]+)[^)]*?\)"
    search_desc.setSearchString(EXHIBIT_PATTERN)
    found_ranges = doc.findAll(search_desc)

    if not found_ranges or found_ranges.getCount() == 0:
        _show_message(doc, "No exhibit tags found in the document.")
        return None

    # ------------------------------------------------------------------
    # Step 2: Extract exhibit info — keyed by detected party
    # ------------------------------------------------------------------
    exhibits_by_party = {}   # { "PLAINTIFF": {"A": ("DOC", 3), ...}, ... }

    for i in range(found_ranges.getCount()):
        text_range = found_ranges.getByIndex(i)
        match_text = text_range.getString()

        # Exhibit ID: number+letter, number only, or letter only
        m = re.search(r'Exhibit\s+(\d+[A-Za-z]?|[A-Za-z]+)', match_text, re.IGNORECASE)
        if not m:
            continue
        exhibit_id = m.group(1).upper()

        # Detect party; default to PLAINTIFF when none found
        party = _detect_party(match_text) or "PLAINTIFF"

        # Page number
        controller.select(text_range)
        view_cursor = controller.getViewCursor()
        page_num = view_cursor.getPage()

        # Description — Priority 1: [TAG], Priority 2: Composite, else DOCUMENT
        tag_match = re.search(r'\[\s*([A-Za-z ]+)\s*\]', match_text)
        if tag_match:
            description = tag_match.group(1).strip().upper()
        elif re.search(r'Composite\s+Exhibit', match_text, re.IGNORECASE):
            description = "COMPOSITE EXHIBIT"
        else:
            description = "DOCUMENT"

        # Remove [TAG] from document text
        clean_text = re.sub(r'\s*\[\s*[A-Za-z ]+\s*\]', '', match_text)
        text_range.setString(clean_text)

        # Store first occurrence per party
        exhibits_by_party.setdefault(party, {})
        if exhibit_id not in exhibits_by_party[party]:
            exhibits_by_party[party][exhibit_id] = (description, page_num)

    if not exhibits_by_party:
        _show_message(doc, "Could not parse any exhibit numbers.")
        return None

    # ------------------------------------------------------------------
    # Step 3: Sort key — handles A/B/C, 1/2/10, 1A/2B
    # ------------------------------------------------------------------
    def sort_key(exhibit_id):
        m = re.match(r'^(\d+)([A-Za-z]?)$', exhibit_id)
        if m:
            return (1, int(m.group(1)), m.group(2).upper())
        return (0, 0, exhibit_id.upper())   # letter-only sorts first

    # ------------------------------------------------------------------
    # Step 4: Build formatted section for one party
    # ------------------------------------------------------------------
    multiple_parties = len(exhibits_by_party) > 1

    def build_section(party_name, exhibits_dict):
        sorted_ex = sorted(exhibits_dict.items(), key=lambda x: sort_key(x[0]))
        rows = [f"{'':>3}{ex_id:<14}{desc:<37}{page}\n"
                for ex_id, (desc, page) in sorted_ex]
        col_header = f"{'EXHIBIT':<17}{'DESCRIPTION':<37}PAGE"
        if multiple_parties:
            return f"{party_name}'S EXHIBITS\n{col_header}\n" + "\n".join(rows)
        return col_header + "\n" + "\n".join(rows)

    # ------------------------------------------------------------------
    # Step 5: Order sections by PARTY_ORDER; unknown parties go last
    # ------------------------------------------------------------------
    ordered_parties = sorted(
        exhibits_by_party.keys(),
        key=lambda p: PARTY_ORDER.get(p, len(PARTY_ORDER))
    )

    sections = [build_section(p, exhibits_by_party[p]) for p in ordered_parties]
    index_text = "\n\n".join(sections)

    # ------------------------------------------------------------------
    # Step 6: Replace [MARKED EXHIBITS] marker
    # ------------------------------------------------------------------
    marker_search = doc.createSearchDescriptor()
    marker_search.setPropertyValue("SearchRegularExpression", False)
    marker_search.setSearchString("[MARKED EXHIBITS]")
    marker_range = doc.findFirst(marker_search)

    if marker_range is None:
        _show_message(doc, "Could not find [MARKED EXHIBITS] tag in the document.")
        return None

    cursor = text.createTextCursorByRange(marker_range)
    cursor.setString(index_text)

    total = sum(len(v) for v in exhibits_by_party.values())
    summary = ", ".join(
        f"{len(exhibits_by_party[p])} {p.capitalize()}'s"
        for p in ordered_parties
    )
    _show_message(doc, f"Done! {total} exhibit(s) indexed — {summary}.")
    return None


def _show_message(doc, msg):
    ctx = uno.getComponentContext()
    smgr = ctx.ServiceManager
    toolkit = smgr.createInstanceWithContext("com.sun.star.awt.Toolkit", ctx)
    msgbox = toolkit.createMessageBox(
        doc.getCurrentController().getFrame().getContainerWindow(),
        uno.Enum("com.sun.star.awt.MessageBoxType", "MESSAGEBOX"),
        1,
        "Exhibit Marker",
        msg
    )
    msgbox.execute()

g_exportedScripts = (mark_exhibits,)
