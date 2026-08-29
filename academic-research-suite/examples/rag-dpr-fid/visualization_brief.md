# Visualization brief

## Intended question

Show the abstract-level division of retrieval and generation roles across RAG, DPR, and FiD.

## Proposed figure

A three-row method map: RAG (retrieved memory plus generator), DPR (question/passage dense retrieval), and FiD (multiple retrieved passages combined by a sequence-to-sequence model).

## Evidence mapping

Rows map respectively to `RAG_METHOD`, `DPR_METHOD`, and `FID_METHOD`; each has a `PASS` record in `evidence_semantics_gate.jsonl`. The figure must label its source level as “abstract-level method framing.”

## Claims excluded

Do not show decoder-stage attention, accuracy, ranking, latency, cost, causal superiority, or a complete history of retrieval-augmented systems. No series or values are plotted because this sample contains no verified numeric comparison.
