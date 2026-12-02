"""Build the editable PrivacyScope Group Assignment Word report (.docx).

Generates a customized NMIMS SBM cover page for Data Privacy, Security & Governance
(Division D, Group 6), uses Times New Roman (Headings: 14pt, Body: 12pt), and
keeps the body within the 7-page limit (max 2 pages for the mini-tool summary).
"""

from __future__ import annotations

from pathlib import Path
import docx
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

from scoring_engine import compute_all_profiles, load_framework

ROOT = Path(__file__).resolve().parent.parent
OUTPUT_DOCX = ROOT / "PrivacyScope_Group_D_6_Report.docx"
ASSETS_DIR = Path(__file__).resolve().parent / "assets"
REDACTED_DIR = ROOT / "screenshots_redacted"

NAVY = RGBColor(0x1E, 0x3A, 0x8A)
SLATE = RGBColor(0x33, 0x41, 0x55)
MUTED = RGBColor(0x64, 0x74, 0x8B)
BLACK = RGBColor(0x11, 0x18, 0x27)
FONT_NAME = "Times New Roman"


def set_cell_shading(cell, hex_color: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=40, bottom=40, left=70, right=70) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for side, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{side}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_borders(table, color: str = "CBD5E1") -> None:
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="none"/><w:right w:val="none"/><w:insideV w:val="none"/>'
        f"</w:tblBorders>"
    )
    tblPr.append(borders)


def add_page_number_footer(section) -> None:
    section.different_first_page_header_footer = True
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r1 = p.add_run("PrivacyScope | Signal vs. WhatsApp (India Baseline)   |   Page ")
    r1.font.name = FONT_NAME
    r1.font.size = Pt(9.0)
    r1.font.color.rgb = MUTED

    fldSimple = OxmlElement("w:fldSimple")
    fldSimple.set(qn("w:instr"), "PAGE")
    p._p.append(fldSimple)


def add_cover_page(doc: docx.Document) -> None:
    """Create a clean, customized cover page for this assignment."""
    def add_centered(text: str, size: float, bold: bool = False, color: RGBColor = BLACK, space_after: float = 6) -> None:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(space_after)
        r = p.add_run(text)
        r.bold = bold
        r.font.name = FONT_NAME
        r.font.size = Pt(size)
        r.font.color.rgb = color

    add_centered("NMIMS SCHOOL OF BUSINESS MANAGEMENT", 14, bold=True, color=NAVY, space_after=4)
    add_centered("MBA – Business Analytics (Trimester V, 2025–2027)", 12, bold=False, color=SLATE, space_after=18)

    add_centered("GROUP ASSIGNMENT", 12, bold=True, color=MUTED, space_after=6)
    add_centered("Data Privacy, Security & Governance", 16, bold=True, color=BLACK, space_after=10)
    add_centered(
        "PrivacyScope: A Duo-State Comparative Privacy & Security Assessment\nof Signal and WhatsApp (India Regional Baseline)",
        14,
        bold=True,
        color=NAVY,
        space_after=24,
    )

    add_centered("Submitted To: Dr. Pratistha Chandra", 12, bold=False, color=BLACK, space_after=4)
    add_centered("Date of Submission: 5th December 2026", 12, bold=False, color=BLACK, space_after=22)
    add_centered("Submitted By: Division – D, Group – 6", 12, bold=True, color=BLACK, space_after=8)

    members = [
        ("Roll Number", "Student Name"),
        ("D003", "Shivani Singh"),
        ("D005", "Sunidhii Sharma"),
        ("D011", "Parth Shahi"),
        ("D012", "Aryan Jain"),
        ("D031", "Pratyush Mathur"),
        ("D054", "Abhinav Ranjan"),
    ]
    tbl = doc.add_table(rows=len(members), cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl)
    for r_i, (roll, name) in enumerate(members):
        for c_i, val in enumerate((roll, name)):
            cell = tbl.cell(r_i, c_i)
            cell.width = Inches(1.8 if c_i == 0 else 2.6)
            set_cell_margins(cell, top=50, bottom=50, left=90, right=90)
            if r_i == 0:
                set_cell_shading(cell, "1E3A8A")
            elif r_i % 2 == 1:
                set_cell_shading(cell, "F8FAFC")
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_i == 0 else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(val)
            r.font.name = FONT_NAME
            r.font.size = Pt(11.0)
            if r_i == 0:
                r.bold = True
                r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            else:
                r.font.color.rgb = BLACK

    doc.add_page_break()


def add_h1(doc: docx.Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True
    r.font.name = FONT_NAME
    r.font.size = Pt(14.0)
    r.font.color.rgb = NAVY
    pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="6" w:space="2" w:color="1E3A8A"/></w:pBdr>')
    p._p.get_or_add_pPr().append(pBdr)


def add_h2(doc: docx.Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(1.5)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True
    r.font.name = FONT_NAME
    r.font.size = Pt(12.0)
    r.font.color.rgb = SLATE


def add_body(doc: docx.Document, text: str, bold_prefix: str | None = None, space_after: float = 2.5) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.06
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.bold = True
        rb.font.name = FONT_NAME
        rb.font.size = Pt(12.0)
        rb.font.color.rgb = BLACK
    r = p.add_run(text)
    r.font.name = FONT_NAME
    r.font.size = Pt(12.0)
    r.font.color.rgb = BLACK


def add_bullet(doc: docx.Document, bold_prefix: str, text: str) -> None:
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.05
    rb = p.add_run(bold_prefix)
    rb.bold = True
    rb.font.name = FONT_NAME
    rb.font.size = Pt(12.0)
    rb.font.color.rgb = BLACK
    r = p.add_run(text)
    r.font.name = FONT_NAME
    r.font.size = Pt(12.0)
    r.font.color.rgb = BLACK


def add_callout_box(doc: docx.Document, title: str, body: str, bg_hex: str = "EFF6FF") -> None:
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    set_cell_shading(cell, bg_hex)
    set_cell_margins(cell, top=55, bottom=55, left=100, right=100)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.line_spacing = 1.05
    rt = p.add_run(title + "\n")
    rt.bold = True
    rt.font.name = FONT_NAME
    rt.font.size = Pt(12.0)
    rt.font.color.rgb = NAVY
    rb = p.add_run(body)
    rb.font.name = FONT_NAME
    rb.font.size = Pt(11.0)
    rb.font.color.rgb = BLACK


def style_compact_table(table, col_widths: list[float], header_bg: str = "1E3A8A", font_pt: float = 9.0) -> None:
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_borders(table)
    for r_idx, row in enumerate(table.rows):
        for c_idx, cell in enumerate(row.cells):
            cell.width = Inches(col_widths[c_idx])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_margins(cell, top=32, bottom=32, left=55, right=55)
            if r_idx == 0:
                set_cell_shading(cell, header_bg)
            elif r_idx % 2 == 1:
                set_cell_shading(cell, "F8FAFC")
            for p in cell.paragraphs:
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.line_spacing = 1.02
                for run in p.runs:
                    run.font.name = FONT_NAME
                    run.font.size = Pt(font_pt)
                    if r_idx == 0:
                        run.bold = True
                        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
                    else:
                        run.font.color.rgb = BLACK


def build_report(screenshot_manifest: dict[str, str] | None = None) -> Path:
    fw = load_framework()
    summary = compute_all_profiles(fw)

    doc = docx.Document()
    sec = doc.sections[0]
    sec.page_width = Inches(8.27)
    sec.page_height = Inches(11.69)
    sec.top_margin = Inches(0.55)
    sec.bottom_margin = Inches(0.55)
    sec.left_margin = Inches(0.60)
    sec.right_margin = Inches(0.60)

    add_cover_page(doc)
    add_page_number_footer(sec)

    # =========================================================================
    # PAGE 1: EXECUTIVE SUMMARY, COURSE CONCEPTS & TEST ENVIRONMENT
    # =========================================================================
    add_h1(doc, "1. Executive Summary & Core Research Question")
    add_callout_box(
        doc,
        "Central Research Question — Privacy by Design vs. Privacy by Choice",
        "How strongly do Signal Private Messenger and WhatsApp protect Indian users out of the box (Default Profile) "
        "versus after deliberate user configuration (Hardened Profile) — and which privacy risks remain structural "
        "regardless of settings toggled?"
    )
    add_body(
        doc,
        "This study evaluates Signal and WhatsApp (Facebook excluded) under an India regional baseline using PrivacyScope, "
        "an interactive Python + Streamlit tool implementing the Duo-State Privacy & Security Index (DS-PSI). Across 8 dimensions "
        f"and 30 weighted indicators (0–5 scale), Signal scores {summary['signal_default']['score_5']:.2f}/5 by default and "
        f"{summary['signal_hardened']['score_5']:.2f}/5 hardened (+{summary['signal_uplift_5']:.2f}), demonstrating Privacy by Default. "
        f"WhatsApp scores {summary['whatsapp_default']['score_5']:.2f}/5 by default and {summary['whatsapp_hardened']['score_5']:.2f}/5 "
        f"hardened (+{summary['whatsapp_uplift_5']:.2f}), exposing a Privacy Paradox gap driven by unencrypted cloud backups by default, "
        "SMS-only registration, permissive profile defaults, and non-configurable Meta metadata collection."
    )

    add_h1(doc, "2. Conceptual Foundation, Threat Landscape & India Context (CLO 1 & CLO 2)")
    add_bullet(
        doc,
        "Privacy vs. Security vs. Governance (CLO 1): ",
        "Data security defends against unauthorized intrusion (encryption, 2FA, passkeys), whereas data privacy governs ethical, "
        "consented PII handling (Cote, 2021). Governance operationalizes Mastercard's Privacy by Design loop (Engage → Document → "
        "Assess → Mitigate → Audit; Isik & Duke, 2022) and Pentland & Rahnama's (2022) Trust, Insight, and Flows principles."
    )
    add_bullet(
        doc,
        "Privacy Paradox & Attack Vectors (CLO 1/2): ",
        "Users rarely change unsafe defaults due to third-person bias (Chamorro-Premuzic & Nahai, 2017). Key threats include "
        "SIM-swap hijacking, metadata/social-graph profiling, plaintext cloud backups, and handshake prekey depletion (Gegenhuber et al., 2025)."
    )
    add_bullet(
        doc,
        "India Regulatory Baseline (Dec 2026): ",
        "MeitY's DPDP Rules, 2025 (G.S.R. 846(E)) follow an 18-month rollout: DPBI setup (Nov 2025), Consent Managers (13 Nov 2026), "
        "and core Data Fiduciary duties & penalties up to ₹250 crore on 13 May 2027. Separately, CCI penalized Meta/WhatsApp ₹213.14 crore over forced sharing."
    )

    env_tbl = doc.add_table(rows=2, cols=4)
    env_headers = ["Primary Test Device", "OS & UI Version", "Regional Policy Baseline", "Verification Protocol"]
    env_vals = [
        "Samsung Galaxy S24 Ultra",
        "Android 17 (One UI 9.0)\nSignal v8.37.3 | WA v2.26.46.82",
        "India (Non-EEA Terms; DPDP Act 2023 / Rules 2025)",
        "Signal: Fresh install (Screen Security ON by default); WA: Live UI + documented defaults; iPadOS & Win 11 cross-checked",
    ]
    for c, h in enumerate(env_headers):
        env_tbl.cell(0, c).text = h
        env_tbl.cell(1, c).text = env_vals[c]
    style_compact_table(env_tbl, [1.55, 1.45, 1.85, 2.22], font_pt=8.8)

    # =========================================================================
    # PAGES 2-3: FEATURE-TO-PROTECTION MAPPING TABLE
    # =========================================================================
    doc.add_page_break()
    add_h1(doc, "3. Feature-to-Protection Mapping: Signal vs. WhatsApp")
    add_body(
        doc,
        "Table 1 maps 12 verified privacy and security functionalities across both platforms, distinguishing default state, "
        "hardened capability, protection mechanism, and original UI evidence reference.",
        space_after=3.0,
    )

    feature_rows = [
        ("1. Message & Call E2EE", "Signal: Always on\nWA: Always on (personal)", "Uses Signal Protocol / Curve25519 + AES-256 to encrypt payloads end-to-end, preventing ISP/server interception (WA Channels & Meta AI excluded).", "Def: Strong (Both)\nHrd: Strong (Both)", "SS-01 / SS-05"),
        ("2. Key Verification & Anti-MitM", "Signal: Safety Numbers\nWA: Security Codes", "Detects MitM key substitution via QR/60-digit verification and key-change alerts; Signal libsignal is open-source; WA faced WOOT '25 Prekey Pogo study.", "Def: Mod–Strong\nHrd: Strong", "SS-01 / SS-05"),
        ("3. Phone Number Privacy & Usernames", "Signal: Full Usernames\nWA: Number exposed", "Signal hides phone number from chat recipients by default and disables number lookup ('Nobody') via usernames; WA exposes phone numbers to contacts/groups.", "Signal: Strong\nWA: Limited", "SS-02"),
        ("4. Contact Discovery & Address Book", "Signal: Enclave Discovery\nWA: Contact Upload", "Signal uses SGX/enclave Private Contact Discovery so servers never see address books (OS permission revocable); WA uploads phone numbers for matching.", "Signal: Strong\nWA: Weak", "SS-02 / SS-06"),
        ("5. Registration Lock & 2FA / Passkeys", "Signal: PIN + Reg Lock\nWA: 2FA + Passkeys", "Defends against SIM-swap hijacking in India. Signal Registration Lock requires PIN for 7 days; WA supports alphanumeric 2FA and hardware Passkeys.", "Def: Partial/Weak\nHrd: Strong (Both)", "SS-03 / SS-06"),
        ("6. Sealed Sender & Routing Metadata", "Signal: Sealed Sender\nWA: Server routing logs", "Signal seals sender identity from its servers for contacts (opt-in for all), limiting social-graph logging; WA processes sender, recipient, and timestamp metadata.", "Signal: Strong\nWA: Weak", "Doc / SS-02"),
        ("7. Call IP Address Protection", "Signal: Always Relay\nWA: Protect IP in Calls", "Direct P2P VoIP reveals caller IP addresses to peers; enabling call relay routes audio/video through platform servers to mask user IP and approximate location.", "Def: P2P (Exposed)\nHrd: Relayed (Both)", "SS-04 / SS-07"),
        ("8. Cloud & Local Backup Encryption", "Signal: Opt-in Secure\nWA: Opt-in E2EE Cloud", "WA Google Drive/iCloud backups are plaintext to cloud providers by default unless E2EE Backups (Passkey/64-digit key) are enabled. Signal avoids unencrypted cloud backups.", "WA Def: Weak\nHrd: Strong (Both)", "SS-03 / SS-08"),
        ("9. Profile & Activity Visibility", "Signal: No Last Seen\nWA: Granular toggles", "Signal omits Last Seen/Online broadcasts entirely; WA defaults expose Last Seen/Photo broadly until restricted to Contacts/Nobody and read receipts are turned off.", "WA Def: Weak\nHrd: Strong (Both)", "SS-02 / SS-05"),
        ("10. Disappearing Messages & Retention", "Both: Default Timer", "Auto-deletes local messages after set durations (24h–90d), reducing post-compromise data residue (does not block recipient camera capture).", "Def: Off (Both)\nHrd: Configured", "SS-04 / SS-07"),
        ("11. App Lock, Capture & Chat Lock", "Signal: Screen Lock/Sec\nWA: Chat Lock + Strict", "Signal Screen Security blocks Android screenshots & recent-app previews; WA offers biometric Chat Lock, Advanced Chat Privacy (no export/AI), and Strict Account Settings.", "Def: Basic\nHrd: Strong (Both)", "SS-04 / SS-07"),
        ("12. Linked Devices & Session Audit", "Both: Device Dashboard", "Displays active Desktop/iPad sessions with immediate remote revocation, preventing silent unauthorized companion-device persistence.", "Def: Mod\nHrd: Strong (Both)", "SS-03 / SS-06"),
    ]

    ftbl = doc.add_table(rows=len(feature_rows) + 1, cols=5)
    fheaders = ["Feature / Control", "Platform Availability", "How It Protects User Data (Mechanism & Threat Mitigated)", "Default vs. Hardened", "Evidence"]
    for c, h in enumerate(fheaders):
        ftbl.cell(0, c).text = h
    for r_i, row_data in enumerate(feature_rows, start=1):
        for c_i, val in enumerate(row_data):
            ftbl.cell(r_i, c_i).text = val
    style_compact_table(ftbl, [1.28, 1.18, 2.82, 1.07, 0.72], font_pt=8.5)

    # =========================================================================
    # PAGE 4: ORIGINAL UI EVIDENCE PANELS (PII-REDACTED)
    # =========================================================================
    doc.add_page_break()
    add_h1(doc, "4. Original UI Evidence (Samsung S24 Ultra, Android 17 / One UI 9.0)")
    add_body(
        doc,
        "Original UI captures on Samsung S24 Ultra (Android 17) corroborate visible controls (crossed-checked with iPadOS & Windows). "
        "Notably, Signal v8.37.3 enables Screen Security by default (blocking Android screenshots until manually toggled off), while "
        "WhatsApp v2.26.46.82 illustrates the Privacy Paradox: 2FA and Passkeys were active, yet the 17.7 GB Google Drive backup remained unencrypted. "
        "All user PII (phone numbers and email addresses) is blurred prior to inclusion.",
        space_after=4.0,
    )

    evidence_slots = [
        ("Panel A: Signal v8.37.3 Fresh Setup (Register w/o Number) & Default Phone Privacy", "panel_signal_privacy.png"),
        ("Panel B: Signal Default Account (Reg Lock Off), Sealed Sender & Auto Key Verification", "panel_signal_security.png"),
        ("Panel C: WhatsApp v2.26.46.82 2FA (PII Masked) & Advanced (IP Relay / Strict Settings)", "panel_whatsapp_account.png"),
        ("Panel D: WhatsApp Privacy Paradox — 17.7 GB Backup (E2EE Off) vs. Passkey/Key Options", "panel_whatsapp_hardened.png"),
    ]

    ev_tbl = doc.add_table(rows=2, cols=2)
    ev_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(ev_tbl, "94A3B8")
    for idx, (caption, fname) in enumerate(evidence_slots):
        r_i, c_i = divmod(idx, 2)
        cell = ev_tbl.cell(r_i, c_i)
        cell.width = Inches(3.5)
        set_cell_margins(cell, top=55, bottom=55, left=65, right=65)
        set_cell_shading(cell, "F8FAFC")
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(3)

        img_path = REDACTED_DIR / fname
        if screenshot_manifest and fname in screenshot_manifest:
            img_path = Path(screenshot_manifest[fname])

        if img_path.exists():
            run_img = p.add_run()
            run_img.add_picture(str(img_path), width=Inches(3.25))
        else:
            run_ph = p.add_run(
                "\n[ ORIGINAL REDACTED UI SCREENSHOT PLACEHOLDER ]\n\n"
                f"Awaiting capture: {fname}\n(To be embedded & PII-blurred automatically via redact_pii.py)\n"
            )
            run_ph.italic = True
            run_ph.font.name = FONT_NAME
            run_ph.font.size = Pt(9.0)
            run_ph.font.color.rgb = MUTED

        pc = cell.add_paragraph()
        pc.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pc.paragraph_format.space_after = Pt(0)
        rc = pc.add_run(caption)
        rc.bold = True
        rc.font.name = FONT_NAME
        rc.font.size = Pt(8.5)
        rc.font.color.rgb = SLATE

    # =========================================================================
    # PAGES 5-6 (MAX 2 PAGES): MINI-TOOL & METHODOLOGY SUMMARY
    # =========================================================================
    doc.add_page_break()
    add_h1(doc, "5. Mini-Tool Summary: PrivacyScope & DS-PSI Methodology (2 Pages)")
    add_body(
        doc,
        "PrivacyScope is an interactive Python + Streamlit tool quantifying observable privacy and security posture on a 0–5 scale. "
        "Each of the 30 indicators is scored 0–5, weighted across 8 dimensions (total = 100), and aggregated via "
        "DS-PSI = [Σ (s_i · w_i)] / Σ w_i (for evaluated indicators i ∈ E), with Configuration Uplift ΔS = HPS − DPS. "
        "Unverified indicators are marked NE (excluded from denominator) while lowering Evidence Coverage %.",
        space_after=2.5,
    )

    add_h2(doc, "5.1 Duo-State Ratings, Dimension Breakdown & Configuration Uplift")
    score_tbl = doc.add_table(rows=len(summary["signal_default"]["dimensions"]) + 2, cols=6)
    sheaders = ["Assessment Dimension", "Wt (%)", "Signal Def", "Signal Hrd", "WA Def", "WA Hrd"]
    for c, h in enumerate(sheaders):
        score_tbl.cell(0, c).text = h

    for i, dim in enumerate(summary["signal_default"]["dimensions"], start=1):
        sd = dim["score_5"]
        sh = summary["signal_hardened"]["dimensions"][i - 1]["score_5"]
        wd = summary["whatsapp_default"]["dimensions"][i - 1]["score_5"]
        wh = summary["whatsapp_hardened"]["dimensions"][i - 1]["score_5"]
        vals = [dim["dimension_name"], str(dim["weight"]), f"{sd:.2f}", f"{sh:.2f}", f"{wd:.2f}", f"{wh:.2f}"]
        for c, v in enumerate(vals):
            score_tbl.cell(i, c).text = v

    tot_row = len(summary["signal_default"]["dimensions"]) + 1
    tot_vals = [
        "Overall DS-PSI Rating (out of 5.00)",
        "100",
        f"{summary['signal_default']['score_5']:.2f}",
        f"{summary['signal_hardened']['score_5']:.2f} (+{summary['signal_uplift_5']:.2f})",
        f"{summary['whatsapp_default']['score_5']:.2f}",
        f"{summary['whatsapp_hardened']['score_5']:.2f} (+{summary['whatsapp_uplift_5']:.2f})",
    ]
    for c, v in enumerate(tot_vals):
        score_tbl.cell(tot_row, c).text = v
    style_compact_table(score_tbl, [2.45, 0.65, 0.85, 1.10, 0.85, 1.15], font_pt=8.5)
    for c in range(6):
        set_cell_shading(score_tbl.cell(tot_row, c), "DBEAFE")
        for r in score_tbl.cell(tot_row, c).paragraphs[0].runs:
            r.bold = True

    p_fig1 = doc.add_paragraph()
    p_fig1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_fig1.paragraph_format.space_before = Pt(3)
    p_fig1.paragraph_format.space_after = Pt(1)
    p_fig1.add_run().add_picture(str(ASSETS_DIR / "ds_psi_overview.png"), width=Inches(5.0))

    p_cap1 = doc.add_paragraph()
    p_cap1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap1.paragraph_format.space_after = Pt(3)
    rc1 = p_cap1.add_run("Figure 1: Overall Duo-State DS-PSI Ratings (0–5) & Configuration Uplift.")
    rc1.italic = True
    rc1.font.name = FONT_NAME
    rc1.font.size = Pt(8.5)
    rc1.font.color.rgb = MUTED

    p_fig2 = doc.add_paragraph()
    p_fig2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_fig2.paragraph_format.space_before = Pt(2)
    p_fig2.paragraph_format.space_after = Pt(1)
    p_fig2.add_run().add_picture(str(ASSETS_DIR / "ds_psi_dimensions.png"), width=Inches(5.8))

    p_cap2 = doc.add_paragraph()
    p_cap2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap2.paragraph_format.space_after = Pt(3)
    rc2 = p_cap2.add_run("Figure 2: 8-Dimension DS-PSI Comparison showing architectural ceilings vs. configurable controls.")
    rc2.italic = True
    rc2.font.name = FONT_NAME
    rc2.font.size = Pt(8.5)
    rc2.font.color.rgb = MUTED

    add_h2(doc, "5.2 Interactive Tool Modules & Sensitivity Validation")
    add_body(
        doc,
        "The Streamlit app (privacyscope/app.py) provides five modules: Executive Dashboard, Dual-State & Sensitivity Radar, "
        "Interactive Privacy Paradox Simulator (Perceived vs. Actual Score while locking non-configurable architecture indicators), "
        "30-Indicator Evidence Ledger (Confidence Grades A–D), and India DPDP Context.",
        space_after=2.5,
    )

    p_fig3 = doc.add_paragraph()
    p_fig3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_fig3.paragraph_format.space_before = Pt(2)
    p_fig3.paragraph_format.space_after = Pt(1)
    p_fig3.add_run().add_picture(str(ASSETS_DIR / "ds_psi_sensitivity.png"), width=Inches(5.2))

    p_cap3 = doc.add_paragraph()
    p_cap3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap3.paragraph_format.space_after = Pt(2)
    rc3 = p_cap3.add_run(
        "Figure 3: Weight Sensitivity Analysis — Signal Hardened leads under all 5 weighting schemes; "
        "WhatsApp Hardened overtakes Signal Default only under User-Control-Heavy weights (3.55 vs. 3.37)."
    )
    rc3.italic = True
    rc3.font.name = FONT_NAME
    rc3.font.size = Pt(8.5)
    rc3.font.color.rgb = MUTED

    # =========================================================================
    # PAGE 7: COMPARATIVE INSIGHTS, LIMITATIONS & REFERENCES
    # =========================================================================
    doc.add_page_break()
    add_h1(doc, "6. Comparative Insights, Scope Limitations & Recommendations")
    add_bullet(
        doc,
        "Privacy by Default vs. Privacy by Choice: ",
        "Signal delivers strong protection automatically (3.68/5 default), whereas WhatsApp requires active hardening (+1.19 uplift), "
        "notably enabling E2EE Cloud Backups, Two-Step Verification/Passkeys, and IP Call Relay."
    )
    add_bullet(
        doc,
        "Structural Ceiling on Configuration: ",
        "User toggles cannot alter architectural choices: WhatsApp's non-EEA telemetry, Meta-company sharing (despite CCI scrutiny), "
        "lack of Sealed Sender, and closed-source client cap its hardened score at 3.21/5."
    )
    add_bullet(
        doc,
        "Security–Availability Trade-off & Limitations: ",
        "Signal's strict minimization risks permanent chat loss if both device and 64-char key are lost. PrivacyScope evaluates observable "
        "Android 17 controls and published specs (India baseline); it is not a server penetration test."
    )

    add_h1(doc, "7. References")
    refs = [
        "1. Chamorro-Premuzic, T., & Nahai, N. (2017). Why We're So Hypocritical About Online Privacy. Harvard Business Review, H03N00.",
        "2. Competition Commission of India (CCI). (2024). Suo Motu Case No. 01 of 2021 (WhatsApp Privacy Policy) — ₹213.14 Cr Order.",
        "3. Cote, C. (2021). Data Privacy: 4 Things Every Business Professional Should Know. Harvard Business School Online.",
        "4. Gegenhuber, G. K., Frenzel, P. É., Günther, M., & Judmayer, A. (2025). Prekey Pogo: Security and Privacy Issues in WhatsApp's Handshake. USENIX WOOT '25.",
        "5. Isik, Ö., & Duke, L. S. (2022). Mastercard's Ethical Approach to Governing AI. IMD Case IM1225.",
        "6. MeitY, Government of India. (2025). Digital Personal Data Protection Rules, 2025 (G.S.R. 846(E)) & DPDP Act, 2023.",
        "7. NCC Group. (2021). Public Report: WhatsApp End-to-End Encrypted Backups Security Assessment.",
        "8. Rahnama, H., & Pentland, A. (2022). The New Rules of Data Privacy. Harvard Business Review.",
        "9. Signal Foundation. (2025–2026). Support & Engineering Docs: Phone Number Privacy, Signal PIN, Sealed Sender, Secure Backups, Screen Security, BigBrother.",
        "10. WhatsApp LLC. (2025–2026). Privacy Policy (Non-EEA/India), FAQ & Engineering Blog: E2EE Backups, Passkeys & 2FA, Protect IP in Calls, Advanced Chat Privacy, Strict Account Settings.",
    ]
    for ref in refs:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(1.5)
        p.paragraph_format.line_spacing = 1.05
        r = p.add_run(ref)
        r.font.name = FONT_NAME
        r.font.size = Pt(9.0)
        r.font.color.rgb = BLACK

    doc.save(OUTPUT_DOCX)
    return OUTPUT_DOCX


if __name__ == "__main__":
    out = build_report()
    print("Generated:", out)
