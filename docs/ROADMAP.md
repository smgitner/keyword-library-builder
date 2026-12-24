# Roadmap

## Standalone package

- [x] Bundle the source-review and field-validation engine; remove the CMS checkout dependency.
- [x] Keep the guided manager interview, source ledger and explicit approval gates.
- [x] Support native flat text while preserving comma-containing phrases and source positions.
- [x] Prepare cluster recipes and explicit approved-parent export suggestions in a separate delivery plan.
- [x] Include README, documentation index, how-to instructions, ecosystem links and public examples.
- [x] Pass 14 dependency-free tests, including clean Python execution and an extracted ZIP. Verify the real Syracuse source separately: 480 original occurrences, 73 flagged occurrences, eight unapproved cluster proposals and no master before source approval.
- [x] Commit, push and verify https://github.com/smgitner/keyword-library-builder on main, including the README, ecosystem description and BPS Tools homepage link.
- [x] Register the standalone project in DevGlow with its dependency-free verification command.
- [x] Install the self-contained skill locally and build a shareable ZIP without CMS dependencies.

## Interoperability

- [ ] Verify the standalone output against the intended live CMS workspace with manager-approved data.
- [ ] Apply confirmed cluster and export settings through supported CMS controls and inspect a whole-vocabulary export.
- [ ] Verify actual Keyword Injector and relevant ImageBrowserPro/plugin behavior, including approved parent inclusion.
- [x] MediaBrowserPro reads the same published vocabulary for asset keywording (clusters, `leaf+ancestors` parents, policy), implemented and unit-tested on its `feature/keyword-injector-asset-keywording` branch.
- [ ] Verify MediaBrowserPro keywording against a live published CMS release in a deployed workspace.
- [ ] Exercise the guided interview in a fresh Claude session.
- [ ] Add a supported delivery-plan import integration if desired; the current CMS source-review screen does not import that plan automatically.
