"""Build the SpecForge internship report PDF (ReportLab, two passes for page numbers)."""
import os, re, sys, html
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER, TA_LEFT
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Image, Table,
                                TableStyle, PageBreak, KeepTogether, NextPageTemplate, CondPageBreak)
from PIL import Image as PILImage

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "fig")
OUTPUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "SpecForge_Internship_Report.pdf")

# ---------------------------------------------------------------- details to fill in
D = dict(
    name="Advait Kaushal",
    roll="[University Roll No.]",
    mentor="[Mentor Name]",
    designation="[Designation]",
    start="[Start Date]", end="[End Date]", grade="[Grade]",
    session="Session 2026-27",
)
TITLE = "SpecForge: AI-Guided Idea-to-Specification Platform"
SUBTITLE = ("A Schema-Anchored Conversational Interview Engine with Forced Tool-Use, Multi-Provider LLM "
            "Support, and Versioned Specification Generation")

W, H = A4
LM = RM = 72; TM = 72; BM = 64
TW = W - LM - RM

# ---------------------------------------------------------------- styles
body = ParagraphStyle("body", fontName="Times-Roman", fontSize=11.5, leading=17.2, alignment=TA_JUSTIFY, spaceAfter=7)
bullet = ParagraphStyle("bullet", parent=body, spaceAfter=4)
h_chap = ParagraphStyle("chap", fontName="Times-Bold", fontSize=15.5, leading=22, alignment=TA_CENTER, spaceAfter=4)
h2 = ParagraphStyle("h2", fontName="Times-Bold", fontSize=13, leading=17, spaceBefore=12, spaceAfter=4, keepWithNext=1)
h3 = ParagraphStyle("h3", fontName="Times-Bold", fontSize=11.5, leading=15, spaceBefore=8, spaceAfter=3, keepWithNext=1)
cap = ParagraphStyle("cap", fontName="Times-Bold", fontSize=10.5, leading=13, alignment=TA_CENTER, spaceBefore=4, spaceAfter=12)
tcap = ParagraphStyle("tcap", parent=cap, spaceBefore=6, spaceAfter=8)
cell = ParagraphStyle("cell", fontName="Times-Roman", fontSize=9.3, leading=11.6, alignment=TA_LEFT)
cellb = ParagraphStyle("cellb", parent=cell, fontName="Times-Bold")
cellh = ParagraphStyle("cellh", parent=cell, fontName="Times-Bold", alignment=TA_CENTER)
cellc = ParagraphStyle("cellc", parent=cell, alignment=TA_CENTER)
ref = ParagraphStyle("ref", fontName="Times-Roman", fontSize=10.6, leading=14, leftIndent=20, firstLineIndent=-20, spaceAfter=6)
center = lambda size, bold=False, lead=None, after=4, italic=False: ParagraphStyle(
    "c", fontName="Times-BoldItalic" if bold and italic else "Times-Bold" if bold else "Times-Italic" if italic else "Times-Roman",
    fontSize=size, leading=lead or size * 1.3, alignment=TA_CENTER, spaceAfter=after)


from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
pdfmetrics.registerFont(TTFont("DVS", "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"))


def _fallback(m):
    return '<font name="DVS" size="10.5">' + m.group(0) + '</font>'


def uni(s):
    out = []
    for ch in s:
        try:
            ch.encode("cp1252"); out.append(ch)
        except UnicodeEncodeError:
            out.append("\x00" + ch + "\x01")
    s = "".join(out)
    return re.sub("\x00(.)\x01", lambda m: '<font name="DVS" size="10.5">' + m.group(1) + '</font>', s)


def md(s):
    """Tiny markup: **bold**, *italic*, `code`, x_{sub}; everything else escaped."""
    s = html.escape(s, quote=False)
    s = re.sub(r"_\{([^}]+)\}", r"<sub>\1</sub>", s)
    s = re.sub(r"`([^`]+)`", r'<font name="Courier" size="10.6">\1</font>', s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<i>\1</i>", s)
    return uni(s)


# ---------------------------------------------------------------- doc with page-number tracking
class Doc(BaseDocTemplate):
    def __init__(self, fn, marks, **kw):
        super().__init__(fn, pagesize=A4, leftMargin=LM, rightMargin=RM, topMargin=TM, bottomMargin=BM,
                         title=TITLE, author=D["name"], **kw)
        fr = Frame(LM, BM, TW, H - TM - BM, id="f", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        self.addPageTemplates([PageTemplate("front", [fr]), PageTemplate("body", [fr], onPage=self.number)])
        self.marks = marks  # filled during build
        self.body_start = None

    def number(self, canv, doc):
        if self.body_start is None:
            self.body_start = canv.getPageNumber()
        canv.setFont("Times-Roman", 10.5)
        canv.drawCentredString(W / 2, 34, str(canv.getPageNumber() - self.body_start + 1))

    def afterFlowable(self, f):
        key = getattr(f, "_mark", None)
        if key and self.body_start is not None:
            page = self.page - self.body_start + 1
            top = self.frame._y + f._h_est >= self.frame._y1 + self.frame._height - 2
            self.marks.setdefault(key, (page, top))


def mark(flow, key, h_est=20):
    flow._mark = key; flow._h_est = h_est
    return flow


# ---------------------------------------------------------------- content helpers
S = []          # story
TOC = []        # (level, number, title, key)
FIGS = []       # (no, desc, key)
TABS = []
EQN = [0]


def chapter(no, title):
    if S:
        S.append(PageBreak())
    k = f"ch{no}"
    S.append(Spacer(1, 6))
    S.append(mark(Paragraph(f"Chapter {no}", h_chap), k))
    S.append(Paragraph(title, h_chap)); S.append(Spacer(1, 14))
    TOC.append((1, f"Chapter {no}", title, k))


def sec(num, title, toc=True):
    k = f"s{num}"
    S.append(CondPageBreak(60))
    S.append(mark(Paragraph(f"{num} {md(title)}", h2), k))
    if toc:
        TOC.append((2, num, title, k))


def sub(num, title):
    S.append(CondPageBreak(48))
    S.append(Paragraph(f"{num} {md(title)}", h3))


def p(t):
    S.append(Paragraph(md(t), body))


def bl(items, numbered=False):
    for i, it in enumerate(items):
        lead = f"{i + 1}. " if numbered else "• "
        if isinstance(it, tuple):
            S.append(Paragraph(lead + f"<b>{md(it[0])}</b> " + md(it[1]), bullet))
        else:
            S.append(Paragraph(lead + md(it), bullet))
    S[-1].style = ParagraphStyle("lastb", parent=bullet, spaceAfter=9)


def il(items):
    """italic-lead numbered list like the reference's literature survey."""
    for i, (a, b) in enumerate(items):
        S.append(Paragraph(f"{i + 1}. <i>{md(a)}</i> " + md(b), bullet))
    S[-1].style = ParagraphStyle("lastb", parent=bullet, spaceAfter=9)


def fig(no, fname, desc, width=TW * 0.98, maxh=600):
    path = os.path.join(FIG, fname)
    iw, ih = PILImage.open(path).size
    w = width; h = w * ih / iw
    if h > maxh:
        h = maxh; w = h * iw / ih
    k = f"fig{no}"
    c = mark(Paragraph(f"Figure {no} {md(desc)}", cap), k)
    S.append(KeepTogether([Spacer(1, 4), Image(path, width=w, height=h), c]))
    FIGS.append((f"Figure {no}", desc, k))


def eq(fname, scale=0.36):
    EQN[0] += 1
    path = os.path.join(FIG, fname)
    iw, ih = PILImage.open(path).size
    w = iw * scale; h = ih * scale
    if w > TW - 60:
        w = TW - 60; h = w * ih / iw
    num = Paragraph(f"<b>(3.{EQN[0]})</b>", ParagraphStyle("en", fontName="Times-Bold", fontSize=11, alignment=2))
    t = Table([[Image(path, width=w, height=h), num]], colWidths=[TW - 50, 50])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("ALIGN", (0, 0), (0, 0), "CENTER"),
                           ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                           ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    S.append(t)
    return f"Equation (3.{EQN[0]})"


def table(no, desc, header, rows, widths, boldcol=None, center_cols=(), result_col=None):
    k = f"tab{no}"
    data = [[Paragraph(md(h), cellh) for h in header]]
    for r in rows:
        line = []
        for j, v in enumerate(r):
            st = cellb if j == boldcol else cellc if j in center_cols else cell
            if result_col is not None and j == result_col:
                st = cellh
                v = v
            line.append(Paragraph(md(v), st))
        data.append(line)
    tw = sum(widths)
    t = Table(data, colWidths=[w * TW / tw for w in widths], repeatRows=1)
    style = [("GRID", (0, 0), (-1, -1), 0.6, colors.black), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
             ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
             ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5)]
    if result_col is not None:
        for i, r in enumerate(rows):
            if r[result_col].startswith("FAIL"):
                style.append(("TEXTCOLOR", (result_col, i + 1), (result_col, i + 1), colors.HexColor("#b00020")))
    t.setStyle(TableStyle(style))
    c = mark(Paragraph(f"Table {no} {md(desc)}", tcap), k)
    S.append(CondPageBreak(120))
    S.append(c); S.append(t); S.append(Spacer(1, 10))
    TABS.append((f"Table {no}", desc, k))


# ================================================================= FRONT MATTER
def front(marks):
    F = []
    F.append(Spacer(1, 4))
    F.append(Paragraph("INTERNSHIP REPORT", center(20, True, after=10)))
    F.append(Paragraph("on", center(11, after=16)))
    F.append(Paragraph(TITLE.upper(), center(17.5, True, lead=23, after=8)))
    F.append(Paragraph(SUBTITLE.upper(), center(9, True, lead=12, after=18)))
    F.append(Paragraph("Submitted in partial fulfillment of the requirement for the award of the<br/>degree of",
                       center(11.5, lead=16, after=16)))
    F.append(Paragraph("BACHELOR OF TECHNOLOGY", center(15.5, True, after=4)))
    F.append(Paragraph("IN", center(10.5, True, after=4)))
    F.append(Paragraph("COMPUTER SCIENCE &amp; ENGINEERING", center(15.5, True, after=14)))
    F.append(Paragraph("Submitted by:", center(13, True, after=12)))
    t = Table([[Paragraph(f"<b>{D['name']}</b>", ParagraphStyle("l", fontName="Times-Bold", fontSize=12)),
                Paragraph(f"<b>{D['roll']}</b>", ParagraphStyle("r", fontName="Times-Bold", fontSize=12, alignment=2))]],
              colWidths=[TW / 2, TW / 2])
    t.setStyle(TableStyle([("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))
    F.append(t); F.append(Spacer(1, 12))
    F.append(Paragraph("Under the Mentorship of", center(13, True, after=8)))
    F.append(Paragraph(D["mentor"], center(14.5, True, after=4)))
    F.append(Paragraph(D["designation"], center(11.5, after=4)))
    F.append(Paragraph("Chingu Voyage 61 (Chingu.io)", center(12, True, after=4)))
    F.append(Paragraph(f"(Training Period: {D['start']} to {D['end']}  |  Evaluation Grade: {D['grade']})",
                       center(9.5, italic=True, after=14)))
    F.append(Image(os.path.join(HERE, "logo.png"), width=118, height=118)); F.append(Spacer(1, 16))
    for l in ["Department of Computer Science and Engineering", "Himachal Pradesh Technical University",
              "Main Campus, at Daruhi, Hamirpur (H.P.) - 177001", f"({D['session']})"]:
        F.append(Paragraph(l, center(13, True, lead=17, after=1)))
    F.append(PageBreak())

    # Declaration
    F.append(Spacer(1, 6))
    F.append(Paragraph("CANDIDATE'S DECLARATION", center(15, True, after=22)))
    F.append(Paragraph(
        f"I hereby certify that the work which is being presented in the internship report entitled "
        f"“<b>{TITLE} - {SUBTITLE}</b>” submitted in partial fulfillment of the requirements for the award of the "
        f"Degree of <b>Bachelor of Technology in Computer Science and Engineering</b> to <b>Himachal Pradesh Technical "
        f"University, Hamirpur</b> is an authentic record of my internship training carried out as a member of a remote, "
        f"cross-functional development team in <b>Chingu Voyage 61 (Chingu.io)</b> from <b>{D['start']} to {D['end']}</b> "
        f"under the mentorship of <b>{D['mentor']}</b>.", body))
    F.append(Spacer(1, 8))
    F.append(Paragraph(
        "The work presented in this report is original and has not been submitted elsewhere for the award of any other "
        "degree, diploma, or certificate. The interview engine, API layer, persistence model and client application "
        "documented herein were developed collaboratively by the Voyage team; the components, analysis, and "
        "documentation attributed to me in this report (summarised in Table 1.1) represent my own contribution, "
        f"completed with an evaluation grade of <b>{D['grade']}</b>.", body))
    F.append(Spacer(1, 70))
    for l, st in [(f"<b>{D['name']}</b>", "Times-Bold"), (f"University Roll No: <b>{D['roll']}</b>", "Times-Roman"),
                  ("Department of Computer Science &amp; Engineering", "Times-Roman"),
                  ("Himachal Pradesh Technical University, Hamirpur", "Times-Roman")]:
        F.append(Paragraph(l, ParagraphStyle("d", fontName=st, fontSize=11.5, leading=19)))
    F.append(PageBreak())

    # TOC
    F.append(Paragraph("Table of Contents", center(17, True, after=16)))
    rows = [[Paragraph("Chapter No.", cellh), Paragraph("Title", cellh), Paragraph("Page No.", cellh)]]
    bold_rows = []
    order = [e for e in TOC] + [(1, "", "References", "refs")]
    starts = [marks.get(k, (0, False)) for _, _, _, k in order]
    for i, (lvl, num, title, k) in enumerate(order):
        s, _ = starts[i]
        if lvl == 1:
            nxt = next((starts[j][0] for j in range(i + 1, len(order)) if order[j][0] == 1), None)
            e = (nxt - 1) if nxt else s
        else:
            nxt_s, nxt_top = starts[i + 1] if i + 1 < len(order) else (s, False)
            e = (nxt_s - 1 if nxt_top else nxt_s) if i + 1 < len(order) else s
            e = max(e, s)
        pg = f"{s}" if e <= s else f"{s}-{e}"
        if lvl == 1:
            rows.append([Paragraph(num, cellh), Paragraph(f"<b>{md(title)}</b>", cell), Paragraph(f"<b>{pg}</b>", cellc)])
            bold_rows.append(len(rows) - 1)
        else:
            rows.append([Paragraph("", cell), Paragraph("&nbsp;&nbsp;&nbsp;" + md(f"{num} {title}"), cell), Paragraph(pg, cellc)])
    t = Table(rows, colWidths=[TW * 0.18, TW * 0.64, TW * 0.18])
    t.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.9, colors.black), ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.black),
                           ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 3.2),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 4.2)]))
    F.append(t); F.append(PageBreak())

    # Lists
    def lst(title, items):
        F.append(Paragraph(title, center(17, True, after=12)))
        rows = [[Paragraph(x, cellh) for x in (title.split()[-1][:-1] + " No.", "Description", "Page No.")]]
        for no, desc, k in items:
            rows.append([Paragraph(no, cellc), Paragraph(md(desc), cellc), Paragraph(str(marks.get(k, (0,))[0]), cellc)])
        t = Table(rows, colWidths=[TW * 0.2, TW * 0.6, TW * 0.2])
        t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.6, colors.black), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                               ("TOPPADDING", (0, 0), (-1, -1), 4.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5.5)]))
        F.append(t); F.append(Spacer(1, 22))
    lst("List of Figures", FIGS)
    lst("List of Tables", TABS)
    F.append(NextPageTemplate("body")); F.append(PageBreak())
    return F


# ================================================================= CHAPTER 1
def ch1():
    chapter(1, "Introduction")
    sec("1.1", "Introduction")
    p("Large language models have made it trivially easy to produce code. Ask an assistant for a todo app and one "
      "appears in seconds. What these tools have not made easy is deciding *what* should be built. Most failed "
      "software projects do not fail because nobody could write a `for` loop; they fail because the requirements were "
      "vague, contradictory or silently incomplete, and the cost of discovering that rises sharply the later it happens. "
      "A specification that omits its non-goals invites scope creep; one that omits success criteria can never be "
      "declared finished; one that omits open questions hides the risk instead of recording it.")
    p("The project entitled **“SpecForge”** addresses this gap by building a web application that turns a "
      "developer's rough product idea into a structured, implementation-ready specification (a spec or PRD) through a "
      "conversation with an AI interviewer. It was built as part of **Chingu Voyage 61**, a remote, team-based "
      "software development programme in which developers collaborate in Agile sprints to ship a working product. "
      "The application is a full-stack **Next.js 16 / React 19** project with **PostgreSQL** persistence, deployed on "
      "Vercel with a Neon-hosted Postgres database, and supports Anthropic Claude, OpenAI GPT and Google Gemini models "
      "through a bring-your-own-key (BYOK) model.")
    p("The central design decision is that the interview is **schema-anchored**. A fixed schema of seven specification "
      "sections (problem and goal, core features, scope and non-goals, user flow, constraints and assumptions, success "
      "criteria, open questions) defines what “done” means, and the model is never trusted to say so in free "
      "prose. On every turn it is *forced* to call a tool, `update_interview`, whose arguments are the list of sections "
      "now satisfied and the single next question. Completion therefore becomes a deterministic set-membership check "
      "on the server rather than a judgement parsed out of a chat message. This report documents the architecture, "
      "API, algorithms, implementation and verification of that system.")

    sec("1.2", "Background of the System")
    p("Requirements engineering has long recognised the interview as the most widely used elicitation technique, and "
      "also as one of the most skill-dependent: a good analyst knows which question to ask next, notices what is still "
      "missing, and stops when the picture is complete. Templates such as IEEE 29148 or a company PRD template capture "
      "*what* a complete specification contains, but a blank template does not interview anybody. The developer is left "
      "to fill it in alone, which in practice means the comfortable sections (features) are written in detail and the "
      "uncomfortable ones (non-goals, success criteria, open questions) are skipped.")
    p("General-purpose AI chat assistants appear to solve this, since they will happily ask questions. However, a chat "
      "transcript has no notion of coverage. The assistant may ask five questions about the UI and none about "
      "constraints, may declare the specification complete whenever the conversation feels finished, and produces a "
      "different document structure every time. SpecForge combines the two ideas: the *structure* of a requirements "
      "template with the *adaptivity* of an interviewer, and connects them through structured LLM output so that "
      "progress is measurable, persistent and resumable.")

    sec("1.3", "Problem Statement")
    p("Building a reliable AI-guided specification tool requires solving four coupled problems: **(1) Completeness:** the "
      "interview must cover every section a buildable spec needs, including the ones users naturally avoid, and must "
      "not stop early; **(2) Output Reliability:** language models produce free text, yet the server must know "
      "precisely which sections are satisfied after every turn, so the signal has to be machine-readable and validated, "
      "never scraped from prose with regular expressions; **(3) Key Custody and Provider Choice:** a BYOK product must "
      "use the user's API key without storing it server-side, and should not lock the user into a single model vendor "
      "whose tool-calling format differs from the others; and **(4) Durability and Versioning:** an interview may span "
      "several sessions, a failed or dropped model call must never corrupt saved progress, and regenerating a spec must "
      "never destroy the previous version.")
    p("In addition, a Chingu Voyage is a time-boxed team project with several contributors working in parallel across "
      "time zones. The codebase therefore has to be split along clear seams (schema, state, engine, LLM adapter, "
      "repositories, route handlers, UI) so that different developers can build and test each piece independently. "
      "Existing tools address parts of this problem, but none combines guided elicitation, a deterministic completion "
      "criterion and a versioned, machine-readable output in a form a small team can build, study and extend.")

    sec("1.4", "Objectives")
    p("The primary objective of this project is to design, implement, test and document SpecForge, a web platform in "
      "which an AI interviewer converges on a complete, structured specification. The specific objectives are:")
    bl([
        "To define a single-source-of-truth schema of seven specification sections that drives the interview prompt, "
        "the progress checklist and the final document structure.",
        "To implement a pure, immutable interview-state module with additive section satisfaction and a deterministic "
        "convergence predicate.",
        "To build an interview engine that asks exactly one question per turn, targets only unsatisfied sections, and "
        "obtains its state update through a forced, validated tool call.",
        "To provide an LLM client abstraction that presents one interface over Anthropic, OpenAI and Google Gemini, "
        "translating tool-calling formats so that the engine is provider-agnostic.",
        "To implement a magic-link workspace model with project CRUD, strict workspace scoping and token-based "
        "authentication on every API route.",
        "To persist conversations atomically (a turn is committed only when it fully succeeds) and to store generated "
        "specifications as append-only, numbered versions.",
        "To generate a final specification as both human-readable Markdown and a machine-readable JSON object keyed by "
        "section, downloadable as a `.md` file.",
        "To build a responsive client with an API-key gate, workspace dashboard, live progress checklist and spec view, "
        "and to deploy it to production.",
        "To validate the system with an automated Vitest suite and an end-to-end demo, and to report the results, "
        "including failures, honestly.",
    ], numbered=True)

    sec("1.5", "Scope of Project")
    p("The scope of SpecForge covers the journey from a committed idea to a downloadable specification, across the "
      "following domains:")
    bl([
        ("Elicitation Scope:", "An AI-led, one-question-at-a-time interview over seven fixed sections, with a live "
         "checklist and percentage progress, which locks once every section is satisfied."),
        ("Generation Scope:", "A one-click compilation of the full transcript into a Markdown PRD plus a structured "
         "`schema_json` object, with regeneration creating version 2, 3 and so on."),
        ("Workspace Scope:", "Password-less, bookmarkable workspaces identified by a UUID magic token, each holding "
         "many projects that can be created, listed, renamed and deleted."),
        ("Provider Scope:", "Bring-your-own key for Anthropic (Claude Sonnet 4.6), OpenAI (GPT-4o) or Google (Gemini "
         "2.5 Pro), held in the browser's `localStorage` and sent per request in headers."),
        ("Prototype Scope:", "A second application, the *Developer Delivery Console* (`mvp/`), exploring the next stage "
         "of the product: email/password accounts with Auth.js, user-owned projects, problem statements and a "
         "requirements board with priority and status."),
        ("Delimited Boundaries:", "Market validation, implementation planning, issue creation, code generation and "
         "repository integration are deliberately out of scope for this first sub-project; they are documented as "
         "deferred seams and discussed in Chapter 5."),
    ])

    sec("1.6", "Applications of the Project")
    p("Because the schema, engine and transport are cleanly separated, the platform can be applied in several settings:")
    bl([
        ("1. Indie Developers and Hackathon Teams:", "A solo developer can turn a fuzzy idea into a scoped spec in a "
         "few minutes before writing any code, with non-goals recorded explicitly as a guard against scope creep."),
        ("2. Input for AI Coding Agents:", "The generated Markdown is a natural hand-off artefact for coding agents such "
         "as Claude Code or Cursor, which perform markedly better with an explicit specification than with a one-line "
         "prompt."),
        ("3. Student and Capstone Projects:", "Students can produce the problem statement, scope, constraints and "
         "success criteria that academic project proposals require, in a consistent structure."),
        ("4. Product Discovery in Small Companies:", "Product managers can run a structured intake with a stakeholder "
         "and keep each version of the resulting PRD."),
        ("5. Teaching Structured LLM Output:", "The codebase is a compact reference for forced tool-use, provider "
         "adapters, immutable state and atomic persistence, which makes it useful for coursework on applied AI "
         "engineering."),
        ("6. Template for Other Guided Workflows:", "Replacing the seven sections with another schema (an incident "
         "post-mortem, a research proposal, a bug report) reuses the same engine unchanged."),
    ])

    sec("1.7", "Summary of Key Contributions")
    p("In summary, SpecForge makes three practical contributions: **(1) Deterministic Completion:** a fixed section "
      "schema, monotone interview state and forced tool calls make “are we done?” a set equality on the "
      "server rather than a guess by the model; **(2) Failure-Safe Persistence:** a turn is committed in a single "
      "atomic write only after the model's output has been validated, and specs are append-only versions guarded by "
      "a row lock, so neither a dropped request nor a regeneration can lose work; and **(3) Provider-Agnostic BYOK "
      "Design:** one `LLMClient` interface hides the differences between three vendors' tool-calling APIs, while the "
      "user's key never leaves their control.")

    sec("1.8", "Individual Contribution")
    p("SpecForge was built by a four-member Voyage team. The repository history (25 commits across 24 merged pull "
      "requests) attributes the work as summarised in Table 1.1. I authored 16 of the 25 commits, covering the "
      "project scaffold, the interview domain core, the workspace and project API, the retrieval routes and their "
      "test suite, the multi-provider LLM client and the entire Developer Delivery Console prototype. The spec "
      "generator, database schema, original LLM client abstraction and the bulk of the SpecForge user interface were "
      "built by teammates and are described in this report for completeness.")
    table("1.1", "Contribution Summary by Pull Request (from Repository History)",
          ["Work Item (Story)", "Pull Request(s)", "Author", "Description"],
          [["E1-S1 Project scaffold", "#47", "Advait (self)", "Next.js + TypeScript app with Vitest and ESLint configured"],
           ["E2-S1 Spec schema", "#51", "Advait (self)", "Seven `SPEC_SECTIONS` with ids, labels and guidance"],
           ["E2-S2 Interview state", "#52", "Advait (self)", "Immutable state, additive satisfaction, `isConverged()`"],
           ["E2-S4 Interview engine", "#56", "Advait (self)", "Turn orchestration with forced `update_interview` tool; workspace/project repositories"],
           ["E4/E5 Workspace & project API", "#60", "Advait (self)", "Workspace auth, project CRUD routes, conversation and spec repositories with tests"],
           ["Retrieval endpoints", "#65", "Advait (self)", "Chat and spec routes plus a 450-line route test suite"],
           ["Multi-provider LLM client", "#69", "Advait (self)", "OpenAI/Gemini adapter, key-prefix detection, env fallback, API-key gate updates"],
           ["Delivery Console prototype", "#71-#79", "Advait (self)", "UI kit, landing page, Auth.js accounts, requirements CRUD, problem statement, deploy"],
           ["Documentation", "#62", "Advait (self)", "Project README: setup, API reference, data model"],
           ["E1-S2 Database schema", "#49, #50", "Stamatis Kamisakis", "PostgreSQL schema and connection helper"],
           ["E2-S3 LLM client abstraction", "#53", "Stamatis Kamisakis", "Original `LLMClient` interface over the Anthropic SDK"],
           ["E3-S1 Spec generator", "#58", "Stamatis Kamisakis", "`generateSpec()` with forced `emit_spec` tool"],
           ["Workspace UI & dashboard", "#68", "Nikhil Rajgarhia", "Dashboard, API-key gate, project detail client, styling"],
           ["Design & work breakdown", "#18", "Fouad", "Design spec and epic/story breakdown (E1-E7)"]],
          [1.35, 0.8, 1.0, 2.6], boldcol=0)


# ================================================================= CHAPTER 2
def ch2():
    chapter(2, "Literature Survey")
    sec("2.1", "Introduction")
    p("Turning an idea into a specification sits at the intersection of two bodies of work. The first is requirements "
      "engineering, which since the 1970s has studied how to elicit, document and validate requirements, and which "
      "produced the empirical observation, popularised by Boehm, that defects introduced during requirements are the "
      "most expensive to fix once they reach later phases. The second is the much younger field of applied large "
      "language models, in particular the move from free-text generation to *structured* output through tool use or "
      "function calling, which makes it possible to embed a model inside a deterministic program.")
    p("This chapter reviews four families of existing approaches, identifies the gaps relevant to a small team building "
      "an AI-guided specification product, and compares them with the proposed system.")

    sec("2.2", "Existing Systems")
    p("Existing ways of producing a software specification can be grouped into the following categories:")
    sub("2.2.1", "Template-Driven Requirements Documents (IEEE 29148, PRD Templates)")
    p("The traditional approach is a document template: the IEEE 830 software requirements specification, its successor "
      "ISO/IEC/IEEE 29148, or a company PRD template in Notion or Confluence. Templates encode decades of experience "
      "about what a complete specification contains, but they have structural weaknesses for an individual developer:")
    il([("Passive Structure:", "a template lists headings but does not ask questions. Users fill in what they already "
         "know and leave the hard sections empty or write “TBD”."),
        ("Heavyweight for Small Projects:", "standards-grade templates run to dozens of headings designed for contractual "
         "projects, so solo developers and hackathon teams tend to skip them entirely."),
        ("No Completeness Signal:", "nothing tells the author that the success criteria are missing or that the "
         "non-goals contradict the feature list.")])
    sub("2.2.2", "General-Purpose AI Chat Assistants")
    p("Assistants such as ChatGPT, Claude or Gemini can be prompted to “interview me and write a PRD”. This "
      "is adaptive and fast, but as a product it has clear limitations:")
    bl([("No Coverage Model:", "the assistant has no explicit record of which sections are covered; whether it asks "
         "about constraints depends on the conversation, and it may finish early."),
        ("Unstructured Output:", "the final document's structure varies between runs and cannot be consumed reliably by "
         "another program."),
        ("Ephemeral State:", "progress lives in a chat thread, with no versioning of the resulting specification and no "
         "project organisation.")])
    sub("2.2.3", "Spec-Driven AI Development Tools and AI App Builders")
    p("A newer category of tools places a specification at the centre of AI-assisted coding. GitHub's open-source Spec "
      "Kit and AWS's Kiro IDE, for example, promote a spec-driven workflow in which requirements, a design and a task "
      "list are written before code is generated. At the other end, AI app builders such as v0, Bolt or Lovable go "
      "straight from a prompt to a running application. These systems show the value of an explicit specification, "
      "but they leave a gap that SpecForge targets:")
    il([("Assumes the Spec Author Knows What to Write:", "spec-driven tools largely generate or refine a spec from the "
         "user's initial description inside a coding environment; they are not designed as a guided elicitation "
         "interview for someone who has only a rough idea."),
        ("Coupled to an IDE or Generator:", "the specification is a means to code generation inside one product, rather "
         "than a standalone, portable artefact."),
        ("Skipping the Spec Entirely:", "prompt-to-app builders optimise for a fast demo, and the implicit requirements "
         "are only discovered when the generated app is wrong.")])
    sub("2.2.4", "The Reliability Problem of LLM Output")
    p("The research and practitioner literature on language models emphasises that free-text output is unsuitable as a "
      "control signal. A model asked to “say DONE when finished” may paraphrase, hedge or hallucinate "
      "completion. Tool use (Anthropic) and function calling (OpenAI, and Gemini through its OpenAI-compatible endpoint) "
      "address this by letting the caller declare a JSON schema and, crucially, *force* the model to respond by calling "
      "a named tool. The output is then a structured object that can be validated like any other input at a trust "
      "boundary. The remaining difficulty is that each vendor uses a different message and tool format, so a product "
      "that wants provider choice needs an adapter layer, which is a classic application of the Adapter pattern.")

    sec("2.3", "Need for the Proposed System")
    p("The survey shows a gap between templates that are complete but passive, chat assistants that are adaptive but "
      "unstructured, and spec-driven coding tools that assume the specification author already knows what to write. "
      "SpecForge targets that gap through six design commitments:")
    bl([("1. Schema-Anchored Interview:", "a fixed seven-section schema defines completeness, and the interviewer "
         "always targets the sections that are still unsatisfied."),
        ("2. Forced, Validated Tool Calls:", "every turn returns `satisfied_section_ids` and `next_question` through a "
         "forced tool call, which the server validates before accepting."),
        ("3. Deterministic Convergence:", "completion is the set equality σ = S evaluated in code, and the chat "
         "locks when it holds."),
        ("4. Atomic, Versioned Persistence:", "a turn is saved in one write only after it succeeds, and specs are "
         "append-only versions, so failures are retryable and history is never overwritten."),
        ("5. Provider-Agnostic BYOK:", "one interface over three vendors, with the key held by the user's browser rather "
         "than the server's database."),
        ("6. Portable Dual Output:", "a Markdown PRD for people and a JSON object keyed by section id for downstream "
         "tools, such as an implementation planner or a coding agent.")])
    sub("2.3.1", "Summary of Architectural Objectives")
    p("Synthesising these points, the proposed system must combine the completeness of a requirements template with the "
      "adaptivity of an interviewer, while treating the language model as an untrusted component whose output is "
      "validated at a boundary. Chapter 3 describes how the architecture achieves this.")

    sec("2.4", "Comparative Analysis")
    p("Table 2.1 compares the four families of existing approaches with SpecForge across the dimensions that mattered "
      "most to the design. Values for third-party products describe their general, publicly documented approach.")
    table("2.1", "Comparison between Existing Specification Approaches and SpecForge",
          ["Dimension", "Template Document", "AI Chat Assistant", "Spec-Driven AI Tool", "SpecForge (Proposed)"],
          [["Elicitation", "None (user fills in)", "Adaptive, unguided", "Generated from initial prompt", "**Adaptive, schema-guided interview**"],
           ["Completeness signal", "None", "Model's opinion", "Partial / tool-specific", "**Deterministic σ = S check**"],
           ["Output structure", "Fixed headings", "Varies per run", "Tool-specific files", "**Fixed 7 sections, MD + JSON**"],
           ["Progress tracking", "Manual", "None", "Task lists", "**Live checklist and % per turn**"],
           ["Versioning", "Manual / doc history", "None", "Via VCS", "**Append-only spec versions**"],
           ["Model choice", "N/A", "Vendor's own", "Usually fixed", "**Claude, GPT-4o, Gemini (BYOK)**"],
           ["Failure handling", "N/A", "Retry by user", "Varies", "**Atomic turn commit; retryable**"],
           ["Portability", "High", "Copy-paste", "Coupled to IDE", "**Standalone .md download**"],
           ["Effort for a solo dev", "High", "Low", "Medium", "**Low**"]],
          [1.05, 1.0, 1.0, 1.05, 1.35])
    sub("2.4.1", "Analytical Synthesis of Comparative Findings")
    p("As Table 2.1 shows, SpecForge adopts the structural guarantees of a template (fixed sections, a definable notion "
      "of complete) while keeping the low effort of a chat assistant. The table is also honest about the trade-offs. "
      "Completeness here is only as good as the model's judgement that a section is satisfied: the server guarantees "
      "that every section is *marked*, not that every answer is *good*. In addition, the seven-section schema is fixed, "
      "so it is less flexible than a free-form template. Both points are revisited in Sections 4.2.3 and 5.2.")


# ================================================================= CHAPTER 3
def ch3():
    chapter(3, "Methodology")
    sec("3.1", "Introduction")
    p("The development of SpecForge follows established software-engineering practice: an approved design specification "
      "before code, a work breakdown into ticket-ready epics and stories, thin HTTP handlers over a pure domain core, "
      "dependency injection at the only external boundary (the LLM), and test-driven verification of the "
      "deterministic logic. This chapter presents the system architecture, the request workflow and state machine, "
      "the technology stack, API and data model, and the formal definitions that govern interview state, convergence, "
      "versioning, provider resolution and cost.")
    sub("3.1.1", "Engineering Methodology & Non-Functional Requirements")
    p("The project was carried out within the Chingu Voyage model: a remote team working in short Agile sprints with "
      "planning, reviews and retrospectives, using a shared GitHub repository, issue templates (epic, user story, task, "
      "bug) and pull-request review. The design document was decomposed into seven epics, built in dependency order: "
      "E1 Foundations, E2 Interview Engine, E3 Spec Generation, E4 Data & Persistence, E5 API Layer, E6 Web UI and "
      "E7 Quality & Release. Each story carried acceptance criteria and was closed by a referenced pull request "
      "(for example “Closes #22 Add interview state and convergence logic”). Within this process the "
      "following non-functional requirements were treated as design constraints: **(1) Determinism:** progress and "
      "completion must be computed by code, never inferred from prose; **(2) Integrity:** no partial turn may ever be "
      "persisted, and no spec version may ever be overwritten; **(3) Key Custody:** the user's API key must not be "
      "stored on the server; and **(4) Maintainability:** SQL lives only in repository modules, handlers stay thin, "
      "and unexpected errors propagate rather than being hidden behind fallbacks.")

    sec("3.2", "System Architecture Overview")
    p("SpecForge is organised into four cooperating layers: **(1) Client Presentation Layer:** Next.js 16 App Router "
      "pages with React 19 client components for the API-key gate, the workspace dashboard and the project detail view; "
      "**(2) API Layer:** App Router route handlers that authenticate the workspace token, validate inputs at the "
      "boundary and resolve the LLM provider and key; **(3) Domain Core:** the spec schema, interview state, interview "
      "engine, spec generator and the `LLMClient` adapter; and **(4) Persistence & External Services:** repository "
      "modules over PostgreSQL and the user's chosen model provider.")
    p("Dependencies point inward. The interview engine and spec generator receive an `LLMClient` through their "
      "constructor or arguments rather than importing an SDK directly, and the repository functions accept an optional "
      "database handle, so both can be replaced with fakes in tests. The only module that knows about vendor formats "
      "is `lib/llm-client.ts`.")
    sub("3.2.1", "Presentation, API, and Domain Layer Breakdown")
    p("On the client, the `ApiKeyGate` component wraps workspace and project pages: until a valid key for the selected "
      "provider exists in `localStorage` it renders a full-screen prompt, and afterwards a floating gear widget allows "
      "the key or provider to be changed. The dashboard reads the magic token from the URL "
      "`/workspace/[magicToken]`, and the project detail client renders the chat, the seven-item progress checklist and, "
      "once converged, the spec panel. On the server, every project route first calls `authenticateWorkspace()`, then "
      "verifies that the project belongs to that workspace, and only then touches conversation or spec data.")
    fig("3.1", "fig3_1_architecture.png", "System Architecture of the SpecForge Platform", maxh=560)
    p("**Layer-by-Layer Architectural Breakdown:** As shown in Figure 3.1, **(1) the Client Presentation Layer** holds "
      "the user's key and renders state returned by the server, but never decides progress itself; **(2) the API "
      "Layer** turns HTTP requests into domain calls and maps failures onto status codes (400 for missing input or "
      "an unusable key, 404 for unknown tokens or foreign projects); **(3) the Domain Core** contains the deterministic "
      "logic (schema, state, convergence) and the two model-facing workflows (interview turn, spec generation), both of "
      "which force a tool call and validate its payload; and **(4) the Persistence layer** stores the hierarchy "
      "workspace → project → conversation/spec in PostgreSQL, with JSONB columns for the message history and "
      "interview state.")

    sec("3.3", "Flowchart and Workflow")
    p("Every interview turn follows the same pipeline from HTTP request to committed state. Figure 3.2 shows this pipeline "
      "for `POST /api/projects/:id/conversation`, including the four points at which a request can be rejected and the "
      "single point at which state is written.")
    fig("3.2", "fig3_2_flowchart.png", "Interview Turn Processing Pipeline Flowchart", maxh=600)
    sub("3.3.1", "Detailed Operational Lifecycle Steps")
    p("As delineated in Figure 3.2 and Figure 3.3, a project proceeds through six phases:")
    bl([("Phase 1: Key Setup and Workspace:", "the user selects a provider and enters a key, which is validated by "
         "prefix and saved in `localStorage`. Visiting the app with no token calls `POST /api/workspaces`, which "
         "returns a fresh UUID magic token and redirects to a bookmarkable workspace URL."),
        ("Phase 2: Project Creation:", "`POST /api/projects` with a name creates a project scoped to the workspace; "
         "an empty name is rejected with 400."),
        ("Phase 3: Interview Start:", "the first `GET .../conversation` lazily creates the project's single "
         "conversation row (`INSERT ... ON CONFLICT DO NOTHING`) with an empty transcript and an empty satisfied set."),
        ("Phase 4: Interview Turns:", "each answer is sent with `POST .../conversation`. The engine prompts the model "
         "with only the unsatisfied sections, forces `update_interview`, merges the returned ids into the state and "
         "the route commits messages and state together. The UI updates the checklist and percentage."),
        ("Phase 5: Convergence:", "when all seven sections are satisfied, further turns are refused with 400 and the UI "
         "replaces the input box with an “Interview Complete” panel and a Generate button."),
        ("Phase 6: Spec Generation and Regeneration:", "`POST .../spec` checks convergence, forces the `emit_spec` tool "
         "and stores the Markdown and section object as the next version; the UI shows the version badge, a Download "
         "as Markdown button and a Regenerate button.")])
    fig("3.3", "fig3_3_states.png", "Project Lifecycle & Interview Sub-State Machine", maxh=380)
    sub("3.3.2", "Exception Handling and Fault Tolerance Mechanisms")
    p("Fault handling is built into the workflow rather than added afterwards: **(1) Boundary Validation:** missing tokens "
      "return 400, unknown tokens and projects outside the workspace return 404 without revealing whether they exist "
      "elsewhere, and invalid JSON or empty messages return 400; **(2) Structured-Output Validation:** if the model "
      "omits the forced tool call, or returns a payload without a string `next_question` and an array "
      "`satisfied_section_ids`, the engine throws a descriptive error instead of guessing; **(3) Commit-After-Success:** "
      "`saveConversationTurn()` runs only after the engine has produced both new messages and new state, in a single "
      "UPSERT, so a timeout, a 429 rate limit or a malformed response leaves the stored conversation exactly as it was "
      "and the user can simply resend; and **(4) Serialised Versioning:** spec creation runs in a transaction that "
      "locks the project row, so two simultaneous Generate clicks cannot both claim the same version number. Unknown "
      "section ids returned by the model are silently ignored by the state module, which protects the schema against "
      "hallucinated sections.")

    sec("3.4", "Tech Stack, API and Data Model")
    p("SpecForge uses TypeScript end to end, which allows the schema, state types and API response shapes to be shared "
      "between client and server. The stack is summarised in Table 3.1.")
    table("3.1", "Full-Stack Technology Stack Specifications",
          ["Component Layer", "Technology", "Version / Specification", "Architectural Responsibility"],
          [["Framework", "Next.js (App Router)", "16.2", "Pages, layouts and route handlers in one deployable"],
           ["UI library", "React", "19.2", "API-key gate, dashboard, chat, checklist, spec view"],
           ["Language", "TypeScript", "5.x, strict", "Shared types for state, messages, specs and responses"],
           ["Database", "PostgreSQL", "14+ (Neon in production)", "Workspaces, projects, JSONB conversations, versioned specs"],
           ["DB client", "postgres (postgres.js)", "3.4", "Tagged-template SQL with transactions and JSON helpers"],
           ["LLM (default)", "Anthropic SDK", "0.109 / claude-sonnet-4-6", "Forced tool use via `tool_choice`"],
           ["LLM (alternatives)", "OpenAI / Gemini APIs", "gpt-4o / gemini-2.5-pro", "Chat Completions via native `fetch`"],
           ["Testing", "Vitest", "3.2", "Unit and route-handler tests with injected fakes"],
           ["Linting", "ESLint", "next config", "Static checks across the app"],
           ["Hosting", "Vercel + Neon", "Serverless", "Production deployment of the builder app"],
           ["Prototype app", "Prisma, Auth.js, Tailwind", "6.19 / v5 beta / 4", "Accounts and requirements board in `mvp/`"]],
          [1.1, 1.25, 1.3, 2.1])
    sub("3.4.1", "Architectural Rationale for the Chosen Stack")
    p("Next.js was chosen because a single project can serve both the React interface and the API routes, and deploys "
      "to a serverless platform with no separate backend service to operate, which suits a small team and a short "
      "Voyage. The App Router's route handlers are plain functions of a `Request`, which made them easy to unit-test by "
      "constructing requests directly. PostgreSQL was preferred over a document store because the domain is "
      "relational (workspace → project → conversation/spec) and needs real transactions for atomic turns and "
      "version numbering, while JSONB still allows the message history, whose shape follows the Anthropic message "
      "format, to be stored without a rigid table per block type.")
    p("The Anthropic SDK's message format was adopted as the internal lingua franca: the engine and generator always "
      "speak Anthropic `MessageParam`, `Tool` and `ToolUseBlock` types, and the OpenAI/Gemini path translates to and "
      "from the Chat Completions format at the edge. Gemini is reached through Google's OpenAI-compatible endpoint, so "
      "one translation function serves two vendors without adding SDK dependencies.")
    sub("3.4.2", "HTTP API Design")
    p("All project endpoints require the `X-Workspace-Token` header. Model-calling endpoints additionally read "
      "`X-Api-Provider` and the matching key header (`X-Anthropic-Api-Key`, `X-OpenAI-Api-Key` or `X-Gemini-Api-Key`); "
      "the literal value `env` lets a developer fall back to a key configured on the server. Table 3.2 lists the API.")
    table("3.2", "HTTP API Endpoint Catalogue",
          ["Method & Path", "Headers", "Purpose", "Main Responses"],
          [["POST /api/workspaces", "none", "Create workspace; return magic token", "201 {magicToken}"],
           ["GET /api/projects", "token", "List the workspace's projects", "200, 400, 404"],
           ["POST /api/projects", "token", "Create a project {name}", "201, 400 (no name), 404"],
           ["PATCH /api/projects/:id", "token", "Rename a project", "200, 400, 404 (foreign project)"],
           ["DELETE /api/projects/:id", "token", "Delete project (cascades)", "204, 404"],
           ["GET /api/projects/:id/conversation", "token", "Transcript + interview state", "200, 404"],
           ["POST /api/projects/:id/conversation", "token, provider, key", "Run one interview turn {message}", "200, 400, 404, 500"],
           ["GET /api/projects/:id/spec", "token", "Latest spec version", "200, 404"],
           ["POST /api/projects/:id/spec", "token, provider, key", "Generate next spec version", "201, 400 (not converged / no key), 500"]],
          [1.9, 1.05, 1.65, 1.3])
    sub("3.4.3", "Data Model")
    p("Figure 3.4 shows the relational schema. The `conversation.project_id` uniqueness constraint enforces exactly one "
      "interview per project, and the composite uniqueness of `(project_id, version)` together with a descending index "
      "makes “latest spec” a single index lookup. All foreign keys cascade, so deleting a project removes its "
      "conversation and every spec version.")
    fig("3.4", "fig3_4_er.png", "Database Schema (Entity-Relationship Diagram) of the Builder Application", maxh=300)

    sec("3.5", "Modules Description & Mathematical Formulation")
    p("The core behaviour of the platform is governed by a small number of precise definitions. This section states "
      "them formally, since each one corresponds directly to a function in the codebase.")
    sub("3.5.1", "Specification Schema and Interview State")
    p("Let S be the set of the seven section identifiers defined in `spec-sections.ts` (`problem-goal`, "
      "`core-features`, `scopes-n-non-goals`, `user-flow`, `constraints-and-assumptions`, `success-criteria`, "
      "`open-questions`). The interview state after turn t is the set σ_{t} of satisfied identifiers, stored as "
      "`satisfiedSectionIds`, as defined in Equation (3.1):")
    eq("eq3_1.png")
    p("Because the same `SPEC_SECTIONS` array drives the prompt, the checklist and the generator's tool schema, adding "
      "or renaming a section is a one-line change that cannot drift out of sync across the system.")
    sub("3.5.2", "Monotone State Transition")
    p("After each turn the model returns a list U_{t} of identifiers it considers satisfied. The state module "
      "(`markSectionsSatisfied`) intersects this list with S, discarding unknown or hallucinated ids, and unions the "
      "result with the previous state, per Equation (3.2):")
    eq("eq3_2.png")
    p("Two properties follow directly. The state is **monotone** (σ_{t} ⊆ σ_{t+1}), so a "
      "model can never “un-satisfy” a section and progress never moves backwards on screen; and it is "
      "**closed** over S, so no input can push the state outside the schema. The function returns a new object and "
      "never mutates its input, which keeps it trivially testable.")
    sub("3.5.3", "Convergence Predicate and Progress Metric")
    p("Convergence is the set equality σ_{t} = S, implemented by `isConverged()` as “every section id is "
      "included”. The percentage shown in the UI is the rounded fraction of satisfied sections, Equation (3.3):")
    eq("eq3_3.png")
    p("With |S| = 7 the only reachable values are 0, 14, 29, 43, 57, 71, 86 and 100 per cent, which is exactly the "
      "sequence observed in the deployed demo (Section 4.2.3).")
    sub("3.5.4", "Unsatisfied-Section Targeting")
    p("The system prompt for turn t is built only from the complement S \\ σ_{t}, together with the instruction to "
      "ask exactly one question. By monotonicity the targeted set can only shrink, per Equation (3.4):")
    eq("eq3_4.png")
    p("This keeps the model focused on what is missing and shortens the instruction block as the interview progresses. "
      "It is important to state the limit of this guarantee honestly: the targeted set is non-increasing, but nothing "
      "forces it to *decrease*. If the model never marks the last section, the interview does not terminate on its own. "
      "A turn cap or a user-initiated “mark complete” control is listed as future work.")
    sub("3.5.5", "Forced Tool-Call Contract and Validation")
    p("Both model-facing workflows set `tool_choice` to a specific tool (`update_interview` for turns, `emit_spec` for "
      "generation), so a compliant response *must* be a tool call matching a JSON schema. The server still treats the "
      "response as untrusted input. A turn response r is accepted only if the predicate in Equation (3.5) holds, "
      "otherwise an error is raised and nothing is persisted:")
    eq("eq3_5.png")
    p("For generation, the analogous check requires a non-empty `markdown` string and a non-array `sections` object. "
      "After a valid turn the assistant message and a matching `tool_result` block are appended to the transcript, "
      "which keeps the stored history well-formed for the next request to any of the three providers.")
    sub("3.5.6", "Specification Versioning")
    p("Each generation appends a new row whose version is one greater than the project's current maximum, or 1 if none "
      "exists, per Equation (3.6):")
    eq("eq3_6.png")
    p("This is implemented as `INSERT ... SELECT COALESCE(MAX(version), 0) + 1` inside a transaction that first executes "
      "`SELECT ... FOR UPDATE` on the project row. The lock serialises concurrent generations for the same project, and "
      "the `UNIQUE (project_id, version)` constraint is a second line of defence. Retrieval uses "
      "`ORDER BY version DESC LIMIT 1` over the matching index.")
    sub("3.5.7", "Provider Resolution and Key Custody")
    p("The provider is taken from the `X-Api-Provider` header (h) and the key (k) from the matching key header, falling "
      "back to the server environment when the header is empty or equals `env`. As a safety net, `createLLMClient()` "
      "re-routes a key whose prefix clearly belongs to another vendor, per Equation (3.7):")
    eq("eq3_7.png", scale=0.30)
    p("The key is used for a single request and is never written to the database or returned in a response. It does, "
      "however, transit the SpecForge server, so “never stored server-side” is the accurate claim, not "
      "“never seen by the server”.")
    sub("3.5.8", "Token Cost of the Interview")
    p("Each turn re-sends the full transcript, because the model is stateless between requests. If c_{sys} is "
      "the size of the system prompt and l_{i} the tokens added by turn i, the total input tokens over T turns are "
      "given by Equation (3.8):")
    eq("eq3_8.png")
    p("**Computational Complexity:** state merging and the convergence check are O(|S|) with |S| = 7, i.e. constant; "
      "database operations are single-row indexed lookups and one UPSERT per turn; the dominant cost is the model call, "
      "whose cumulative input grows quadratically in the number of turns. For a typical interview of five to ten turns "
      "this is negligible, but it is the reason transcript summarisation appears in the future-work list.")
    sub("3.5.9", "Module Responsibility Summary")
    p("Each module has exactly one reason to change: **spec-sections** owns the schema; **interview-state** owns "
      "progress and convergence; **interview-engine** owns turn orchestration; **spec-generator** owns document "
      "synthesis; **llm-client** owns vendor formats; the **repositories** (`workspace`, `project`, `conversation`, "
      "`spec`) own SQL; **workspace-auth** owns token checks; and the **route handlers** own HTTP. This separation is "
      "what allowed the schema, state, engine, generator and database to be built by different team members in "
      "parallel and joined at the API layer, exactly as planned in the work breakdown.")


# ================================================================= CHAPTER 4
def ch4():
    chapter(4, "Results and Discussion")
    sec("4.1", "Introduction")
    p("SpecForge was implemented as the `builder/` Next.js application and deployed to production on Vercel with a Neon "
      "PostgreSQL database (`https://v61-tier3-team-36-two.vercel.app`). A second application, `mvp/`, prototypes the "
      "Developer Delivery Console. Locally the builder runs with `npm install` and `npm run dev` on port 3000 against "
      "any PostgreSQL 14+ database initialised from `db/schema.sql`. This chapter presents the implemented interface "
      "using screenshots from the deployed demo, analyses a complete interview, and reports the verification results.")

    sec("4.2", "Implementation Results")
    sub("4.2.1", "API Key Gate and Workspace Dashboard")
    p("Figure 4.1 shows the first screen a new user sees. The provider is chosen from a drop-down (Anthropic, OpenAI or "
      "Gemini), and the key field's placeholder and prefix validation adapt to it. A privacy notice states the custody "
      "model: the key is kept in the browser's `localStorage` and sent in request headers to the SpecForge proxy routes.")
    fig("4.1", "fig4_1_apikey.png", "API Key Gate with Provider Selection", width=TW * 0.62)
    p("Figure 4.2 shows the workspace dashboard. Because there are no user accounts, the page tells the user to bookmark "
      "the URL, which contains the magic token, and shows a shortened token in the header. Projects are listed on the "
      "left and created on the right.")
    fig("4.2", "fig4_2_dashboard.png", "Workspace Dashboard with Magic-Link Notice and Project Creation", width=TW * 0.9)
    p("**Dashboard Analysis:** the magic-link model removes sign-up friction completely, which matches the beachhead "
      "user (a solo developer who wants speed). The trade-off is that the URL *is* the credential: anyone who obtains "
      "it has full access to the workspace, and losing it means losing access. This is acceptable for a first "
      "sub-project and is addressed by the account system prototyped in Section 4.2.6.")
    sub("4.2.2", "AI-Guided Interview and Live Progress Checklist")
    p("Figure 4.3 shows the project view during the demo interview for a project named “Demo Todo App”. The "
      "left panel lists the seven sections with their guidance text and a progress bar; the right panel is the chat. "
      "In panel (a) the interview has just started at 0%. In panel (b) the user's first, detailed answer covered the "
      "problem, the four core features and the explicit exclusions (“no categories, no due dates, no reminders”), "
      "and the engine marked three sections at once, moving to 43% and asking about the daily user flow.")
    fig("4.3", "fig4_3_interview.png", "Interview in Progress: (a) Start at 0% and (b) 43% after the First Answer", maxh=560)
    sub("4.2.3", "Convergence Behaviour of the Demo Interview")
    p("Figure 4.4 plots the size of the satisfied set after each of the five user answers in the demo. The values match "
      "Equation (3.3) exactly (3/7 = 43%, 4/7 = 57%, 5/7 = 71%, 6/7 = 86%, 7/7 = 100%).")
    fig("4.4", "fig4_4_convergence.png", "Sections Satisfied per User Answer in the Demo Interview", width=TW * 0.92)
    p("**Convergence Analysis:** three observations follow from this run. First, the engine adapts to the *content* of "
      "an answer rather than walking the schema in order: one rich answer satisfied three sections, after which each "
      "question targeted exactly one remaining section (user flow, then constraints, success criteria and open "
      "questions). Second, the interview converged in five answers, which is close to the minimum possible for a user "
      "who answers one topic at a time. Third, the run exposed a small UX defect: on the converging turn the engine "
      "still returns a `next_question` (“Is there anything else you'd like to add?”, visible in Figure 4.5), "
      "but the UI has already locked the input, so the user is asked a question they cannot answer. The fix is to "
      "suppress or replace the final question when the updated state is converged.")
    fig("4.5", "fig4_5_complete.png", "Converged Interview: All Seven Sections Satisfied, Generate Enabled", width=TW * 0.9)
    sub("4.2.4", "Generated Specification and Traceability")
    p("Pressing Generate compiles the transcript into Version 1 of the specification (Figure 4.6). The view switches to a "
      "split layout with the spec on the left and the scrollable interview history on the right, and offers Download as "
      "Markdown and Regenerate.")
    fig("4.6", "fig4_6_spec.png", "Generated Specification Document (Version 1) with Download and Regenerate", width=TW * 0.9)
    p("To assess whether the generator stays faithful to the transcript (its system prompt instructs it to use only "
      "supported information and keep open questions explicit), each section of the generated spec was traced back to "
      "the interview. Table 4.1 summarises the result.")
    table("4.1", "Traceability of the Generated Specification to the Interview Transcript",
          ["Spec Section", "Content in Generated Spec", "Source in Interview", "Assessment"],
          [["1. Problem and Goal", "Forgetting small daily errands; simple personal browser checklist", "Answers 1 and 4", "Faithful"],
           ["2. Core Features", "Add, mark complete, edit, delete (table of four)", "Answer 1", "Faithful"],
           ["3. Scope & Non-goals", "8 explicit exclusions incl. categories, due dates, reminders, offline, accounts", "Answers 1, 3, 5", "Faithful; adds reasonable implied exclusions (sync, integrations)"],
           ["4. User Flow", "7 steps: open, view, add, complete, edit, delete, return next day", "Answer 2", "Faithful"],
           ["5. Constraints", "Responsive web; always online; persistence via localStorage or backend; single user", "Answer 3", "Faithful; storage options are suggestions, marked “e.g.”"],
           ["6. Success Criteria", "Fast add/check-off, persistence across sessions, fewer forgotten errands", "Answer 4", "Faithful"],
           ["7. Open Questions", "None; edge cases to use simplest default", "Answer 5", "Faithful to user; arguably too optimistic"]],
          [1.15, 2.1, 0.95, 1.7], boldcol=0)
    p("**Output Quality Analysis:** every section of the generated document can be traced to a specific answer, and the "
      "generator did not invent features. Its additions are limited to plausible implied non-goals and implementation "
      "suggestions that are clearly marked as examples. The weakest section is Open Questions: the user declared there "
      "were none, and the generator accepted that, although a careful analyst would have raised list ordering or the "
      "behaviour of completed tasks across days (both of which the spec itself mentions as edge cases). This is a "
      "limitation of trusting the user's answer verbatim, and suggests a “challenge” step for the Open "
      "Questions section.")
    sub("4.2.5", "Internal Request Flow")
    p("Figures 4.7 and 4.8 show what happens behind the interface for one interview turn and for one generation. They "
      "make explicit the two properties claimed in Chapter 3: the database is written once, *after* the model output "
      "has been validated, and spec versions are allocated under a row lock.")
    fig("4.7", "fig4_7_turn_seq.png", "Interview Turn Sequence Diagram", maxh=470)
    fig("4.8", "fig4_8_spec_seq.png", "Specification Generation and Versioning Sequence Diagram", maxh=420)
    p("**Request Flow Analysis:** because the engine is handed an `LLMClient` instead of creating one, the same turn logic "
      "runs unchanged against Claude, GPT-4o or Gemini, and in tests against a fake that returns a canned tool call. The "
      "route handler is the only place that knows about HTTP headers and status codes, and the repositories are the "
      "only places that contain SQL, which is the separation required by the project's development notes.")
    sub("4.2.6", "Developer Delivery Console Prototype")
    p("The team's wider vision is an end-to-end system that carries a developer from idea to pull request. As a first "
      "step beyond the idea-to-spec wedge, I built the `mvp/` application, a Developer Delivery Console prototype. It "
      "replaces the magic link with real accounts (Auth.js v5 with a credentials provider and bcrypt-hashed passwords), "
      "protects `/dashboard` and `/project` routes with middleware, and adds per-project problem statements, business "
      "goals and a requirements board with priority (LOW to CRITICAL) and status (TODO, IN_PROGRESS, DONE). Data access "
      "uses Prisma over PostgreSQL. Figure 4.9 shows its data model.")
    fig("4.9", "fig4_9_mvp_er.png", "Data Model of the Developer Delivery Console Prototype (Prisma)", maxh=300)
    p("**Prototype Analysis:** the prototype demonstrates the account and ownership model the builder will need before "
      "it can be offered commercially, and the requirements entity is the natural consumer of a generated spec's core "
      "features. At present the two applications are separate codebases with different data-access styles (raw SQL in "
      "`builder/`, Prisma in `mvp/`); converging them is the first item of future work.")

    sec("4.3", "Testing and Validation")
    p("Verification combined an automated Vitest suite with the end-to-end demo run shown above. The automated suite was "
      "re-run for this report on a clean Linux checkout of the final commit. The main points are:")
    bl([("Unit Tests:", "the conversation and spec repositories are tested with an injected fake database handle, "
         "covering lazy conversation creation, atomic turn saves, empty-markdown rejection and version allocation."),
        ("Route-Handler Tests:", "workspace, project, conversation and spec routes are tested by constructing `Request` "
         "objects and mocking only the external boundaries (database helper and LLM client), covering missing and "
         "unknown tokens, foreign projects, missing keys, convergence gating and successful turns."),
        ("Result:", "**45 tests in 6 files: 42 passed and 3 failed.** The failures are genuine defects, not flaky "
         "tests, and are analysed in Section 4.3.2."),
        ("End-to-End Demo:", "a complete interview (five answers to 100%) and spec generation were performed on the "
         "production deployment, as shown in Figures 4.3 to 4.6.")])
    table("4.2", "Functional Verification & Acceptance Test Matrix",
          ["Validation Scenario", "Stimulus", "Expected Behaviour", "Result"],
          [["Create workspace", "POST /api/workspaces", "Returns only a new magic token", "PASSED"],
           ["Missing token", "Project request without header", "400 Workspace token is required", "PASSED"],
           ["Unknown token", "Random token", "404 Workspace not found", "PASSED"],
           ["Workspace isolation", "Rename / delete another workspace's project", "404; no change", "PASSED"],
           ["Empty project name", "POST /api/projects {name: \"\"}", "400 validation error", "PASSED"],
           ["Successful turn", "Valid message + key", "Next question returned; turn persisted", "PASSED"],
           ["Missing API key", "Turn or generation without key", "Request rejected before any model call", "PASSED"],
           ["Generate before convergence", "POST /spec with σ ≠ S", "400 not converged; no spec row", "PASSED"],
           ["Spec versioning", "Generate after successful interview", "Next version stored; latest returned", "PASSED"],
           ["Generation failure", "Model returns no tool call", "Error; no spec version created", "PASSED"],
           ["Model failure on turn", "Model returns no tool call", "502 and conversation unsaved", "FAILED (500)"],
           ["Gemini key missing on /spec", "Provider gemini, no key", "400 with clear message", "FAILED (500)"],
           ["Gemini env fallback on /spec", "Provider gemini, key 'env'", "Client built with GEMINI_API_KEY", "FAILED"]],
          [1.35, 1.5, 1.75, 0.85], result_col=3)
    sub("4.3.1", "Validation Analysis and Acceptance Synthesis")
    p("As summarised in Table 4.2, the core guarantees all hold: workspaces are isolated, invalid input is rejected at the "
      "boundary, specs cannot be generated before convergence, and a failed model call never creates or corrupts "
      "stored data (the turn-failure test fails only on the *status code*; its assertion that nothing was saved is the "
      "behaviour the code implements). The three failures share one root cause: provider and error handling were "
      "extended in the conversation route and the LLM client, but not consistently in every route. Specifically, "
      "**(1)** the spec-generation route only recognises `anthropic` and `openai`, so a Gemini user can complete an "
      "interview but cannot generate the spec; and **(2)** upstream model failures are reported as generic 500 errors, "
      "whereas the design specification asks for a 502-class response that distinguishes “the AI provider "
      "failed” from “our server failed”. Both are small fixes, and the tests that caught them are "
      "already written, which is precisely the value of having the tests.")
    table("4.3", "Defects and Risks Identified During Verification",
          ["Finding", "Evidence", "Impact", "Recommended Fix"],
          [["Gemini unsupported in spec route", "2 failing tests; route maps provider to anthropic/openai only", "Gemini users blocked at final step", "Reuse the conversation route's provider settings table"],
           ["Upstream errors return 500", "1 failing test expects 502", "UI cannot tell provider outage from bug", "Map LLM errors to 502 with provider message"],
           ["Windows-only dependency", "`@rollup/rollup-win32-x64-msvc` in dependencies since the scaffold (my PR #47); `npm ci` fails on Linux (EBADPLATFORM)", "Breaks Linux CI and fresh installs", "Remove or move to optionalDependencies"],
           ["Magic token logged", "`console.log(\"Looking up:\", magicToken)` in workspace lookup", "Credential written to server logs", "Remove the log or redact the token"],
           ["Provider responses logged", "`console.error` of every OpenAI/Gemini response", "Transcript content in logs", "Log only on error, without bodies"],
           ["Question after convergence", "Demo transcript, Figure 4.5", "Unanswerable question shown", "Suppress question when converged"],
           ["No termination bound", "Equation (3.4) is non-increasing only", "Interview could loop", "Turn cap or manual “mark complete”"],
           ["Duplicate legacy routes", "`/api/chat` and `/api/spec` alongside project routes", "Two code paths to maintain", "Remove legacy routes after UI migration"]],
          [1.25, 1.7, 1.35, 1.6], boldcol=0)
    sub("4.3.2", "Security and Robustness Assessment")
    p("The security posture follows from the boundary design. Every project endpoint authenticates the workspace token "
      "and then scopes every query by `workspace_id`, so a valid token for one workspace cannot read, rename or delete "
      "another workspace's projects (verified by the isolation tests). SQL is written exclusively with postgres.js "
      "tagged templates, which parameterise every value and prevent SQL injection. Model output is validated before use, "
      "and unknown section ids cannot enter the state. The magic token is a random UUID (122 bits of randomness), which "
      "is not guessable in practice.")
    p("The honest weaknesses are listed in Table 4.3. The most important are operational rather than algorithmic: "
      "logging the magic token turns server logs into a credential store, and logging provider responses copies user "
      "transcripts into logs. In addition, the BYOK key does transit the server (it is not stored), there is no rate "
      "limiting on model-calling routes, and a leaked workspace URL cannot currently be revoked. None of these affect "
      "correctness, but all should be resolved before SpecForge is offered as a commercial product, which is its stated "
      "goal.")


# ================================================================= CHAPTER 5
def ch5():
    chapter(5, "Conclusion and Future Work")
    sec("5.1", "Conclusion")
    p("The development of **SpecForge** achieved its goal of building a deployed web platform in which an AI interviewer "
      "turns a rough idea into a complete, structured specification. A Next.js 16 and PostgreSQL application runs a "
      "schema-anchored interview in which every turn is a forced, validated tool call, tracks progress as a monotone set "
      "of satisfied sections, refuses to generate until that set is complete, and stores the result as append-only "
      "Markdown and JSON versions, with Claude, GPT-4o and Gemini available through the user's own key.")
    p("The key engineering outcomes of this internship project are: **(1) A Deterministic Interview Core:** a single "
      "schema, an immutable state module and a convergence predicate that make completion a property of the data, not "
      "of the model's wording; **(2) Reliable Structured Output:** forced tool calls for both interviewing and "
      "generation, validated at the boundary like any other untrusted input; **(3) Failure-Safe Persistence:** "
      "atomic turn commits and lock-protected spec versioning; and **(4) A Provider-Agnostic Architecture:** one "
      "`LLMClient` interface over three vendors' APIs, injected into an engine that never imports an SDK directly.")
    p("The automated suite (42 of 45 tests passing) and the end-to-end demo confirm that the core guarantees hold, and "
      "the three failing tests identify specific, fixable inconsistencies rather than design flaws.")
    sub("5.1.1", "Fulfilment of Project Objectives")
    p("The nine objectives defined in Section 1.4 were addressed as follows: **(1) Schema:** seven sections defined once "
      "and used everywhere; **(2) State:** immutable, additive and closed over the schema; **(3) Engine:** one question "
      "per turn, targeting unsatisfied sections through a forced tool; **(4) Multi-provider client:** implemented for "
      "interviews, but *partially* met because spec generation lacks Gemini support; **(5) Workspaces:** magic-link "
      "workspaces with scoped CRUD; **(6) Persistence:** atomic turns and append-only versions; **(7) Dual output:** "
      "Markdown and section-keyed JSON with download; **(8) Client and deployment:** delivered on Vercel and Neon; and "
      "**(9) Validation:** automated suite and demo completed, with failures reported rather than hidden.")
    sub("5.1.2", "Learning Outcomes and Team Impact")
    p("Beyond the product itself, the project provided practical experience of working in a remote Agile team across "
      "time zones: turning a design document into ticket-ready stories, building the domain core in parallel with "
      "teammates who built the database, generator and UI, and integrating the pieces through pull-request review. "
      "Technically, it gave direct experience of treating a language model as an *untrusted component*, an idea that "
      "transfers to any system that embeds AI: constrain the output format, validate it at the boundary, commit only "
      "after success, and keep the deterministic logic outside the model. Reproducing the test suite for this report "
      "was itself a lesson: it surfaced a Windows-only package that I had added to the dependencies in the "
      "original scaffold, which would have broken any Linux-based continuous-integration pipeline.")

    sec("5.2", "Future Work")
    p("The design explicitly documented deferred seams. The most valuable next steps are:")
    sub("5.2.1", "Provider Parity, Error Taxonomy and Hardening")
    p("The immediate priority is to close the defects in Table 4.3: route spec generation through the same provider "
      "settings as the conversation route, map upstream failures to 502 responses with actionable messages for "
      "invalid keys, rate limits and outages, remove credential and transcript logging, move the Windows-only package out "
      "of `dependencies`, and add per-workspace rate limiting to model-calling routes.")
    sub("5.2.2", "Streaming, Termination Control and Cost Reduction")
    p("The design calls for streamed responses so that questions appear word by word; the current implementation waits "
      "for the complete tool call. Streaming the `next_question` field, adding a turn cap and a user “mark section "
      "complete” control (bounding Equation (3.4)), and summarising older turns to break the O(T²) growth of "
      "Equation (3.8) would improve responsiveness, guarantee termination and reduce cost for long interviews.")
    sub("5.2.3", "Accounts, Version History and Spec Editing")
    p("Merging the Delivery Console's Auth.js accounts into the builder would give users revocable access in place of a "
      "bearer URL. The data model already retains every spec version, so a version-history view with a diff between "
      "versions, and direct editing of a generated section, are natural extensions.")
    sub("5.2.4", "Downstream Sub-Projects: Planning, Issues and Repository Integration")
    p("The `schema_json` output was designed as a hand-off artefact. A planning module can consume it to produce a phased "
      "implementation plan; a work-breakdown module can turn core features into GitHub issues using the same epic and "
      "story templates the team used; and a repository integration can commit `spec.md` into a project and, later, "
      "ground the interview in an existing codebase.")
    sub("5.2.5", "Configurable Schemas and Quality Checks")
    p("Because the engine is driven entirely by `SPEC_SECTIONS`, user-defined schemas (an API design, a research "
      "proposal, a post-mortem) are a small change with a large payoff. A second model pass that challenges thin answers, "
      "especially an empty Open Questions section, would address the quality limitation observed in Table 4.1.")

    sec("5.3", "Concluding Remarks")
    p("SpecForge shows that the most useful thing to do with a language model in a requirements workflow is not to let "
      "it write freely, but to put it inside a structure: a fixed schema, a forced output format, a deterministic "
      "completion rule and a database that only accepts finished work. The result is a working, deployed product, a "
      "clear list of what still needs fixing, and a solid base for the idea-to-delivery system the team set out to build.")


# ================================================================= REFERENCES
def refs():
    S.append(PageBreak())
    S.append(mark(Paragraph("References", center(16, True, after=16)), "refs"))
    R = [
        "B. W. Boehm, *Software Engineering Economics*, Englewood Cliffs, NJ, USA: Prentice-Hall, 1981.",
        "ISO/IEC/IEEE 29148:2018, “Systems and software engineering — Life cycle processes — Requirements engineering,” International Organization for Standardization, 2018.",
        "IEEE Std 830-1998, “IEEE Recommended Practice for Software Requirements Specifications,” IEEE, 1998.",
        "D. Zowghi and C. Coulin, “Requirements Elicitation: A Survey of Techniques, Approaches, and Tools,” in *Engineering and Managing Software Requirements*, A. Aurum and C. Wohlin, Eds. Berlin, Germany: Springer, 2005, pp. 19–46.",
        "A. Davis, O. Dieste, A. Hickey, N. Juristo, and A. M. Moreno, “Effectiveness of Requirements Elicitation Techniques: Empirical Results Derived from a Systematic Review,” in *Proc. 14th IEEE Int. Requirements Engineering Conf. (RE'06)*, 2006, pp. 179–188.",
        "T. Brown *et al.*, “Language Models are Few-Shot Learners,” in *Advances in Neural Information Processing Systems 33 (NeurIPS)*, 2020.",
        "T. Schick *et al.*, “Toolformer: Language Models Can Teach Themselves to Use Tools,” in *Advances in Neural Information Processing Systems 36 (NeurIPS)*, 2023.",
        "E. Gamma, R. Helm, R. Johnson, and J. Vlissides, *Design Patterns: Elements of Reusable Object-Oriented Software*, Reading, MA, USA: Addison-Wesley, 1994.",
        "M. Fowler, *Patterns of Enterprise Application Architecture*, Boston, MA, USA: Addison-Wesley, 2002.",
        "A. Wiggins, “The Twelve-Factor App,” 2017. [Online]. Available: https://12factor.net",
        "Anthropic, “Tool use with Claude,” Claude Developer Platform Documentation. [Online]. Available: https://docs.anthropic.com",
        "OpenAI, “Function calling,” OpenAI API Documentation. [Online]. Available: https://platform.openai.com/docs",
        "Google, “OpenAI compatibility,” Gemini API Documentation. [Online]. Available: https://ai.google.dev/gemini-api/docs/openai",
        "GitHub, “Spec Kit: Toolkit for Spec-Driven Development,” GitHub repository. [Online]. Available: https://github.com/github/spec-kit",
        "OWASP Foundation, “Application Security Verification Standard (ASVS),” [Online]. Available: https://owasp.org/www-project-application-security-verification-standard/",
        "PostgreSQL Global Development Group, “PostgreSQL Documentation: Explicit Locking and JSON Types.” [Online]. Available: https://www.postgresql.org/docs/",
        "Vercel, “Next.js Documentation: App Router and Route Handlers.” [Online]. Available: https://nextjs.org/docs",
        "Vitest, “Vitest Documentation.” [Online]. Available: https://vitest.dev",
    ]
    for i, r in enumerate(R):
        S.append(Paragraph(f"[{i + 1}] " + md(r), ref))


# ================================================================= BUILD
def build_story():
    S.clear(); TOC.clear(); FIGS.clear(); TABS.clear(); EQN[0] = 0
    ch1(); ch2(); ch3(); ch4(); ch5(); refs()
    return list(S)


def build(marks, out):
    body_story = build_story()
    doc = Doc(out, marks={})
    story = front(marks) + body_story
    doc.build(story)
    return doc.marks


if __name__ == "__main__":
    tmp = OUTPUT + ".pass1.pdf"
    m1 = build({}, tmp)
    m2 = build(m1, tmp)          # front matter length can change page offsets -> recompute
    m3 = build(m2, OUTPUT)
    os.remove(tmp)
    print("pages per heading stable:", m2 == m3)
