# Compatibility and maintenance

The review engine in `scripts/keyword_review/` is bundled Python code, derived from the Keyword CMS source-review and field-validation services. It has no imports from `apps`, Django, a database driver or a third-party package. The initial extraction uses the review behavior from CMS commit `a7e6190` and subsequent guided-skill changes; the standalone engine is maintained and tested in this repository from this point forward.

## File boundaries

- Source-review JSON preserves the existing per-row review fields, including original values, editable keyword/list/parent/aliases, explicit decisions and source positions. CMS versions supporting the source-review screen can validate and reassess these files. Test the actual target CMS version before a real import.
- The master uses `Keyword,Keyword list,Parent,Aliases`. List memberships are optional under the CMS keyword-vocabulary profile.
- The delivery plan is a standalone review format, not a supported CMS import API or Injector taxonomy JSON. It describes cluster list recipes and suggested `leaf` or `leaf+ancestors` settings. Apply them through supported CMS controls or an authorized, verified integration.
- The helper suggests parent inclusion only when the complete ancestor chain is explicitly approved. This avoids using a recursive export rule to add an unapproved higher ancestor.
- The skill does not rewrite the CMS, Keyword Injector, ImageBrowserPro or their original repositories. It does not invent a published version or copy credentials into an export.

## Maintaining compatibility

When the CMS schema or validation rules change, compare the relevant behavior and update the compatibility tests deliberately. The bundled engine is not dynamically loaded from a neighboring checkout. Tests here prove local file behavior; verify actual CMS import, whole-library export and photographer selection separately.
