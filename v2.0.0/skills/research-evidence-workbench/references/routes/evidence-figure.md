# Evidence and figure route

Use this route for figures or tables backed by registered evidence or analysis.
It absorbs `scientific-visualization`, `scientific-plot-rendering`,
`figure-publication-qa`, and `origin-project-adapter`.

## Intake

Require accepted claim IDs with semantic-gate outcomes or an `analysis_record/v1`
and data-lineage manifest. Also require a publication-figure profile when QA is
requested. A planned dataset may produce only a design artifact, not a result.

## Steps

1. **`scientific-visualization`** — write `visualization_spec/v1` (or a
   compatible `visualization_brief/v2`) containing the question, accepted claim
   IDs, source/metric fields for every series, gate status, encodings, labels,
   uncertainty, caption, accessibility text, and excluded claims. Do not render
   at this step.
2. **`scientific-plot-rendering`** — with passed spec, explicit input paths,
   and `data_lineage_manifest/v1`, render only encoded data to SVG, PDF, TIFF,
   and PNG. Emit `figure_manifest/v1` with per-file SHA-256 and preserve
   caption/accessibility/excluded-claim boundaries.
3. **`figure-publication-qa`** — independently check the manifest/profile:
   headers, required formats, dimensions, nonempty files, hashes, SVG metadata,
   and profile boundaries. Emit `figure_qa_receipt/v1` with the real command
   and exit status. Production never certifies its own QA.
4. **`origin-project-adapter`** — optional capability detection only. It may
   emit `origin_adapter_receipt/v1`; it must not read, create, import, launch,
   or modify Origin project files. On unsupported or unverified environments,
   report `NOT_VERIFIED` and continue with portable artifacts only.

## Outputs

Emit visualization specification, data lineage, candidate artifacts in the
declared formats, figure manifest, independent QA receipt, and optional Origin
adapter receipt. Keep every chart series connected to source/analysis IDs.

## Gates and status handling

If a renderer, parser, format, or Origin integration is absent, return
`NOT_VERIFIED` for the affected output—never a substitute or a guessed PASS.
Only a QA receipt where all required FQ01–FQ12 checks are `PASS` supports a
publication-ready technical claim; even that is review evidence, not submission
permission. A rendered candidate or `.opju` filename alone proves neither QA
nor Origin execution.
