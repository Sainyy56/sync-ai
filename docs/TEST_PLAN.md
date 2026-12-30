# Verification plan

1. Preserve your existing project, token and data. Install requirements and restart Uvicorn. Hard refresh the browser.
2. In Connectors choose the Nimbus folder containing Policies, HR, SOPs, Archive, Edge_Cases and Restricted. Sync once. Confirm native Google Docs, OCR, Latin-1 and expected failed files; Restricted must not appear. Check the status of corrupt, password-protected, empty and unsupported images.
3. Run the 33-question baseline benchmark: `python scripts/evaluate.py`. Inspect exact replies for correctness, citations and any false refusals, especially intern earned leave (6), compliance facts, hotel G7/Tier 2 (6400), vendor terms (45 days), legitimate supplier delivery schedule and stock options refusal.
4. Repeat sync without changes. Expect unchanged indexed documents and no new embeddings for unchanged content. Failed files may be retried.
5. Follow the supplied Nimbus sync_changes instructions: replace refund PDF **using Manage versions**, rename the IT SOP, trash the leave policy. Sync; verify updated answer, renamed citation, removed leave evidence, and other unchanged documents. Restore the dataset if repeating baseline evaluation. The script is baseline-specific and no longer valid for those modified questions.
6. Test a query about both policy versions; check Archive-only selection and a current-only query. Verify Restricted questions refuse.
7. Workspace: check greetings, chat right/left alignment, independent conversation scrolling, fixed composer, dark and light mode, source dropdown spacing, history after reload, edit/regenerate/copy/export, verified source quote preview, folder and source filtering, and selected model. Stop should stop client waiting, not promise cancellation on Ollama.
8. Upload one small PDF and DOCX, re-upload unchanged, then sync Drive again. Local sources should remain. Verify exact content in preview.
9. Activity: compare actual counts, latency and history with documents and sync results. No synthetic statistics.
10. Before submission check git status and exclude data/, tokens, credentials, evaluation output containing private data and .venv. Write actual findings and unresolved limitations in PROGRESS.md.

Consider source correctness, refusal correctness, citation validity and latency separately. Record actual outcomes, not assumed pass percentages.
