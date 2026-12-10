// Builds SpecForge_Internship_Presentation.pptx
// Usage: NODE_PATH=<dir with pptxgenjs + jszip> PPTX_SKILL=<pptx skill dir, for apply_theme.js> node deck.js
const path = require("path");
const pptxgen = require("pptxgenjs");
const SKILL = process.env.PPTX_SKILL;
const { applyTheme } = require(path.join(SKILL, "scripts/apply_theme.js"));

const D = {
  name: "Advait Kaushal",
  roll: "[University Roll No.]",
  mentor: "[Mentor Name]",
  designation: "[Designation]",
  session: "Session 2026-27",
};
const FIG = (f) => path.join(__dirname, "fig", f);
const OUT = path.join(__dirname, "SpecForge_Internship_Presentation.pptx");

const THEME = {
  name: "SpecForge Academic",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1F2937", lt1: "FFFFFF", dk2: "1B2A4A", lt2: "EEF2F7",
    accent1: "1B2A4A", accent2: "C2410C", accent3: "2A78C2", accent4: "15803D",
    accent5: "B91C1C", accent6: "64748B", hlink: "2A78C2", folHlink: "6D28D9",
  },
};
const HEX = THEME.colors;

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9";
pres.author = D.name;
pres.title = "SpecForge: Internship Presentation";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;

const FOOT = `SpecForge  |  ${D.name}  |  Dept. of CSE, HPTU Hamirpur`;

pres.defineSlideMaster({
  title: "SF_TITLE",
  background: { color: C.background1 },
  objects: [],
});
pres.defineSlideMaster({
  title: "SF_CONTENT",
  background: { color: C.background1 },
  margin: [0.5, 0.5, 0.6, 0.5],
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.28, w: 9, h: 0.6,
        fontSize: 26, bold: true, color: C.text2, valign: "middle", align: "left", margin: 0 }, text: "" } },
    { text: { text: FOOT, options: { x: 0.5, y: 5.2, w: 6.5, h: 0.3, fontSize: 9, color: C.accent6, margin: 0 } } },
  ],
  slideNumber: { x: 9.0, y: 5.2, w: 0.5, h: 0.3, fontSize: 9, color: C.accent6, align: "right" },
});

let section = null;
function slide(sectionTitle, title) {
  if (sectionTitle !== section) { pres.addSection({ title: sectionTitle }); section = sectionTitle; }
  const s = pres.addSlide({ masterName: "SF_CONTENT", sectionTitle });
  s.addText(title, { placeholder: "title" });
  return s;
}

// labelled bullet list: items = [[label, text], ...] or strings
function bullets(s, items, box, fs = 15, name = "Body") {
  const runs = [];
  items.forEach((it, i) => {
    const last = i === items.length - 1;
    const base = { bullet: { indent: 16 }, paraSpaceAfter: 7, breakLine: !last };
    if (Array.isArray(it)) {
      runs.push({ text: it[0] + ": ", options: { ...base, bold: true, color: C.text2, breakLine: false } });
      runs.push({ text: it[1], options: { breakLine: !last } });
    } else {
      runs.push({ text: it, options: { ...base } });
    }
  });
  s.addText(runs, { ...box, fontSize: fs, color: C.text1, valign: "top", margin: 2, isTextBox: true, objectName: name });
}

function table(s, header, rows, box, colW, fs = 12, resultCol = -1) {
  const hdr = header.map((h) => ({ text: h, options: { bold: true, color: C.background1, fill: { color: C.text2 } } }));
  const body = rows.map((r, ri) => r.map((c, ci) => {
    const o = { color: C.text1, fill: { color: ri % 2 ? C.background1 : C.background2 } };
    if (ci === resultCol) {
      o.bold = true;
      o.color = c.startsWith("FAIL") ? C.accent5 : C.accent4;
    }
    if (ci === 0) o.bold = true;
    return { text: c, options: o };
  }));
  s.addTable([hdr, ...body], { ...box, colW, fontSize: fs, fontFace: THEME.bodyFontFace,
    border: { type: "solid", pt: 0.5, color: "CBD5E1" }, margin: [3, 5, 3, 5], valign: "middle", objectName: "Table" });
}

function numCircle(s, n, x, y, d, fill) {
  s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fill }, line: { color: fill }, objectName: `Num ${n}` });
  s.addText(String(n), { x, y, w: d, h: d, fontSize: 13, bold: true, color: C.background1, align: "center",
    valign: "middle", margin: 0, isTextBox: true, objectName: `Num label ${n}` });
}

// ---------------------------------------------------------------- 1. Title
pres.addSection({ title: "Title" }); section = "Title";
{
  const s = pres.addSlide({ masterName: "SF_TITLE", sectionTitle: "Title" });
  s.addText("Internship Presentation on", { x: 0.5, y: 0.35, w: 9, h: 0.35, fontSize: 14, italic: true,
    color: C.text1, align: "center", isTextBox: true, objectName: "Kicker" });
  s.addText("SpecForge: AI-Guided Idea-to-Specification Platform", { x: 0.5, y: 0.72, w: 9, h: 0.95,
    fontFace: THEME.headFontFace, fontSize: 27, bold: true, color: C.text2, align: "center", isTextBox: true, objectName: "Title" });
  s.addText("A Schema-Anchored Conversational Interview Engine with Forced Tool-Use, Multi-Provider LLM Support and Versioned Specification Generation",
    { x: 1.0, y: 1.72, w: 8, h: 0.6, fontSize: 14, color: C.accent2, align: "center", isTextBox: true, objectName: "Subtitle" });
  s.addText([
    { text: "Submitted by: ", options: { bold: true } }, { text: `${D.name}  (${D.roll})`, options: { bold: true, breakLine: true } },
    { text: "Under the mentorship of: ", options: { bold: true } }, { text: `${D.mentor}, ${D.designation}`, options: { breakLine: true } },
    { text: "Organisation: ", options: { bold: true } }, { text: "Chingu Voyage 61 (Chingu.io)", options: { breakLine: true } },
    { text: "Live demo: ", options: { bold: true } }, { text: "v61-tier3-team-36-two.vercel.app" },
  ], { x: 0.6, y: 2.6, w: 6.6, h: 1.5, fontSize: 14, color: C.text1, paraSpaceAfter: 4, valign: "top",
    isTextBox: true, objectName: "Candidate" });
  s.addImage({ path: path.join(__dirname, "logo.png"), x: 7.75, y: 2.55, w: 1.45, h: 1.45, altText: "HPTU logo", objectName: "Logo" });
  s.addText([
    { text: "Department of Computer Science and Engineering", options: { bold: true, breakLine: true } },
    { text: `Himachal Pradesh Technical University, Hamirpur (H.P.)  |  ${D.session}` },
  ], { x: 0.5, y: 4.35, w: 9, h: 0.65, fontSize: 13, color: C.text1, align: "center", isTextBox: true, objectName: "Department" });
  s.addNotes("Introduce yourself, the project title and the internship programme. One line pitch: SpecForge turns a vague product idea into a structured, versioned specification through an AI-guided interview that knows when it is finished.");
}

// ---------------------------------------------------------------- 2. Outline
{
  const s = slide("Overview", "Outline");
  const items = ["Introduction", "Problem Statement", "Objectives", "Literature Survey", "System Architecture",
    "Methodology and Workflow", "Technology Stack", "Testing and Results", "Conclusion and Future Work", "References"];
  items.forEach((t, i) => {
    const col = i < 5 ? 0 : 1, row = i % 5;
    const x = 0.8 + col * 4.4, y = 1.25 + row * 0.72;
    numCircle(s, i + 1, x, y, 0.45, i === 7 ? C.accent2 : C.text2);
    s.addText(t, { x: x + 0.6, y, w: 3.6, h: 0.45, fontSize: 17, color: C.text1, valign: "middle", margin: 0,
      isTextBox: true, objectName: `Outline ${i + 1}` });
  });
  s.addNotes("Ten sections, mirroring the internship report. Section 8 is where the honest numbers are: 45 tests, 42 pass, 3 fail.");
}

// ---------------------------------------------------------------- 3. Introduction
{
  const s = slide("Overview", "1. Introduction");
  bullets(s, [
    "SpecForge is a web platform, built in Chingu Voyage 61, that turns a rough product idea into a structured software specification.",
    "An AI interviewer asks one question at a time and tracks which of 7 required spec sections the answers have covered.",
    "When all 7 are covered, the user generates a Markdown spec; each regeneration is saved as a new version.",
    "Bring-your-own-key: Anthropic Claude, OpenAI GPT-4o or Google Gemini; no sign-up, a magic-link workspace instead.",
  ], { x: 0.5, y: 1.05, w: 5.1, h: 3.95 }, 14);
  s.addImage({ path: FIG("fig4_2_dashboard.png"), x: 5.85, y: 1.35, w: 3.65, h: 2.23, altText: "SpecForge workspace dashboard", objectName: "Dashboard screenshot" });
  s.addText("Workspace dashboard (deployed build)", { x: 5.85, y: 3.65, w: 3.65, h: 0.3, fontSize: 11, italic: true,
    color: C.accent6, align: "center", isTextBox: true, objectName: "Caption" });
  s.addNotes("Explain the idea-to-spec gap: most project failures start with an incomplete specification. SpecForge makes the gaps visible and refuses to generate until they are filled.");
}

// ---------------------------------------------------------------- 4. Problem Statement
{
  const s = slide("Overview", "2. Problem Statement");
  bullets(s, [
    ["Completeness", "people stop describing an idea when they run out of thoughts, not when the spec is complete."],
    ["Output reliability", "free-form LLM replies change shape every run and cannot be parsed or tracked reliably."],
    ["Key custody and choice", "users want to use their own API key and preferred provider, not a single vendor."],
    ["Durability", "a failed AI call must not corrupt the conversation, and regenerating a spec must never overwrite history."],
    ["Maintainability", "a time-boxed team of four needs modules that can be built and tested in parallel."],
  ], { x: 0.5, y: 1.15, w: 9, h: 3.85 }, 17);
  s.addNotes("Each problem maps to one design decision later: schema-anchored state, forced tool calls, BYOK adapter, atomic commits and append-only versions, and a layered module structure.");
}

// ---------------------------------------------------------------- 5. Objectives
{
  const s = slide("Overview", "3. Objectives");
  const obj = [
    "Design a schema of 7 spec sections and an immutable interview state that records which sections are satisfied.",
    "Build an interview engine that forces every LLM reply through a typed tool call (update_interview, emit_spec).",
    "Support multiple LLM providers behind a single client interface with bring-your-own-key headers.",
    "Persist each turn atomically and store every generated spec as a new, never-overwritten version.",
    "Deploy a working web application (Vercel + Neon) and verify it with automated tests.",
  ];
  obj.forEach((t, i) => {
    const y = 1.1 + i * 0.78;
    numCircle(s, i + 1, 0.55, y + 0.05, 0.42, C.accent2);
    s.addText(t, { x: 1.15, y, w: 8.35, h: 0.55, fontSize: 15, color: C.text1, valign: "middle", margin: 0,
      isTextBox: true, objectName: `Objective ${i + 1}` });
  });
  s.addNotes("Be upfront: objective 4 is met, and objective 5 is only partly met, because 3 of 45 tests fail on the Gemini path in the spec route.");
}

// ---------------------------------------------------------------- 6. Literature Survey
{
  const s = slide("Background", "4. Literature Survey");
  table(s, ["Parameter", "Spec templates (PRD / SRS docs)", "General AI chat assistants", "SpecForge (Proposed)"], [
    ["Completeness check", "None; manual review", "None; ends when user stops", "7 tracked sections; gate before generation"],
    ["Output structure", "Fixed headings, free text", "Free prose, varies per run", "Forced tool call: markdown + sections"],
    ["Progress visibility", "None", "None", "Live progress  p = |σ| / 7"],
    ["Versioning", "Manual file copies", "Chat history only", "Append-only versions v1, v2, ..."],
    ["Provider choice", "Not applicable", "Single vendor", "Anthropic / OpenAI / Gemini (BYOK)"],
    ["User effort", "High (blank page)", "Low, but unguided", "Low, guided one question at a time"],
  ], { x: 0.5, y: 1.05, w: 9 }, [1.65, 2.2, 2.2, 2.95], 13);
  s.addText("Inference: SpecForge combines the structure of templates with the ease of AI chat, and adds a measurable stopping condition that neither has.",
    { x: 0.5, y: 3.85, w: 9, h: 0.6, fontSize: 15, italic: true, color: C.text2, isTextBox: true, objectName: "Inference" });
  s.addNotes("Templates give structure but no guidance; chat gives guidance but no structure or end point. SpecForge's contribution is the explicit completion criterion.");
}

// ---------------------------------------------------------------- 7. Architecture
{
  const s = slide("Design", "5. System Architecture");
  s.addImage({ path: FIG("fig3_1_architecture.png"), x: 0.5, y: 1.0, w: 3.85, h: 4.08, altText: "Four-tier system architecture", objectName: "Architecture diagram" });
  bullets(s, [
    ["Client Layer", "Next.js 16 / React 19; API-key gate, workspace dashboard, chat with live progress, spec viewer."],
    ["API Layer", "App Router route handlers; validate input, authenticate the workspace token, resolve the provider."],
    ["Domain Core", "spec schema and immutable state, interview engine, spec generator, LLMClient adapter."],
    ["Persistence", "PostgreSQL (Neon) repositories: atomic turn UPSERT, row-locked versioned specs."],
  ], { x: 4.65, y: 1.1, w: 4.85, h: 3.9 }, 15);
  s.addNotes("Walk top to bottom. Key point: the domain core does not know which provider is used; the LLMClient interface hides Anthropic SDK versus OpenAI-compatible fetch.");
}

// ---------------------------------------------------------------- 8. Methodology
{
  const s = slide("Design", "6. Methodology and Workflow");
  bullets(s, [
    ["Workspace", "POST /api/workspaces returns a UUID magic token, sent with every later request in a header."],
    ["Interview turn", "prompt lists only unsatisfied sections → model must call update_interview → payload validated."],
    ["Atomic commit", "messages and state saved in one UPSERT; on model failure nothing is saved, so the turn can be retried."],
    ["Convergence", "Generate Spec unlocks only when every section is satisfied (σ = S)."],
    ["Spec generation", "model must call emit_spec; saved as version max + 1 under a row lock and UNIQUE(project, version)."],
    ["Key equations", "σ(t+1) = σ(t) ∪ (U(t) ∩ S);   progress p = |σ| / 7;   v(new) = max(v) + 1."],
  ], { x: 0.5, y: 1.1, w: 9, h: 3.95 }, 15.5);
  s.addNotes("The union makes progress monotone: a section can never become unsatisfied, and intersecting with S ignores any section id the model invents.");
}

// ---------------------------------------------------------------- 9. Tech stack
{
  const s = slide("Design", "7. Technology Stack");
  table(s, ["Layer", "Technology", "Purpose"], [
    ["Framework", "Next.js 16.2 (App Router), React 19.2", "UI pages and REST route handlers in one app"],
    ["Language", "TypeScript (strict)", "Typed domain model and tool payloads"],
    ["Database", "PostgreSQL (Neon) via postgres.js 3.4", "Workspaces, projects, conversations, spec versions"],
    ["AI providers", "@anthropic-ai/sdk 0.109; OpenAI-compatible fetch", "Claude Sonnet 4.6, GPT-4o, Gemini 2.5 Pro"],
    ["Testing", "Vitest 3.2", "Unit and route-handler tests with mocked LLM"],
    ["Deployment", "Vercel + Neon", "Hosting and managed Postgres"],
    ["Prototype (mvp/)", "Prisma 6.19, Auth.js v5, Tailwind 4", "Developer delivery console with login"],
  ], { x: 0.5, y: 1.05, w: 9 }, [1.7, 3.5, 3.8], 14);
  s.addNotes("Gemini is reached through Google's OpenAI-compatible endpoint, so one fetch-based adapter covers both OpenAI and Gemini.");
}

// ---------------------------------------------------------------- 10. Testing
{
  const s = slide("Results", "8. Testing and Results");
  const stats = [["45", "automated tests", C.text2], ["42", "passed", C.accent4], ["3", "failed", C.accent5]];
  stats.forEach(([n, l, col], i) => {
    const x = 0.5 + i * 1.15;
    s.addText(n, { x, y: 1.0, w: 1.05, h: 0.65, fontFace: THEME.headFontFace, fontSize: 36, bold: true, color: col,
      align: "center", margin: 0, isTextBox: true, objectName: `Stat ${l}` });
    s.addText(l, { x, y: 1.65, w: 1.05, h: 0.3, fontSize: 11, color: C.accent6, align: "center", margin: 0,
      isTextBox: true, objectName: `Stat label ${l}` });
  });
  s.addText("Vitest suites with a mocked LLM; failures traced to the spec route handling only the Anthropic and OpenAI providers.",
    { x: 4.1, y: 1.05, w: 5.4, h: 0.85, fontSize: 13, color: C.text1, valign: "middle", isTextBox: true, objectName: "Test summary" });
  table(s, ["Test Scenario", "Expected Behaviour", "Result"], [
    ["Section union, unknown ids", "Monotone union; invented ids ignored", "Passed"],
    ["Turn saved atomically", "Messages + state in one write", "Passed"],
    ["Spec regenerated", "New version; older versions kept; row lock", "Passed"],
    ["Generate before convergence", "400; no spec created", "Passed"],
    ["Model fails in chat turn", "502; conversation unsaved", "FAILED (500)"],
    ["Gemini key missing / 'env' key", "400 / server key used", "FAILED (2 tests)"],
  ], { x: 0.5, y: 2.15, w: 9 }, [2.8, 4.3, 1.9], 13, 2);
  s.addNotes("Do not hide the 3 failures. The chat route returns 500 instead of 502 when the model call throws, and the spec route has no Gemini branch. Both are small fixes listed as future work.");
}

// ---------------------------------------------------------------- 11. Demo results
{
  const s = slide("Results", "8. Testing and Results: Live Demo");
  s.addChart(pres.charts.BAR, [{
    name: "Sections satisfied",
    labels: ["Answer 1", "Answer 2", "Answer 3", "Answer 4", "Answer 5"],
    values: [3, 4, 5, 6, 7],
  }], {
    x: 0.5, y: 1.0, w: 5.0, h: 3.95, barDir: "col", chartColors: [HEX.accent3],
    showTitle: true, title: "Sections satisfied after each answer (of 7)", titleFontSize: 12, titleColor: HEX.dk2,
    titleFontFace: "+mn-lt", showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 11,
    dataLabelColor: HEX.dk1, dataLabelFontFace: "+mn-lt", valAxisMinVal: 0, valAxisMaxVal: 7, valAxisMajorUnit: 1,
    catAxisLabelColor: "475569", valAxisLabelColor: "475569", catAxisLabelFontSize: 11, valAxisLabelFontSize: 10,
    catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt",
    valGridLine: { color: "E5E7EB", size: 0.5 }, catGridLine: { style: "none" }, showLegend: false, barGapWidthPct: 80,
    objectName: "Convergence chart",
  });
  s.addImage({ path: FIG("fig4_6_spec.png"), x: 5.8, y: 1.05, w: 3.7, h: 2.84, altText: "Generated specification version 1", objectName: "Spec screenshot" });
  s.addText("Demo project \"Todo App\": 43% after the first answer, 100% after the fifth; spec v1 generated and downloadable as .md.",
    { x: 5.8, y: 3.95, w: 3.7, h: 0.95, fontSize: 12, italic: true, color: C.accent6, isTextBox: true, objectName: "Caption" });
  s.addNotes("This is the recorded demo on the deployed site. The first answer covered three sections at once, so progress jumped from 0 to 43 percent.");
}

// ---------------------------------------------------------------- 12. Conclusion
{
  const s = slide("Close", "9. Conclusion and Future Work");
  const col = (x, head, fill, items, name) => {
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.05, w: 4.3, h: 3.95, rectRadius: 0.08,
      fill: { color: C.background2 }, line: { color: C.background2 }, objectName: `${name} card` });
    s.addText(head, { x: x + 0.25, y: 1.18, w: 3.8, h: 0.45, fontFace: THEME.headFontFace, fontSize: 18, bold: true,
      color: fill, margin: 0, isTextBox: true, objectName: `${name} heading` });
    bullets(s, items, { x: x + 0.2, y: 1.7, w: 3.95, h: 3.2 }, 14, `${name} list`);
  };
  col(0.5, "Conclusion", C.text2, [
    "A working idea-to-spec platform was built and deployed.",
    "Forced tool calls make every AI reply parseable and trackable.",
    "Progress only grows, and generation waits for all 7 sections.",
    "Turns commit atomically; spec versions are never overwritten.",
  ], "Conclusion");
  col(5.2, "Future Work", C.accent2, [
    "Fix the 3 failing tests: Gemini branch in spec route, 502 mapping.",
    "Remove the Windows-only rollup dependency and token / response logging.",
    "Add a turn limit and stop the post-convergence question.",
    "Spec diffing across versions, export to issues, team sharing.",
  ], "Future");
  s.addNotes("Future work starts with fixing what is known to be broken before adding features.");
}

// ---------------------------------------------------------------- 13. References
{
  const s = slide("Close", "10. References");
  const refs = [
    "IEEE, \"IEEE Recommended Practice for Software Requirements Specifications,\" IEEE Std 830-1998.",
    "Anthropic, \"Tool use with Claude,\" Claude API documentation, 2026.",
    "OpenAI, \"Function calling,\" OpenAI API documentation; Google, \"Gemini OpenAI compatibility,\" 2026.",
    "Vercel, Next.js 16 App Router documentation, 2026.",
    "PostgreSQL Global Development Group, PostgreSQL Documentation: explicit locking (SELECT ... FOR UPDATE).",
    "Chingu, Voyage 61 Tier 3 Team 36 repository and project description, 2026.",
  ];
  s.addText(refs.map((r, i) => ({ text: `[${i + 1}]  ${r}`, options: { breakLine: i < refs.length - 1, paraSpaceAfter: 6 } })),
    { x: 0.5, y: 1.05, w: 9, h: 2.9, fontSize: 13, color: C.text1, valign: "top", isTextBox: true, objectName: "Reference list" });
  s.addText("Thank You", { x: 0.5, y: 4.1, w: 9, h: 0.65, fontFace: THEME.headFontFace, fontSize: 30, bold: true,
    color: C.text2, align: "center", isTextBox: true, objectName: "Thank you" });
  s.addNotes("Thank the mentor and the Chingu team (Stamatis Kamisakis, Nikhil Rajgarhia, Fouad). Invite questions.");
}

// pptxgenjs emits an extra <a:pPr> (with buNone) before every non-first run of a
// paragraph; that is invalid OOXML and kills the bullet. Drop any pPr that follows a run.
async function fixMidParagraphPPr(file) {
  const fs = require("fs");
  const JSZip = require("jszip");
  const zip = await JSZip.loadAsync(fs.readFileSync(file));
  for (const name of Object.keys(zip.files).filter((n) => /^ppt\/slides\/slide\d+\.xml$/.test(n))) {
    const xml = await zip.file(name).async("string");
    const fixed = xml.replace(/(<\/a:r>)<a:pPr\b[^>]*?(?:\/>|>.*?<\/a:pPr>)/g, "$1");
    if (fixed !== xml) zip.file(name, fixed);
  }
  fs.writeFileSync(file, await zip.generateAsync({ type: "nodebuffer", compression: "DEFLATE" }));
}

(async () => {
  await pres.writeFile({ fileName: OUT });
  await fixMidParagraphPPr(OUT);
  await applyTheme(OUT, THEME);
  console.log("wrote", OUT);
})();
