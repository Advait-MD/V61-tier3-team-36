"""Generate all figures and equation images for the SpecForge report."""
import os, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon, FancyArrowPatch
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fig")
SHOTS = sys.argv[1]  # directory containing shot1..9.png
os.makedirs(OUT, exist_ok=True)

NAVY = "#1f2937"; BLUE = "#0b7bc0"; TEAL = "#139a8a"; SLATE = "#475569"
LBLUE = "#eef5fb"; LTEAL = "#e8f6f3"; LYEL = "#fff7d6"; LRED = "#fdecee"
EDGE_B = "#7fb2d9"; EDGE_T = "#6cc3b5"; EDGE_Y = "#e3c35a"; EDGE_R = "#e08a95"
plt.rcParams["font.family"] = "DejaVu Sans"


def save(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def rbox(ax, x, y, w, h, text, fc, ec, fs=8.5, color="#111", weight="normal", r=0.012, ha="center"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
                                fc=fc, ec=ec, lw=1.0))
    tx = x + w / 2 if ha == "center" else x + 0.012
    ax.text(tx, y + h / 2, text, ha=ha, va="center", fontsize=fs, color=color, weight=weight)


def arrow(ax, x1, y1, x2, y2, label=None, color="#555", lw=1.0, ls="-", rad=0.0, fs=7, lpos=0.5, loff=(0, 0)):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=9,
                                 color=color, lw=lw, linestyle=ls,
                                 connectionstyle=f"arc3,rad={rad}"))
    if label:
        mx = x1 + (x2 - x1) * lpos + loff[0]; my = y1 + (y2 - y1) * lpos + loff[1]
        ax.text(mx, my, label, fontsize=fs, ha="center", va="center", color="#333",
                bbox=dict(fc="white", ec="none", pad=0.6))


# ---------------------------------------------------------------- Fig 3.1
def fig_architecture():
    fig, ax = plt.subplots(figsize=(8.6, 9.2))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    ax.add_patch(FancyBboxPatch((0.005, 0.005), 0.99, 0.99, boxstyle="round,pad=0,rounding_size=0.015",
                                fc="white", ec="#cbd5e1", lw=1.2))
    tiers = [
        ("TIER 1: CLIENT PRESENTATION LAYER (NEXT.JS 16 + REACT 19)",
         "Browser UI - holds the BYOK key, renders interview progress and the spec", NAVY,
         [("ApiKeyGate", ["Provider select (Anthropic /", "  OpenAI / Gemini)", "Key kept in localStorage", "Gear widget: edit / clear"]),
          ("Workspace Dashboard", ["/workspace/[magicToken]", "List / create projects", "Bookmarkable magic link"]),
          ("Project Detail Client", ["Chat + Spec Progress panel", "Generate / regenerate spec", "Download as .md"])],
         "HTTPS JSON  +  X-Workspace-Token / X-Api-Provider / X-*-Api-Key"),
        ("TIER 2: API LAYER (NEXT.JS APP ROUTER ROUTE HANDLERS)",
         "Thin handlers: parse, validate at the boundary, authenticate, delegate", BLUE,
         [("Workspace Auth", ["authenticateWorkspace()", "400 missing / 404 unknown", "Project ownership check"]),
          ("Routes", ["/api/workspaces", "/api/projects[/:id]", "/:id/conversation, /:id/spec"]),
          ("Provider Resolution", ["Header > 'env' fallback", "Key-prefix auto-detect", "400 if no usable key"])],
         "InterviewEngine.runTurn()  /  generateSpec()"),
        ("TIER 3: DOMAIN CORE - INTERVIEW ENGINE & SPEC GENERATOR",
         "Schema-anchored adaptive interview with forced tool-use contracts", TEAL,
         [("Spec Schema & State", ["SPEC_SECTIONS (7, single", "  source of truth)", "markSectionsSatisfied()", "isConverged()"]),
          ("Interview Engine", ["Prompt from unsatisfied set", "Forced tool: update_interview", "Validates tool payload"]),
          ("Spec Generator + LLMClient", ["Forced tool: emit_spec", "Adapter: Anthropic SDK /", "  OpenAI-compatible fetch"])],
         "SQL via postgres.js  |  HTTPS to model provider"),
        ("TIER 4: PERSISTENCE & EXTERNAL SERVICES",
         "PostgreSQL (Neon in production) and the user's chosen LLM provider", SLATE,
         [("Repositories", ["workspace.ts, project.ts", "conversation.ts (atomic turn)", "spec.ts (versioned append)"]),
          ("PostgreSQL Schema", ["workspace > project >", "  conversation (1:1), spec (1:N)", "JSONB messages & state"]),
          ("LLM Providers", ["claude-sonnet-4-6", "gpt-4o", "gemini-2.5-pro"])],
         None),
    ]
    top = 0.975; th = 0.225
    for i, (title, sub, col, cols, link) in enumerate(tiers):
        y = top - (i + 1) * th - i * 0.018
        ax.add_patch(FancyBboxPatch((0.03, y + th - 0.055), 0.94, 0.05, boxstyle="round,pad=0,rounding_size=0.008",
                                    fc=col, ec=col))
        ax.text(0.045, y + th - 0.022, title, fontsize=8.6, color="white", weight="bold", va="center")
        ax.text(0.045, y + th - 0.043, sub, fontsize=6.4, color="#e5e7eb", va="center")
        cw = 0.30; gap = 0.02
        for j, (h, items) in enumerate(cols):
            x = 0.035 + j * (cw + gap)
            ax.add_patch(FancyBboxPatch((x, y + 0.008), cw, th - 0.07, boxstyle="round,pad=0,rounding_size=0.006",
                                        fc="white", ec="#d1d5db", lw=0.8))
            ax.add_patch(FancyBboxPatch((x, y + th - 0.09), cw, 0.028, boxstyle="round,pad=0,rounding_size=0.006",
                                        fc="#f3f4f6", ec="#d1d5db", lw=0.8))
            ax.text(x + cw / 2, y + th - 0.076, h, fontsize=7.4, weight="bold", ha="center", va="center", color="#111")
            for k, it in enumerate(items):
                bullet = "" if it.startswith("  ") else "\u2022  "
                ax.text(x + 0.012, y + th - 0.112 - k * 0.026, (bullet + it.strip()) if bullet else "     " + it.strip(),
                        fontsize=6.6, va="center", color="#222")
        if link:
            ax.text(0.5, y - 0.009, "\u2193  " + link, fontsize=6.3, ha="center", va="center", color=col,
                    bbox=dict(fc="white", ec=col, lw=0.6, boxstyle="round,pad=0.25"))
    save(fig, "fig3_1_architecture.png")


# ---------------------------------------------------------------- Fig 3.2
def fig_flowchart():
    fig, ax = plt.subplots(figsize=(8.2, 10.4))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    ax.text(0.47, 0.995, "Interview Turn Pipeline (POST /api/projects/:id/conversation)", ha="center",
            fontsize=10.5, weight="bold", color=NAVY)
    ax.text(0.47, 0.978, "State is committed only after a complete, validated turn", ha="center", fontsize=7.5, color="#444")
    cx = 0.36; w = 0.66; h = 0.036
    steps = [
        ("u", "User types an answer and presses Send\n(browser attaches token, provider and key headers)", NAVY, NAVY, "white"),
        ("b", "authenticateWorkspace(request)  -  X-Workspace-Token", LBLUE, EDGE_B, "#111"),
        ("d", "Token present\n& known?", None, None, None, "400 / 404\nWorkspace token required / not found"),
        ("b", "Ownership check: project.workspace_id = workspace.id", LBLUE, EDGE_B, "#111"),
        ("d", "Valid JSON &\nnon-empty message?", None, None, None, "400  Invalid JSON body /\nMessage is required"),
        ("b", "getOrCreateConversation(projectId)  -  messages[] + interview_state", LTEAL, EDGE_T, "#111"),
        ("d", "Already\nconverged?", None, None, None, "400  Interview is already\ncompleted and converged", True),
        ("b", "Resolve provider + key (header > 'env' > server env)  >  createLLMClient()", LBLUE, EDGE_B, "#111"),
        ("b", "InterviewEngine.runTurn(): prompt lists only UNSATISFIED sections\ntool_choice forced to update_interview", LTEAL, EDGE_T, "#111"),
        ("d", "Tool call present\n& well-formed?", None, None, None, "500  error returned;\nnothing persisted (turn retryable)"),
        ("b", "markSectionsSatisfied(state, ids)  -  monotone union, unknown ids ignored", LTEAL, EDGE_T, "#111"),
        ("b", "saveConversationTurn()  -  one atomic UPSERT of messages + state", LBLUE, EDGE_B, "#111"),
        ("u", "Response {nextQuestion, state, messages}  >  UI re-renders progress %", TEAL, TEAL, "white"),
    ]
    y = 0.94; prev = None
    for s in steps:
        kind = s[0]
        if kind == "d":
            dh = 0.055; dw = 0.22
            yc = y - dh / 2
            if prev is not None:
                arrow(ax, cx, prev, cx, yc + dh / 2)
            ax.add_patch(Polygon([[cx, yc + dh / 2], [cx + dw / 2, yc], [cx, yc - dh / 2], [cx - dw / 2, yc]],
                                 closed=True, fc=LYEL, ec=EDGE_Y, lw=1))
            ax.text(cx, yc, s[1], fontsize=7.2, ha="center", va="center")
            rx = cx + dw / 2 + 0.17
            yes_first = len(s) > 6 and s[6]
            arrow(ax, cx + dw / 2, yc, rx, yc, "yes" if yes_first else "no", lpos=0.45, loff=(0, 0.012))
            rbox(ax, rx, yc - 0.022, 0.33, 0.044, s[5], LRED, EDGE_R, fs=6.8)
            ax.text(cx + 0.012, yc - dh / 2 - 0.009, "no" if yes_first else "yes", fontsize=6.5, color="#333")
            prev = yc - dh / 2
            y = yc - dh / 2 - 0.022
        else:
            hh = h if "\n" not in s[1] else 0.046
            if prev is not None:
                arrow(ax, cx, prev, cx, y)
            rbox(ax, cx - w / 2, y - hh, w, hh, s[1], s[2], s[3], fs=6.9, color=s[4])
            prev = y - hh
            y = y - hh - 0.022
    ax.set_ylim(y - 0.01, 1.0)
    save(fig, "fig3_2_flowchart.png")


# ---------------------------------------------------------------- Fig 3.3
def fig_state_machine():
    fig, ax = plt.subplots(figsize=(8.4, 5.6))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    ax.text(0.5, 0.975, "Project Lifecycle & Interview Sub-States", ha="center", fontsize=10, weight="bold", color=NAVY)
    ax.add_patch(plt.Circle((0.06, 0.62), 0.012, fc="white", ec="#333"))
    rbox(ax, 0.12, 0.56, 0.17, 0.12, "CREATED\nproject row exists\nno conversation", LBLUE, EDGE_B, fs=7.3)
    arrow(ax, 0.072, 0.62, 0.12, 0.62, "POST\n/api/projects", lpos=0.5, loff=(0, 0.07))
    ax.add_patch(FancyBboxPatch((0.34, 0.33), 0.33, 0.55, boxstyle="round,pad=0,rounding_size=0.01",
                                fc="#f2fbf9", ec=EDGE_T, lw=1))
    ax.text(0.505, 0.86, "INTERVIEWING", fontsize=8, weight="bold", ha="center", color="#0f766e")
    rbox(ax, 0.39, 0.66, 0.23, 0.11, "Awaiting answer\n|\u03c3| = k of 7 satisfied", "white", EDGE_T, fs=7.4)
    rbox(ax, 0.39, 0.40, 0.23, 0.11, "Turn in flight\n(LLM call, nothing\ncommitted yet)", LYEL, EDGE_Y, fs=7.2)
    arrow(ax, 0.29, 0.62, 0.39, 0.70, "GET conversation\n(getOrCreate)", lpos=0.5, loff=(-0.02, 0.06))
    arrow(ax, 0.45, 0.66, 0.45, 0.51)
    ax.text(0.505, 0.63, "user message", fontsize=6.6, ha="center", va="center", color="#333")
    arrow(ax, 0.56, 0.51, 0.56, 0.66)
    ax.text(0.505, 0.54, "commit turn\n\u03c3 \u2190 \u03c3 \u222a U", fontsize=6.6, ha="center", va="center", color="#333")
    ax.add_patch(FancyArrowPatch((0.39, 0.43), (0.40, 0.66), arrowstyle="-|>", mutation_scale=9, color=EDGE_R,
                                 lw=1, connectionstyle="arc3,rad=-0.6"))
    ax.text(0.265, 0.40, "error / malformed\ntool call:\nrollback (no write)", fontsize=6.6, color="#b4232f", ha="center")
    rbox(ax, 0.74, 0.62, 0.21, 0.12, "CONVERGED\n|\u03c3| = 7\nchat input locked", "#e0f2f1", TEAL, fs=7.4)
    arrow(ax, 0.62, 0.72, 0.74, 0.69, "last section\nsatisfied", lpos=0.5, loff=(0, 0.06))
    rbox(ax, 0.74, 0.30, 0.21, 0.13, "SPEC v1 \u2026 vN\nappend-only versions\nlatest = MAX(version)", NAVY, NAVY,
         fs=7.4, color="white")
    arrow(ax, 0.845, 0.62, 0.845, 0.43, "POST /spec\n(generate)", lpos=0.5, loff=(0.08, 0))
    ax.text(0.845, 0.25, "POST /spec again (regenerate):  vN \u2192 vN+1", fontsize=6.6, ha="center", va="center", color="#333")
    ax.add_patch(FancyBboxPatch((0.12, 0.08), 0.30, 0.10, boxstyle="round,pad=0,rounding_size=0.01",
                                fc="#f3f4f6", ec="#9ca3af", lw=1, ls="--"))
    ax.text(0.27, 0.13, "DELETED\nON DELETE CASCADE removes\nconversation + all spec versions", fontsize=6.8, ha="center", va="center")
    arrow(ax, 0.16, 0.56, 0.18, 0.18, "DELETE", ls="--", lpos=0.45, loff=(-0.04, 0))
    save(fig, "fig3_3_states.png")


# ---------------------------------------------------------------- ER diagrams
def er(ax, x, y, w, name, rows, col):
    rh = 0.045
    h = rh * (len(rows) + 1)
    ax.add_patch(FancyBboxPatch((x, y - h), w, h, boxstyle="round,pad=0,rounding_size=0.008", fc="white", ec=col, lw=1.1))
    ax.add_patch(FancyBboxPatch((x, y - rh), w, rh, boxstyle="round,pad=0,rounding_size=0.008", fc=col, ec=col))
    ax.text(x + w / 2, y - rh / 2, name, color="white", weight="bold", ha="center", va="center", fontsize=8)
    for i, (k, n, t) in enumerate(rows):
        yy = y - rh * (i + 1.5)
        ax.text(x + 0.012, yy, k, fontsize=6.3, va="center", color="#b45309", weight="bold")
        ax.text(x + 0.055, yy, n, fontsize=6.9, va="center", family="DejaVu Sans Mono")
        ax.text(x + w - 0.012, yy, t, fontsize=6.3, va="center", ha="right", color="#555")
    return (x, y - h, w, h)


def fig_er_builder():
    fig, ax = plt.subplots(figsize=(8.4, 4.6))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    er(ax, 0.02, 0.95, 0.25, "workspace", [("PK", "id", "UUID"), ("UQ", "magic_token", "UUID"), ("", "created_at", "TIMESTAMPTZ")], NAVY)
    er(ax, 0.37, 0.95, 0.26, "project", [("PK", "id", "UUID"), ("FK", "workspace_id", "UUID"), ("", "name", "TEXT"),
                                          ("", "status", "TEXT='active'"), ("", "created_at", "TIMESTAMPTZ")], BLUE)
    er(ax, 0.72, 0.99, 0.27, "conversation", [("PK", "id", "UUID"), ("FK UQ", "project_id", "UUID"), ("", "messages", "JSONB"),
                                               ("", "interview_state", "JSONB")], TEAL)
    er(ax, 0.72, 0.62, 0.27, "spec", [("PK", "id", "UUID"), ("FK", "project_id", "UUID"), ("", "markdown", "TEXT"),
                                       ("", "schema_json", "JSONB"), ("", "version", "INT > 0"), ("", "created_at", "TIMESTAMPTZ")], SLATE)
    arrow(ax, 0.27, 0.86, 0.37, 0.86, "1 : N", lpos=0.5, loff=(0, 0.04))
    arrow(ax, 0.63, 0.88, 0.72, 0.88, "1 : 1", lpos=0.5, loff=(0, 0.04))
    arrow(ax, 0.63, 0.75, 0.72, 0.52, "1 : N", lpos=0.5, loff=(0.03, 0.03))
    ax.text(0.02, 0.50, "Constraints & indexes", fontsize=8, weight="bold", color=NAVY)
    notes = ["\u2022 All FKs: ON DELETE CASCADE (workspace \u2192 project \u2192 conversation/spec)",
             "\u2022 conversation.project_id UNIQUE  \u2192  exactly one interview per project",
             "\u2022 spec UNIQUE(project_id, version)  +  CHECK (version > 0)",
             "\u2022 INDEX spec_project_latest_idx ON spec(project_id, version DESC)",
             "\u2022 IDs and magic_token default to gen_random_uuid() (pgcrypto)"]
    for i, n in enumerate(notes):
        ax.text(0.02, 0.44 - i * 0.07, n, fontsize=7, color="#222")
    save(fig, "fig3_4_er.png")


def fig_er_mvp():
    fig, ax = plt.subplots(figsize=(8.4, 4.4))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    er(ax, 0.01, 0.97, 0.24, "User", [("PK", "id", "cuid"), ("UQ", "email", "String"), ("", "name", "String"),
                                      ("", "password", "bcrypt hash"), ("", "image", "String?")], NAVY)
    er(ax, 0.36, 0.97, 0.28, "Project", [("PK", "id", "cuid"), ("FK", "userId", "String"), ("", "name", "String"),
                                         ("", "description", "String?"), ("", "deadline", "DateTime?"),
                                         ("", "problemStatement", "Text?"), ("", "businessGoals", "Text?")], BLUE)
    er(ax, 0.74, 0.97, 0.25, "Requirement", [("PK", "id", "cuid"), ("FK", "projectId", "String"), ("", "title", "String"),
                                             ("", "description", "String"), ("", "priority", "enum"), ("", "status", "enum")], TEAL)
    er(ax, 0.01, 0.42, 0.24, "Account / Session", [("FK", "userId", "String"), ("UQ", "provider + id", "String"),
                                                    ("UQ", "sessionToken", "String")], SLATE)
    arrow(ax, 0.25, 0.86, 0.36, 0.86, "1 : N", lpos=0.5, loff=(0, 0.04))
    arrow(ax, 0.64, 0.86, 0.74, 0.86, "1 : N", lpos=0.5, loff=(0, 0.04))
    arrow(ax, 0.13, 0.66, 0.13, 0.42, "1 : N", lpos=0.5, loff=(0.05, 0))
    ax.text(0.36, 0.42, "Enums", fontsize=8, weight="bold", color=NAVY)
    ax.text(0.36, 0.35, "RequirementPriority:  LOW | MEDIUM | HIGH | CRITICAL", fontsize=7, family="DejaVu Sans Mono")
    ax.text(0.36, 0.29, "RequirementStatus:    TODO | IN_PROGRESS | DONE", fontsize=7, family="DejaVu Sans Mono")
    ax.text(0.36, 0.20, "Auth.js (NextAuth v5) Credentials provider; middleware guards", fontsize=7)
    ax.text(0.36, 0.14, "/dashboard/* and /project/*; ownership enforced via userId.", fontsize=7)
    save(fig, "fig4_9_mvp_er.png")


# ---------------------------------------------------------------- sequence diagrams
def sequence(name, title, actors, msgs, height=7.0):
    fig, ax = plt.subplots(figsize=(8.6, height))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    ax.text(0.5, 0.99, title, ha="center", fontsize=10, weight="bold", color=NAVY)
    n = len(actors); xs = [0.11 + i * (0.78 / (n - 1)) for i in range(n)]
    for x, a in zip(xs, actors):
        ax.add_patch(FancyBboxPatch((x - 0.085, 0.925), 0.17, 0.04, boxstyle="round,pad=0,rounding_size=0.004", fc=NAVY, ec=NAVY))
        ax.text(x, 0.945, a, color="white", fontsize=7.3, weight="bold", ha="center", va="center")
        ax.plot([x, x], [0.08, 0.925], color="#aaa", lw=0.8, ls="--")
    y = 0.89; step = 0.80 / max(len(msgs), 1)
    colors = {"c": BLUE, "e": TEAL, "x": "#c0392b", "i": "#888"}
    for m in msgs:
        kind, a, b, text = m
        if kind == "i":
            x = xs[a]
            ax.annotate("", xy=(x + 0.01, y - 0.012), xytext=(x + 0.01, y + 0.004),
                        arrowprops=dict(arrowstyle="-|>", connectionstyle="arc3,rad=-1.2", color="#888", lw=0.8))
            ax.text(x + 0.03, y - 0.004, text, fontsize=6.4, color="#555", va="center")
        else:
            ax.annotate("", xy=(xs[b], y), xytext=(xs[a], y),
                        arrowprops=dict(arrowstyle="-|>", color=colors[kind], lw=1.0))
            ax.text((xs[a] + xs[b]) / 2, y + 0.011, text, fontsize=6.5, color=colors[kind], ha="center")
        y -= step
    for i, (k, lab) in enumerate([("c", "Request (client > server)"), ("e", "Response / data"),
                                  ("x", "Error / rejection"), ("i", "Internal step")]):
        x0 = 0.05 + i * 0.24
        ax.plot([x0, x0 + 0.04], [0.035, 0.035], color=colors[k], lw=1.6)
        ax.text(x0 + 0.05, 0.035, lab, fontsize=6.3, va="center")
    save(fig, name)


def fig_sequences():
    A = ["Browser (UI)", "Route Handler", "InterviewEngine", "LLM Provider", "PostgreSQL"]
    sequence("fig4_7_turn_seq.png", "Interview Turn: Request, Forced Tool Call, Atomic Commit", A, [
        ("c", 0, 1, "POST /conversation {message}  + token, provider, key headers"),
        ("c", 1, 4, "SELECT workspace by magic_token; project ownership"),
        ("e", 4, 1, "workspace + project row"),
        ("c", 1, 4, "getOrCreateConversation (INSERT .. ON CONFLICT DO NOTHING)"),
        ("e", 4, 1, "messages[], interview_state {satisfiedSectionIds}"),
        ("i", 1, 1, "isConverged? no  >  resolve provider & key"),
        ("c", 1, 2, "runTurn({state, messages + user msg})"),
        ("i", 2, 2, "U = S \\ \u03c3 ; build prompt from unsatisfied only"),
        ("c", 2, 3, "messages.create(tools=[update_interview], tool_choice=forced)"),
        ("e", 3, 2, "tool_use {satisfied_section_ids[], next_question}"),
        ("i", 2, 2, "validate payload; \u03c3' = \u03c3 \u222a (ids \u2229 S)"),
        ("e", 2, 1, "TurnResult {nextQuestion, updatedState, updatedMessages}"),
        ("c", 1, 4, "saveConversationTurn: one UPSERT (messages + state)"),
        ("e", 1, 0, "200 {nextQuestion, state, messages}  >  progress bar = |\u03c3'|/7"),
    ], height=7.2)
    sequence("fig4_8_spec_seq.png", "Spec Generation & Versioning", A, [
        ("c", 0, 1, "POST /spec  (after 100% convergence)"),
        ("c", 1, 4, "auth + ownership + load conversation"),
        ("i", 1, 1, "isConverged(\u03c3)? else 400 'not converged'"),
        ("c", 1, 2, "generateSpec(client, transcript)"),
        ("c", 2, 3, "messages.create(tools=[emit_spec], tool_choice=forced)"),
        ("e", 3, 2, "tool_use {markdown, sections{7 ids}}"),
        ("i", 2, 2, "reject empty markdown / non-object sections"),
        ("c", 1, 4, "BEGIN; SELECT project FOR UPDATE"),
        ("c", 1, 4, "INSERT spec .. version = COALESCE(MAX(version),0)+1"),
        ("e", 4, 1, "COMMIT; new row (id, version, markdown, schema_json)"),
        ("e", 1, 0, "201 spec  >  render, 'Version N' badge, Download .md"),
    ], height=6.2)


# ---------------------------------------------------------------- Fig 4.4 convergence chart
def fig_convergence():
    turns = ["T1", "T2", "T3", "T4", "T5"]
    sat = [3, 4, 5, 6, 7]
    added = ["Problem & Goal,\nCore Features,\nScope & Non-goals", "User Flow", "Constraints &\nAssumptions",
             "Success\nCriteria", "Open\nQuestions"]
    fig, ax = plt.subplots(figsize=(7.6, 3.6))
    bars = ax.bar(range(5), sat, width=0.42, color="#2a78c2", zorder=3)
    for i, (b, s) in enumerate(zip(bars, sat)):
        ax.text(i, s + 0.15, f"{s}/7  ({round(100 * s / 7)}%)", ha="center", fontsize=8, color="#111")
        ax.text(i, -1.55, "+ " + added[i], ha="center", va="top", fontsize=6.6, color="#444")
    ax.set_xticks(range(5)); ax.set_xticklabels([f"Answer {i+1}" for i in range(5)], fontsize=8)
    ax.set_ylim(0, 8.2); ax.set_yticks(range(0, 8)); ax.tick_params(axis="y", labelsize=7.5)
    ax.set_ylabel("Sections satisfied |\u03c3|", fontsize=8)
    ax.grid(axis="y", color="#e5e7eb", zorder=0)
    for sp in ["top", "right"]:
        ax.spines[sp].set_visible(False)
    ax.spines["left"].set_color("#bbb"); ax.spines["bottom"].set_color("#bbb")
    ax.set_title("Sections satisfied after each user answer (demo project 'Demo Todo App', 5 answers)",
                 fontsize=8.8, color=NAVY, loc="left")
    fig.subplots_adjust(bottom=0.32)
    save(fig, "fig4_4_convergence.png")


# ---------------------------------------------------------------- screenshots
def framed(src, dst, crop=None, maxw=1900):
    im = Image.open(src).convert("RGB")
    if crop:
        im = im.crop(crop)
    pad = 6
    out = Image.new("RGB", (im.width + 2 * pad, im.height + 2 * pad), "#cbd5e1")
    out.paste(im, (pad, pad))
    out.save(os.path.join(OUT, dst), optimize=True)


def composite(srcs, labels, dst, crop=None):
    ims = [Image.open(s).convert("RGB") for s in srcs]
    if crop:
        ims = [im.crop(crop) for im in ims]
    w = max(i.width for i in ims)
    lab_h = 46; gap = 18
    H = sum(i.height + lab_h for i in ims) + gap * (len(ims) - 1)
    out = Image.new("RGB", (w, H), "white")
    d = ImageDraw.Draw(out)
    try:
        f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 30)
    except OSError:
        f = ImageFont.load_default()
    y = 0
    for im, lab in zip(ims, labels):
        d.text((4, y + 6), lab, fill="#1f2937", font=f)
        y += lab_h
        out.paste(im, (0, y)); d.rectangle([0, y, im.width - 1, y + im.height - 1], outline="#cbd5e1", width=4)
        y += im.height + gap
    out.save(os.path.join(OUT, dst), optimize=True)


def screenshots():
    s = lambda n: os.path.join(SHOTS, f"shot{n}.png")
    framed(s(1), "fig4_1_apikey.png", crop=(560, 120, 1360, 800))
    framed(s(2), "fig4_2_dashboard.png", crop=(440, 20, 1480, 650))
    composite([s(3), s(4)], ["(a) Interview start - 0% complete", "(b) After the first answer - 43% (3 of 7 sections)"],
              "fig4_3_interview.png", crop=(330, 0, 1520, 845))
    framed(s(8), "fig4_5_complete.png", crop=(360, 0, 1540, 890))
    framed(s(9), "fig4_6_spec.png", crop=(370, 0, 1545, 900))


# ---------------------------------------------------------------- equations
EQS = {
    "eq3_1": r"$S=\{s_1,s_2,\ldots,s_7\},\qquad \sigma_0=\varnothing,\qquad \sigma_t\subseteq S$",
    "eq3_2": r"$\sigma_{t+1}\;=\;\sigma_t\;\cup\;(\,U_t\cap S\,),\qquad U_t=\mathrm{ids}(\mathrm{toolcall}_t)$",
    "eq3_3": r"$\mathrm{Conv}(\sigma_t)\;\Leftrightarrow\;\sigma_t=S\;\Leftrightarrow\;|\sigma_t|=7,\qquad p_t=\mathrm{round}\!\left(100\cdot\frac{|\sigma_t|}{|S|}\right)\%$",
    "eq3_4": r"$\mathrm{Prompt}_t=\mathcal{P}\,(\,S\setminus\sigma_t\,),\qquad |S\setminus\sigma_{t+1}|\;\leq\;|S\setminus\sigma_t|$",
    "eq3_5": r"$\mathrm{Valid}(r)\;=\;[\,\exists\,b\in r:\;b.\mathrm{type}=\mathrm{tool\_use}\,]\;\wedge\;[\,q\neq\varepsilon\,]\;\wedge\;[\,\mathrm{ids}\in\mathrm{Array}\,]$",
    "eq3_6": r"$v_{\mathrm{new}}(P)\;=\;\max\left(\{\,v\mid (P,v)\in\mathrm{spec}\,\}\cup\{0\}\right)+1$",
    "eq3_8": r"$C_{\mathrm{in}}(T)\;=\;\sum_{t=1}^{T}\left(c_{\mathrm{sys}}+\sum_{i=1}^{t}\ell_i\right)\;\approx\;T\,c_{\mathrm{sys}}+\frac{T(T+1)}{2}\,\bar{\ell}\;=\;O(T^{2})$",
}


def equations():
    plt.rcParams["mathtext.fontset"] = "dejavuserif"
    for k, tex in EQS.items():
        fig = plt.figure(figsize=(0.1, 0.1))
        fig.text(0, 0, tex, fontsize=15)
        fig.savefig(os.path.join(OUT, k + ".png"), dpi=200, bbox_inches="tight", pad_inches=0.04, facecolor="white")
        plt.close(fig)


def eq_cases():
    plt.rcParams["mathtext.fontset"] = "dejavuserif"
    fig = plt.figure(figsize=(7.2, 1.0))
    fig.text(0.0, 0.42, r"$\mathrm{prov}(k,h)\;=$", fontsize=15, va="center")
    fig.text(0.205, 0.40, "{", fontsize=60, va="center", family="DejaVu Serif")
    rows = [r"$\mathrm{gemini},\quad$ if $h=\mathrm{anthropic}\;\wedge\;k$ starts with AIza",
            r"$\mathrm{openai},\quad$ if $h=\mathrm{anthropic}\;\wedge\;k$ starts with sk- $\wedge\;k$ not sk-ant-",
            r"$h,\qquad\quad$ otherwise  (anthropic $|$ openai $|$ gemini from header)"]
    for i, r in enumerate(rows):
        fig.text(0.272, 0.80 - i * 0.38, r, fontsize=13, va="center", family="DejaVu Serif")
    fig.savefig(os.path.join(OUT, "eq3_7.png"), dpi=200, bbox_inches="tight", pad_inches=0.04, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    eq_cases()
    fig_architecture(); fig_flowchart(); fig_state_machine(); fig_er_builder(); fig_er_mvp()
    fig_sequences(); fig_convergence(); screenshots(); equations()
    print(sorted(os.listdir(OUT)))
