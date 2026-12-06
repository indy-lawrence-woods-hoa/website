"""Build the fillable ACR form from the printable one.

Usage (from the repo root):
    python3 -I tools/make_fillable_acr.py site/wp-content/uploads/2020/04/acr.pdf site/forms/acr-fillable.pdf

The printable ACR is a text PDF whose blanks are runs of underscores. This
script lays a typeable field over each blank: text boxes for lines, check
boxes for the short "__" blanks. Coordinates were measured from the original
with PyMuPDF (page.get_text("words")); if the printable form ever changes,
re-measure and update FIELDS below.

Needs PyMuPDF (pip install pymupdf).
"""

import sys

import pymupdf

TEXT, MULTI, CHECK = "text", "multi", "check"

# (page index, kind, field name, tooltip, (x0, y0, x1, y1) of the underscore run(s))
FIELDS = [
    # Page 1: contact info
    (0, TEXT, "name", "Name", (144, 184, 538, 196)),
    (0, TEXT, "phone", "Phone", (144, 196, 379, 208)),
    (0, TEXT, "address", "Address", (144, 208, 538, 220)),
    (0, TEXT, "lot", "Lot #", (144, 220, 309, 232)),
    (0, TEXT, "casi", "CASI #", (144, 233, 309, 245)),
    # Page 1: project description
    (0, MULTI, "description", "Briefly describe the proposed change", (72, 319, 536, 380)),
    # Page 1: utilities / structures affected (left column x=216, right column x=432)
    *[
        (0, CHECK, f"affects_{key}", label, (x, y0, x + 11, y1))
        for x, rows in (
            (216, [("electric", "Electric", 418, 431), ("telephone", "Telephone", 433, 446),
                   ("gas", "Gas", 449, 462), ("water", "Water", 464, 477),
                   ("sewage", "Sewage", 479, 493), ("tv_cable", "TV/Cable", 495, 508),
                   ("shed", "Shed/Out building", 510, 524), ("other", "Other", 526, 539)]),
            (432, [("exterior_walls", "Exterior Walls", 418, 431), ("fencing", "Fencing", 433, 446),
                   ("patio", "Patio/Slab/Deck", 449, 462), ("sidewalk", "Side Walk", 464, 477),
                   ("driveway", "Driveway", 479, 493), ("landscaping", "Landscaping", 495, 508),
                   ("pool", "Pool", 510, 524)]),
        )
        for key, label, y0, y1 in rows
    ],
    (0, MULTI, "other_explanation", "Other explanation", (108, 572, 533, 609)),
    (0, TEXT, "easement", "Involves an easement? (Yes/No)", (411, 649, 470, 663)),
    # Page 2: project details
    (1, MULTI, "materials", "Major construction materials", (72, 152, 536, 213)),
    (1, CHECK, "attached_plot_plan", "Plot plan attached", (144, 280, 155, 294)),
    (1, CHECK, "attached_blueprints", "Blueprints attached", (144, 294, 155, 307)),
    (1, CHECK, "attached_photo", "Photo/drawing attached", (144, 307, 155, 320)),
    (1, CHECK, "by_homeowner", "Performed by homeowner", (172, 374, 183, 388)),
    (1, CHECK, "by_contractor", "Performed by contractor", (174, 388, 185, 401)),
    (1, TEXT, "contractor_name", "Contractor's name", (234, 401, 458, 415)),
    (1, CHECK, "by_both", "Performed by both", (169, 415, 180, 428)),
    (1, TEXT, "start_date", "Approximate start date", (180, 468, 279, 482)),
    (1, TEXT, "completion_date", "Approximate completion date", (180, 482, 279, 495)),
    (1, MULTI, "permits", "Building permits required", (108, 535, 475, 576)),
    # Page 3: acknowledgement
    (2, TEXT, "homeowner_signature", "Homeowner's signature (type your name, or use Preview's Sign tool)", (185, 564, 387, 578)),
    (2, TEXT, "signature_date", "Date", (108, 577, 305, 591)),
    # Page 4: board action (for the board's use)
    (3, CHECK, "board_approved", "Approved", (180, 100, 191, 114)),
    (3, CHECK, "board_deferred", "Deferred", (180, 128, 191, 142)),
    (3, CHECK, "board_more_info", "Additional information required", (229, 156, 241, 170)),
    (3, MULTI, "board_more_info_text", "Additional information required", (108, 170, 503, 212)),
    (3, CHECK, "board_other", "Other", (180, 226, 191, 240)),
    (3, MULTI, "board_other_text", "Other", (108, 240, 503, 282)),
    (3, CHECK, "board_denied", "Denied", (180, 311, 191, 325)),
    (3, MULTI, "board_denied_text", "Reason denied", (108, 325, 503, 367)),
    (3, MULTI, "board_comments", "Comments", (108, 421, 503, 463)),
    (3, TEXT, "board_signature", "Board member signature", (72, 504, 395, 517)),
    (3, TEXT, "board_date", "Date", (72, 544, 187, 558)),
]


def field_rect(kind: str, box: tuple[float, float, float, float]) -> pymupdf.Rect:
    x0, y0, x1, y1 = box
    if kind == CHECK:
        # A 10pt square sitting on the "__" line.
        return pymupdf.Rect(x0, y1 - 12, x0 + 10, y1 - 2)
    # Lift text boxes slightly so typing sits on the printed line, not through it.
    return pymupdf.Rect(x0, y0 - 2, x1, y1 - 1)


def build(src: str, dest: str) -> int:
    doc = pymupdf.open(src)
    for page_no, kind, name, tip, box in FIELDS:
        w = pymupdf.Widget()
        w.field_name = name
        w.field_label = tip  # shown as a tooltip in most readers
        w.rect = field_rect(kind, box)
        w.border_width = 0
        if kind == CHECK:
            w.field_type = pymupdf.PDF_WIDGET_TYPE_CHECKBOX
            w.field_value = False
        else:
            w.field_type = pymupdf.PDF_WIDGET_TYPE_TEXT
            w.text_font = "Helv"
            w.text_fontsize = 10
            if kind == MULTI:
                w.field_flags |= pymupdf.PDF_TX_FIELD_IS_MULTILINE
        doc[page_no].add_widget(w)
    doc.set_metadata({**doc.metadata, "title": "Architectural Change Request (fillable) - Lawrence Woods HOA"})
    doc.save(dest, garbage=3, deflate=True)
    return len(FIELDS)


if __name__ == "__main__":
    print(f"{build(sys.argv[1], sys.argv[2])} fields written to {sys.argv[2]}")
