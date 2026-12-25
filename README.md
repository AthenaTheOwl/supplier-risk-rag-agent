# Supplier risk RAG agent

Twenty-three filing excerpts from ten CIKs. Ask about export controls and every answer has to point at a verbatim span; otherwise it refuses. The polite word is citation faithfulness. The useful word is receipts.

**Live demo:** [supplier-risk-rag-agent.streamlit.app](https://supplier-risk-rag-agent.streamlit.app)

Filing search, comparison and portfolio rollups work without a key. To enable live evidence ordering, paste the key for the selected provider into the sidebar.
Anthropic is the default; an OpenAI key is required only when `LLM_PROVIDER=openai`
is configured. Keys live in `st.session_state` for the browser session only; they
are never logged, stored, or persisted. CI evals run without keys.

## What makes this RAG worth reading

- Citation spans and filing attribution are verified after generation. Every cited span must appear verbatim in a retrieved chunk, and its CIK, accession and section must match that chunk; `src/retrieval/citations.py` raises if they do not. [Evidence boundary and negative tests](docs/citation-evidence-boundary.md).
- Five eval suites gate every push: retrieval quality, citation faithfulness, supplier-risk questions, refusal cases, and adversarial refusal precision.
- The default ranker is deterministic: 60% normalized BM25, 25% cosine over local hashing embeddings, and 15% term overlap.
- Cross-encoder reranking remains opt-in because the sample experiment broke citation faithfulness and was reverted.
- Anthropic is the default provider and OpenAI is the alternate via `LLM_PROVIDER`. Demo keys flow through an explicit `Keys` object, not environment reads.

## First thing to try

Open the demo and ask:

```text
Which suppliers disclosed export-control exposure?
```

Then inspect the citations. If a span cannot be verified against the retrieved text, the answer should refuse instead of sounding confident.

Open **Compare filings** to read the two dated NVIDIA disclosures side by side, without a key. For the July quarter NVIDIA reported one direct customer at 16% of revenue. For the October quarter it reported three at 14%, 11%, and 11%. Those disclosures do not identify customers across periods. The first starter question retrieves the October filing. [July-quarter Form 10-Q](https://www.sec.gov/Archives/edgar/data/1045810/000104581026000075/nvda-20260726.htm) · [October-quarter Form 10-Q, filed December 9](https://www.sec.gov/Archives/edgar/data/1045810/000104581026000101/nvda-20261025.htm)

The first starter question asks whether any customer reached 10% of Micron's revenue. Its Form 10-Q for the quarter ended December 3, 2026 says no customer reached 10% of revenue in the first three months of fiscal 2027. The same note puts one customer at 17% in the first three months of fiscal 2026. Dropping below 10% does not show that this customer bought less: total revenue rose from $13,643 million to $63,613 million between those quarters. [Micron Form 10-Q, filed December 18, Notes 13 and 16](https://www.sec.gov/Archives/edgar/data/723125/000072312526000044/mu-20261203.htm)

### Live evidence ordering

The **Live evidence order** toggle lets the selected provider order the verified
evidence. The provider must return every existing citation label exactly once in
JSON. Local code renders the original source spans and filing identities in that
order. Generated prose is never attached to the verified citations.

The app distinguishes an accepted live order, rejected live output, and a failed
provider call. Rejected or failed output falls back to the deterministic verified
answer with a visible reason. This preserves the retrieved evidence coverage; it
does not establish that the sample corpus is complete or current.

The ordering guard and alternate-provider credential resolver have offline fake
client/key regressions. The paired five-suite results are in
`reports/live-evidence-order-baseline.json` and `reports/live-evidence-order-variant.json`.
These reports make no claim of a live OpenAI API check.

## Try it locally

```powershell
python -m uv sync --all-groups
Copy-Item .env.example .env       # set ANTHROPIC_API_KEY + OPENAI_API_KEY for local dev
$env:STREAMLIT_LOCAL = "1"
python -m uv run streamlit run app.py
```

For the hosted demo, paste keys directly in the sidebar. The trust model is documented at [docs/trust_model.md](docs/trust_model.md).

## Source corpus

The checked-in sample corpus holds 23 pre-chunked excerpts under `data/sample_corpus/`. They cover export controls, customer concentration, advanced packaging, supplier capacity, third-party foundries, and long-lead equipment risk.

Full EDGAR fetch is opt-in and applies a SEC-compliant `User-Agent` plus a rate cap.

## EDGAR refresh

The checked-in demo reads `data/sample_corpus/` by default. Live EDGAR refresh is a corpus-management job that writes ignored generated artifacts under `data/generated/edgar_corpus/`.

```powershell
# Plan the filings that would be downloaded; fetches submissions
# metadata only and does not write output files.
python -m uv run python -m src.ingest.run_ingest --refresh-edgar --dry-run

# Build a generated JSONL corpus in the same shape as sample_corpus.
python -m uv run python -m src.ingest.run_ingest --refresh-edgar `
  --manifest data/sample_manifest.json `
  --output data/generated/edgar_corpus/chunks.jsonl `
  --refresh-manifest data/generated/edgar_corpus/manifest.json
```

Set `SEC_USER_AGENT` to a descriptive application/contact string before live refresh. SEC fair-access guidance asks automated clients to declare a User-Agent and stay below 10 requests/second: https://www.sec.gov/edgar/searchedgar/accessing-edgar-data.htm.

## Evidence gates

```powershell
python -m uv run pytest --cov=src --cov-fail-under=70
python -m uv run python -m src.evals.runner --suite all
python scripts/spec_check.py
python scripts/voice_lint.py
python scripts/validate_decisions.py
python scripts/validate_roles.py
python scripts/validate_tools.py
python scripts/validate_policies.py
```

The five eval suites run against the in-memory sample corpus with no vendor keys required.

A scheduled workflow, `.github/workflows/replay-freshness.yml`, replays the canonical sample twice a month and commits the dated replay record, so the reproducibility claim is re-checked on a fixed schedule instead of when someone remembers.

## Live demo

Deploy with Streamlit Cloud using:

```text
streamlit_app.py
```

Local run:

```powershell
python -m uv run streamlit run streamlit_app.py
```

## Governance

The repo runs under the Cognitive Delivery Control Plane. Specs, decisions, agent contracts, release ledgers, reset ledgers, and validation scripts live in the open because citation discipline is easier to trust when the receipts are next to the app.

Key records:

- [DEC-CIT-001](decisions/DEC-CIT-001-verbatim-span-verification-post-generation.md) - verbatim span verification.
- [DEC-EVL-001](decisions/DEC-EVL-001-four-suite-eval-gate-with-thresholds.md) - original four-suite eval gate; [DEC-EVL-012](decisions/DEC-EVL-012-edgar-refresh-and-adversarial-refusal-suite.md) adds the adversarial refusal precision suite.
- [DEC-RET-001](decisions/DEC-RET-001-hybrid-bm25-cosine-term-overlap-weighted.md) - deterministic hybrid ranker.
- [DEC-LLM-002](decisions/DEC-LLM-002-keys-flow-via-explicit-keys-object-no-env-reads.md) - explicit key flow.

## Connects to

- `chip-supply-chain-map` for graph-level supply-chain exposure.
- `LLM-evaluation-framework` for reusable eval patterns.
- `ai-supply-chain-copilot-prd` for the exception-workbench product wrapper.

## Stack

Python 3.11, Anthropic SDK, OpenAI SDK, Chroma local-only, Streamlit, uv, pytest. Default Anthropic model is `claude-sonnet-4-6`.

## What's intentionally absent

- Live EDGAR pull on every query.
- Multi-tenant deployment.
- A learned reranker by default.
- Real-time filing alerts.

## License

Apache-2.0. Content and eval datasets: CC BY 4.0 where derivative of SEC filings.
