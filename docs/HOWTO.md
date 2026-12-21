# How to use and share Keyword Library Builder

## Start with existing material

Give the assistant your original lists or spreadsheet and this repository's `SKILL.md`. The assistant inspects the source, asks only unanswered questions and shows a small grouping proposal. Keep every original source occurrence visible. Confirm ambiguous meanings and actual relationships before approving a master.

The Python helper reads category CSVs and plain one-keyword-per-line files. For Excel workbooks, use an assistant with a spreadsheet reader to inspect the workbook or export the relevant sheets as CSV. The helper does not read XLSX itself.

## Prepare and review

1. Copy an example plan and set its encoding and source mappings, or use `layout: "flat"` for a plain list. A flat list starts in Ungrouped.
2. Run `python3 scripts/prepare_library.py SOURCE PLAN NEW_OUTPUT_DIRECTORY`.
3. Read `manager-review.md` and review the original and proposed values in `source-review.json` or the ledger.
4. Put deliberate edits in the plan's `decisions`, keyed by source record and column. Confirm or exclude an entry explicitly; never mark the whole source approved merely to suppress an error.
5. Record parent-inclusion policy, exact approved child/parent pairs and cluster recipes separately. Approval of the general policy does not approve every relationship.
6. After manager approval, set the plan's `approved` boolean to true and rerun into a new directory. Unresolved errors or unreviewed warnings block the master.
7. Preview the master CSV in the intended CMS workspace. Separately review and apply cluster recipes and export rules from the delivery plan. The preparation files do not publish or modify the CMS.

For example, this plan fragment records the approved Library relationship:

```json
{
  "include_approved_parents": true,
  "approved_relationships": [{"child": "Bird Library", "parent": "Library"}]
}
```

The retained source must contain that same parent relationship. Source approval and cluster recipe approval remain separate.

## Share through GitHub

Share the repository URL for the README and source. GitHub's repository ZIP download includes the tracked files. A focused installable skill archive can also be built locally:

```sh
python3 scripts/package_skill.py dist/keyword-library-builder.zip
```

Extract the ZIP and point the assistant to the enclosed `SKILL.md`. Run the enclosed tests if using the helper scripts. No CMS source, database or credentials are needed to prepare review artifacts.

Actual CMS or photographer-app operations still require authorized access to those applications. Installing the skill does not enroll an Injector or grant workspace access.
