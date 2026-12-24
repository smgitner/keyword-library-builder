# Keyword Library Builder

An AI skill that helps a manager turn existing keyword lists and spreadsheets into a reviewed master vocabulary, reusable keyword lists, and photographer-facing cluster plans for the **Browser Pro Studio ecosystem**.

Bring the material you already have: a long list, a category spreadsheet, several department files, or pasted spreadsheet cells. The assistant inspects it, asks one useful question at a time, and helps the manager decide what the keywords mean before preparing an import.

## How it fits the ecosystem

| Tool | Its role |
| --- | --- |
| [Browser Pro Studio](https://browserprostudio.com/) | The wider ecosystem for photography and visual-media workflows. |
| [BPS Tools](https://tools.browserprostudio.com/) and its [keyword-list tools](https://tools.browserprostudio.com/keyword-lists/) | The website entry point for preparing and working with keyword materials. This repository is a companion skill, not a replacement for that website. |
| [Keyword Injector CMS](https://browserprostudio.com/keyword-injector-cms/) | The manager's authority for the approved vocabulary, lists, clusters, draft review, and published releases. [Open the CMS](https://keywordinjector.browserprostudio.com/). |
| Keyword Injector | The photographer's keywording application. A photographer selects a cluster to find a relevant selection from the same approved master vocabulary. |
| [ImageBrowserPro](https://browserprostudio.com/imagebrowserpro/) | The photo workflow application in the ecosystem. Approved vocabulary can support its keyword/plugin workflow through the CMS's supported export and connection paths. See [ImageBrowserPro documentation](https://docs.imagebrowserpro.com/). |
| [MediaBrowserPro](https://mbp.thenewshouse.com/) | The web DAM in the ecosystem. A workspace administrator connects it to the CMS with a one-time code and syncs the published vocabulary; editors then keyword images from **Approved keywords · Keyword Injector** on the asset page. Clusters, approved parents and policy come from the CMS; MediaBrowserPro never authors terms. |

The goal is **one approved master library**, organized into clusters that make keyword selection easier. A cluster references reusable lists; the lists offer keywords. The skill prepares review material and settings for the CMS. It does not create a second authority or publish a feed independently.

```mermaid
flowchart LR
    A[Lists and spreadsheets] --> B[Guided source review]
    B --> C[Manager approves meanings and organization]
    C --> D[Keyword Injector CMS]
    D --> E[One approved master library]
    E --> F[Keyword Injector]
    E --> G[Supported ImageBrowserPro workflow]
    E --> H[MediaBrowserPro asset keywording]
```

## What the skill does

- Accepts the manager's existing material without requiring a premade taxonomy.
- Preserves original values and source positions while proposed changes remain separate.
- Asks one question at a time and uses answers already supplied.
- Shows a small grouping sample before expanding the proposal.
- Flags uncertain meanings, possible notes, duplicates, conflicting parents and overlong terms.
- Keeps source meaning, reusable lists and photographer cluster recipes as separate decisions.
- Prepares source-review files, smaller starter sheets and a master import only after source approval.
- Records approved parent behavior and cluster settings in a separate delivery plan.

Uncertain terms can remain Ungrouped. The assistant must not invent an answer or silently drop a difficult term to make the library look complete.

## Approved parent keywords

**Library** can describe a general kind of place. **Bird Library** identifies a specific building.

When the manager approves that relationship and parent inclusion, selecting **Bird Library** should apply **Bird Library** and **Library**. Selecting a cluster simply narrows the choices; it does not apply every keyword or add the cluster name to a photo.

The helper can propose the existing CMS `leaf+ancestors` export rule for approved complete parent chains. If part of the chain is unapproved, it records a pending rule instead of including an unapproved ancestor. Cluster-required keywords remain a separate setting and default to none.

## Start in Codex or Claude

Read [SKILL.md](SKILL.md), provide the source material, and use this prompt:

```text
Use the keyword-library-builder skill with my keyword list or spreadsheet.
Inspect it first, then ask me one short question at a time. Preserve my original
values and help me review keyword meanings, reusable lists and photographer
clusters. Reuse answers I have already supplied. Keep uncertain terms ungrouped.
Record approved parent relationships and whether parents should apply when a
child is chosen. Prepare a CMS-ready import and delivery plan only after the
relevant approvals. Do not import or publish anything without my authorization.
```

For Codex, this folder can be installed as `~/.codex/skills/keyword-library-builder/`. In Claude or another assistant, provide `SKILL.md` and the referenced guides, or point a file-capable client to this repository. Client-specific automatic skill installation varies; the Markdown workflow can also be followed directly. Actual execution in Claude is not claimed by this repository's Python tests.

## Run the standalone helper

Requires **Python 3.10 or later**, with no third-party packages, CMS checkout, network access, or credentials.

```sh
python3 scripts/prepare_library.py \
  examples/library/source.csv \
  examples/library/plan.json \
  outputs/library-review
```

For a long plain-text list:

```sh
python3 scripts/prepare_library.py \
  examples/flat/source.txt \
  examples/flat/plan.json \
  outputs/flat-review
```

Choose a new output directory for each run. The supplied examples start without source approval, so they produce review files rather than a master. The helper follows an explicit plan; an assistant or manager supplies the grouping decisions. It does not run an AI model itself.

## Outputs and CMS handoff

| Output | Purpose |
| --- | --- |
| `manager-review.md` | Readable lists, unresolved issues and next steps. |
| `source-ledger.csv` and `source-review.json` | Original values, proposed edits, decisions and source positions. |
| `issues.csv` | Entries still requiring review. |
| `lists/` and `units/` | Smaller starter sheets for review. |
| `master-import-proposed.csv` | Created only when source approval is explicit and validation passes. Columns: `Keyword,Keyword list,Parent,Aliases`. |
| `delivery-plan.json` | Cluster recipes and suggested parent-export settings for separate CMS review. |

The four-column CSV does **not** encode cluster recipes or export rules. Review and apply those settings in the CMS before publishing or exporting its whole vocabulary. The CMS does not currently import `delivery-plan.json` automatically. Neither preparation file is an Injector feed.

Source approval, draft import, applying cluster/export settings, downloading an application file, publishing a release, and verifying an actual photographer's app are separate steps.

## Test and package

```sh
python3 -m unittest discover -s tests -v
python3 scripts/package_skill.py dist/keyword-library-builder.zip
```

The tests run the helper in fresh Python processes with site-packages disabled, outside the repository, and from an extracted ZIP. They cover source conservation, approval gates, parent behavior, conflicts, Unicode limits, aliases and cluster references. They do not prove live CMS import or desktop application behavior.

The ZIP contains the skill, guides, bundled Python review engine, tests and examples. It excludes Git metadata and generated outputs.

## Documentation

- [Documentation index](docs/README.md)
- [How to use and share the skill](docs/HOWTO.md)
- [Compatibility and maintenance](docs/COMPATIBILITY.md)
- [Recorded product decisions](docs/DECISIONS.md)
- [Roadmap and verification status](docs/ROADMAP.md)
- [CSV and flat-list plan reference](references/mapping.md)
- [Guided grouping questions](references/guided-grouping.md)
