# Acceptance matrix

This matrix is normative for `ACADEMIC-SKILL-001`. A `PASS` means the check was
actually executed and its recorded exit code was zero. Missing dependencies or
network access are `NOT_VERIFIED`, never `PASS`.

## T1 - hermetic and required

| ID | Gate | Threshold |
|---|---|---|
| Q01 | 21 `SKILL.md` files and 21 quoted `agents/openai.yaml` files | 100% |
| Q02 | local links, folder names, frontmatter and schemas | 100% |
| Q03 | portable paths; no symlink, hardlink, cache or dependency tree | zero findings |
| Q04 | line, input, passport, handoff, source, evidence, figure and receipt contracts | pass |
| Q05 | prohibited input fixtures | 100% rejected |
| Q06 | claim, matrix, visualization and report provenance | 100% |
| Q07 | `measured/documented/inferred/designed` semantics | zero upgrades |
| Q08 | invented source, result, capability or case | zero findings |
| Q09 | secret, private path, account data and internal identifier scan | zero findings |
| Q10 | deterministic manifest and safe ZIP round trip | exact match |

## T2 - public behavior and required

The RAG/DPR/FiD and full Palmer Penguins examples must execute offline after
their public inputs have been captured with provenance. Palmer must produce
real SVG, PDF, TIFF and PNG figures plus a render manifest. The patent example must
complete the shared six-stage evidence path and stop before drafting while the
topic gate is waiting. A source or locator failure must produce `BLOCKED`,
`NEEDS_REVIEW`, or `NOT_VERIFIED`.

## T3 - figures and documents

Scientific figures are required to pass semantic object checks before visual
comparison. SVG must be parseable and self-contained; PDF must preserve vector
content and embed all fonts; TIFF must match its declared physical dimensions
and at least 600 DPI. Approved profiles require complete units, scale, sample
size and uncertainty semantics, redundant non-color encodings, grayscale/CVD
previews, and zero clipping, overlap or missing glyphs.

The frozen Yanzhou A4 academic report must embed one passed real scientific
figure, parse as OOXML, render to PDF with a text layer, and pass page-by-page
image inspection. Patent document
body generation is intentionally not applicable while the human topic gate is
waiting; the gate behavior itself is required and must pass. A blank or
body-free placeholder must not be represented as a completed patent document.

## Release state

`READY_FOR_HUMAN_REVIEW` requires all applicable required checks to pass,
P0/P1 = 0, privacy/fabrication findings = 0, and no external action. This state
is not installation, publication, deployment, legal approval, or submission.
