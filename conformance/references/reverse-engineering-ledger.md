# Public reverse-engineering ledger

Inspected on 2026-08-28 as architecture candidates only. No source code, prompts, templates, assets, or private materials were copied into ACADEMIC-SKILL-001.

| Candidate | Inspected commit | Observed shape | Adopted pattern | Explicitly not adopted |
|---|---|---|---|---|
| ViewWay/academic-research-skill | `5b397c4cff054bf4902c43ac711f2400f4fa7ffd` | 1 Skill, no `agents/openai.yaml`; README claims more components than the inspected tree contains | stage passport, integrity-gate idea | README-only capability claims, unsupported frontmatter, monolith |
| LeonChaoX/qinyan-academic-skills | `df5a498a81e0f9c8f79d814446dcf9e9b8f68888` | 187 Skills, 5 `openai.yaml` files, mixed upstream terms | selective install and catalog idea | remote self-update, `curl | bash`, mixed-license content, provider key dependency |
| ericluo04/claude-academic-workflow | `cc048e1d44960e342f0c09e97aa9a7afe89c164d` | 21 Skills, no `openai.yaml`, environment-specific instructions | narrow lifecycle responsibilities and reproducibility emphasis | personal absolute paths, Claude-only paths, required R/TeX/Node stack |
| littlelelephant/literature-review-agent | `3193954ee2ea85ab725853e177f581062ab95b50` | two Python agents, not Skills, AGPL-3.0 | typed handoff, resumable artifacts, abstract/full-text distinction | code, hosted-model and parser dependencies |
| gallantlab/literature-review-toolkit | `4fec90d5951d7d9d441eb970a9cfbd0457831448` | verification toolkit, not Skills | canonical identifiers, distinct NOT_FOUND/ERROR, mechanical bookkeeping | code and platform dependencies |
| lcrawfurd/claude-skills | `1d76ecca95b691d1aac05b81741bdde64cc91f50` | five Markdown prompts, no standard Skill metadata or license | independent late-stage review lenses | prompt text and installation claims |
| SciToolsmith/academic-figure | `d801c029352f806ec9231fab9935e858f6e8d6ce` | Apache-2.0 scientific-figure workflow with separate contract, render manifest and QA | backend-neutral figure contract, artifact inspection and stable QA IDs | source code, templates, gallery assets and unverified style claims |
| showyourwork/showyourwork | `63a9571f709d5d92bb88d24dfb7d15a1e5eafb8b` | MIT reproducible-article workflow binding data, code, figures and LaTeX | content-addressed dependency and clean rebuild concepts | Snakemake/LaTeX runtime and hosted workflow assumptions |
| garrettj403/SciencePlots | `b9b16959570bd2fbc9ff5118bacc423c3bddd592` | MIT Matplotlib style sheets for papers, journals and CJK | restrained style and accessible palette references | LaTeX requirement, bundled styles and any claim that style alone proves compliance |
| matplotlib/pytest-mpl | `113f1640bdd9a9de21bb890ca26b075472b3f1da` | image-regression plugin using RMS or hashes | tolerance-based render regression after semantic assertions | vendored plugin code and pixel comparison as a substitute for data checks |
| deliuou/originplot-skill | `4b072a07786f5eeef2ab4b239ab719df70874178` | MIT FigureSpec driving Windows Origin and OPJU export | isolate an optional Origin adapter behind the portable contract | Origin runtime assumptions, templates, code and native-pass claims on macOS |
| originlab/Python-Samples | `9d2907866a74c7791b4ad63c6de512ab5793ed1e` | official MIT examples for the open Python bridge to commercial Origin | API truth source for capability detection and save/reopen checks | Origin binaries, commercial templates, examples or implied software license |

Clean-room rule: public candidates are evidence about useful patterns, not dependencies or reusable implementation material. Every final package file is authored for the locked contracts in this workspace.
