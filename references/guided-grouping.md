# Guided grouping from a long keyword list

Use this workflow when someone brings unstructured keywords or asks for help deciding how photographers should browse them. The manager starts with their material, not prepared clusters or a taxonomy questionnaire.

## First inspect, then ask

Preserve every source occurrence and its position before classifying or deduplicating. A flat list has no implicit parent or list relationships. Commas inside a phrase are not separators unless the input actually uses CSV. Find obvious source-quality issues first; retain spelling, possible notes, duplicates and uncertain identities for review. Source headings, when present, are evidence rather than unquestionable truth.

Summarize what the input appears to contain in one sentence and show a few real terms. Use tentative language for inferred subjects. Then ask only the next question that changes the grouping. Do not make the user answer a full form up front, ask questions already answered in the conversation, or require terms such as pack, parent or taxonomy.

Use the host's interactive question tool when available. Offer a few short choices grounded in the source, with free text supported. A normal chat question works in Claude too. Wait for the answer before the dependent grouping work; continue independent source checks if useful. Never record a suggested or preselected answer as the manager's answer.

## Question sequence

Treat these as adaptive decision points, not a mandatory fixed questionnaire. Skip answered or irrelevant points, and revisit a previous answer if the manager changes it.

| Decision | Plain-language question | What the answer changes |
| --- | --- | --- |
| Photography purpose | What kinds of photos will your photographers use these keywords for? | Which subjects and workflows deserve attention. Offer relevant examples, such as campus life, athletics and events, only when supported by the input. |
| First browsing choice | When photographers open their keywords, what should they choose first? | Photographer-facing cluster proposals, such as Campus Life or Athletics, versus a single searchable library. If uncertain, show two small alternatives and let them choose. |
| List names and membership | Here is a small sample grouped this way. What would you rename or move? | Reusable lists. Show 8–15 actual source terms in a few understandable groups, with unresolved terms visibly ungrouped. Keep the example reviewable before expanding it. |
| Ambiguous meanings | In your list, does this name mean the department, the building, both, or something else? | Identity and naming decisions. Ask only when ambiguity matters, show original wording, and distinguish plausible meanings from known source facts. Batch at most a few related terms rather than asking about every keyword separately. |
| Real relationships | Should these departments appear under this unit, or simply in a Departments list? | Confirmed parent relationships, separate from browsing groups. Do not infer a college from an academic subject or a club from an activity name. |
| Photographer behavior | For this cluster, should every term be a choice, or should a particular keyword always be applied? | Optional versus required membership. Default proposals to optional. Discuss automatic application only after cluster purpose is understood; never make Buildings, Seasons or all sports automatically applied. |
| Review | Does this arrangement match how your photographers work? | Approval of the grouping proposal, not approval of exclusions, import, publication or distribution. Show remaining source issues explicitly. |

For a Syracuse-style list whose university marketing purpose is already known, do not ask that purpose again. The first unanswered question is usually what photographers should choose first. A brief confirmation can accompany the proposal without forcing another setup round.

## Expand only after feedback

Keep three separate decisions visible:

1. **Source meaning:** approved wording, identities, notes and exclusions. Original values stay intact.
2. **Reusable lists:** Buildings, Academic Departments, Varsity Sports, Seasons, Weather, or names the manager chooses.
3. **Photographer clusters:** approved combinations of those lists for a workflow. For example, a proposed Campus Life cluster could offer Buildings, Academic Departments, Seasons and Weather. This is a proposal until confirmed.

After the sample is accepted, propose memberships for the remaining terms in manageable batches. Keep uncertain terms under an explicit Ungrouped review bucket. The manager may approve leaving valid keywords there; do not invent memberships to make the list appear finished. Hard validation errors and unresolved identities still block master generation.

Reuse concepts and lists where meanings match, while preserving original source occurrences. If the manager says spreadsheet groups already represent clusters, retain those names and ask only about unresolved memberships or behavior. A grouping request does not authorize creating assignments in the CMS. Record cluster recipes separately from the keyword vocabulary. The current source-review JSON has one list per source row; keep extra-list membership proposals separately rather than duplicating source IDs or silently replacing an existing membership. Apply extra memberships through the CMS after an authorized draft import, or an explicitly reviewed supported import.

## Save decisions and return to source review

For a substantial interview, maintain a small `grouping-decisions.json` alongside the source review with:

- Each question, the manager's actual answer, and whether the decision is confirmed or still proposed.
- Source IDs for every proposed membership and unresolved term.
- Approved or proposed list names and cluster recipes, with required terms explicitly separated from optional choices.
- The parent-inclusion policy and explicitly approved child/parent relationships, separate from cluster required terms.
- Remaining questions, the next question to ask, and a source-approved flag that stays false until separately approved.

Do not fabricate answers, confidence scores, an approved flag or a completed interview. If the manager pauses, save the exact unanswered question and resume there. A demonstration must label simulated answers as simulated and must not transfer them into the manager's real decision record.

Return confirmed source edits and the primary list proposals to `source-review.json` using the existing schema. Validate the review with the shared source engine. Keep proposed memberships and recipes reviewable; a valid JSON file does not establish factual correctness. Obtain source approval before generating the master, then use the existing separate import, export and publish workflow in SKILL.md. The app does not currently import `grouping-decisions.json` or run this chat interview itself.

## Claude or Codex prompt

```text
Use the keyword-library-builder skill with my long keyword list. Inspect it first, then guide me through organizing it by asking one short question at a time. Reuse what I have already told you. Show a small sample using my actual words before grouping the whole list. Keep source corrections, reusable lists and photographer-facing clusters as separate decisions. Leave uncertain terms ungrouped and preserve all original values. Record my actual answers, stop at unanswered questions, and do not create a master, import or publish until I explicitly approve the relevant step.
```
