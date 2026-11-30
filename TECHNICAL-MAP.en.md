[Deutsch](TECHNICAL-MAP.md) · [English](TECHNICAL-MAP.en.md) · [Русский](TECHNICAL-MAP.ru.md)

# Technical interfaces. Concrete work samples.

**I build and investigate the boundaries between systems.**

You can [replay text variants](#text-replay), [open an older vault file with sample data](#vault-compatibility) or [explore four GG24 events](#gg24-timeline). These three examples, added on 30 November 2026, join the twelve work samples from 20 October 2026. The map covers 7 selected public repositories.

Source review: 2026-11-30 · 7 / 15

- [Try it yourself](#try-it)
- [Interfaces & local applications](#interfaces)
- [Decisions & state](#state)
- [Security logic & counterexamples](#security)
- [Sources & data integrity](#data)
- [Graphics & numerical models](#models)
- [Builds & delivery](#delivery)

<a id="cross-references"></a>
## Recurring engineering patterns

**Validate inputs before admission**

[Separate an identifier from authorization](#reference-authority) · [Read the same source packets in Node and browser](#node-browser-packet)

**Preserve open outcomes visibly**

[Model decisions with open outcomes](#decision-model) · [Evaluate rule conflicts and replay results](#python-replay) · [Check security drafts for missing evidence edges](#security-report-model)

**Trace sources, build and output**

[Bind source revision and output files separately](#artifact-provenance) · [Check generated output before deployment](#pages-delivery)

**Represent time and observation limits**

[Bind animation to visibility and user preferences](#browser-motion) · [Measure image changes within a declared region](#pixel-comparison) · [Check a graphics model against a counterexample](#optics-counterexample)

<a id="try-it"></a>
## Try it yourself

<a id="text-replay"></a>
### SCARLET · Replay two versions of a text

**Text variant, parent state and JSON export**

JavaScript · JSON · Node.js

[Open SCARLET](https://juri-halveth.github.io/halveth-scarlet/?lang=en#raum), start with “Draft A” and derive “Draft B” as a variant. Replay the recorded steps and export the history as JSON.

**Review scope:** The core test reconstructs the text history and checks that a fresh export matches the original. The animated cells have their own model state.

**Source and counterexample**

- Implementation — [Juri-Halveth/halveth-scarlet/forschung/weltkeimwerk/core.js:150](https://github.com/Juri-Halveth/halveth-scarlet/blob/486ca23a741e76afcab8227f82a30857a8b78cd1/forschung/weltkeimwerk/core.js#L150-L158) · `486ca23`
- Counterexample — [Juri-Halveth/halveth-scarlet/tests/gstar-core.test.cjs:236](https://github.com/Juri-Halveth/halveth-scarlet/blob/486ca23a741e76afcab8227f82a30857a8b78cd1/tests/gstar-core.test.cjs#L236-L247) · `486ca23`

<a id="vault-compatibility"></a>
### Tresor · Open an entry from the older data format

**Encrypted file and current reader**

Python · pytest

Follow the [development setup](https://github.com/Juri-Halveth/halveth-tresor/blob/ecc5e344ed4da8ec66f48f91e08665da1035fd66/README.md#L55-L63), then run `python -m pytest tests/test_vault.py -k old_vault_without_focus` in the repository. The test writes an encrypted sample file containing one entry and opens it in a new session.

**Review scope:** The fixture reproduces the older format without a `focus` field. The test expects one loaded entry and an empty focus section.

**Source and counterexample**

- Implementation — [Juri-Halveth/halveth-tresor/src/tresor/vault.py:270](https://github.com/Juri-Halveth/halveth-tresor/blob/ecc5e344ed4da8ec66f48f91e08665da1035fd66/src/tresor/vault.py#L270-L285) · `ecc5e34`
- Counterexample — [Juri-Halveth/halveth-tresor/tests/test_vault.py:396](https://github.com/Juri-Halveth/halveth-tresor/blob/ecc5e344ed4da8ec66f48f91e08665da1035fd66/tests/test_vault.py#L396-L410) · `ecc5e34`

<a id="gg24-timeline"></a>
### KORRIDOT · Explore four GG24 events

**Timeline, event selection and public sources**

JavaScript · Node.js

[Open the GG24 timeline](https://juri-halveth.github.io/console-only/?spur=gg24). It lists an application, two reports and a transfer. Select “Zwischenbericht · Dezember 2025” to see its publication date, the date its figures refer to and a link to the original report.

**Review scope:** The Node test checks the four stored event dates, their order and selected report and transaction fields. The browser loads the published data file.

**Source and counterexample**

- Implementation — [Juri-Halveth/console-only/docs/preview.js:2075](https://github.com/Juri-Halveth/console-only/blob/88ba432fbad5149d9e82584b3ece30e1ca8222a2/docs/preview.js#L2075-L2089) · `88ba432`
- Counterexample — [Juri-Halveth/console-only/tests/gg24-funding.test.mjs:4](https://github.com/Juri-Halveth/console-only/blob/88ba432fbad5149d9e82584b3ece30e1ca8222a2/tests/gg24-funding.test.mjs#L4-L12) · `88ba432`

<a id="interfaces"></a>
## Interfaces & local applications

<a id="browser-motion"></a>
### Bind animation to visibility and user preferences

**Rendering, animation time and browser events**

JavaScript · Canvas 2D · Browser lifecycle

The portfolio artwork pauses offscreen and respects reduced motion. Tests simulate visibility changes and long interruptions.

**Review scope:** Browser adapter with simulated canvas and events; motion calculations are separately inspectable.

**Source and counterexample**

- Implementation — [Juri-Halveth/Juri-Halveth.github.io/landing-motion.js:1](https://github.com/Juri-Halveth/Juri-Halveth.github.io/blob/945eef06bf0a03822e7db589d31ef3dbb902cc69/landing-motion.js#L1-L47) · `945eef0`
- Counterexample — [Juri-Halveth/Juri-Halveth.github.io/tests/landing-motion.test.cjs:23](https://github.com/Juri-Halveth/Juri-Halveth.github.io/blob/945eef06bf0a03822e7db589d31ef3dbb902cc69/tests/landing-motion.test.cjs#L23-L35) · `945eef0`

<a id="desktop-backup"></a>
### From a desktop dialog to a local backup

**Web interface, Python API and filesystem**

Python · pywebview · Windows

Tresor exports the encrypted vault file to a selected location. The regression covers a rejected file filter, the fallback dialog and user cancellation.

**Review scope:** Native dialogs are mocked in the test. This sample covers the UI/Python boundary; cryptography has its own assessment scope.

**Source and counterexample**

- Implementation — [Juri-Halveth/halveth-tresor/src/tresor/app.py:223](https://github.com/Juri-Halveth/halveth-tresor/blob/66da64abfc58cd8cce05f935197aa51e31e232f2/src/tresor/app.py#L223-L256) · `66da64a`
- Counterexample — [Juri-Halveth/halveth-tresor/tests/test_app_backup.py:61](https://github.com/Juri-Halveth/halveth-tresor/blob/66da64abfc58cd8cce05f935197aa51e31e232f2/tests/test_app_backup.py#L61-L80) · `66da64a`

<a id="state"></a>
## Decisions & state

<a id="decision-model"></a>
### Model decisions with open outcomes

**Entered options, weights and result view**

JavaScript · Web Crypto · Deterministic ranking

The decision model compares fully specified options. Missing values remain open; equal votes produce a tie. Tests cover both cases.

**Review scope:** One shared local algorithm with declared profile weights.

**Source and counterexample**

- Implementation — [Juri-Halveth/fortuna/docs/collective.mjs:52](https://github.com/Juri-Halveth/fortuna/blob/438f6ba7557924aa011cc0d4f26d4acb4bc4d77d/docs/collective.mjs#L52-L71) · `438f6ba`
- Counterexample — [Juri-Halveth/fortuna/docs/collective.test.mjs:29](https://github.com/Juri-Halveth/fortuna/blob/438f6ba7557924aa011cc0d4f26d4acb4bc4d77d/docs/collective.test.mjs#L29-L39) · `438f6ba`

<a id="python-replay"></a>
### Evaluate rule conflicts and replay results

**Declared rules, evaluation and replay receipt**

Python · JSON · Three-valued logic

The rule model preserves unknown values and conflicting rules. A receipt binds input, model source and output; replay detects changed results.

**Review scope:** Deterministic offline model for declared inputs and priorities.

**Source and counterexample**

- Implementation — [Juri-Halveth/halveth-forschungslabor/branches/normenwerk-rule-universe/normenkern.py:125](https://github.com/Juri-Halveth/halveth-forschungslabor/blob/c6008ab5f8847921dc140d973b9a526750a89933/branches/normenwerk-rule-universe/normenkern.py#L125-L168) · `c6008ab`
- Counterexample — [Juri-Halveth/halveth-forschungslabor/branches/normenwerk-rule-universe/test_normenkern.py:57](https://github.com/Juri-Halveth/halveth-forschungslabor/blob/c6008ab5f8847921dc140d973b9a526750a89933/branches/normenwerk-rule-universe/test_normenkern.py#L57-L62) · `c6008ab`

<a id="security"></a>
## Security logic & counterexamples

<a id="reference-authority"></a>
### Separate an identifier from authorization

**Request data and separately bound authentication context**

JavaScript · Canonical JSON · Authorization model

The local reference verifier checks the principal, registry digest and current reference state. A principal written into a request is insufficient. Failure responses share one limited status.

**Review scope:** Synthetic security contract. A trusted authentication adapter is an external prerequisite.

**Source and counterexample**

- Implementation — [Juri-Halveth/halveth-forschungslabor/branches/document-issue-reference-verifier/src/reference-verifier.mjs:179](https://github.com/Juri-Halveth/halveth-forschungslabor/blob/c6008ab5f8847921dc140d973b9a526750a89933/branches/document-issue-reference-verifier/src/reference-verifier.mjs#L179-L206) · `c6008ab`
- Counterexample — [Juri-Halveth/halveth-forschungslabor/branches/document-issue-reference-verifier/test/reference-verifier.test.mjs:83](https://github.com/Juri-Halveth/halveth-forschungslabor/blob/c6008ab5f8847921dc140d973b9a526750a89933/branches/document-issue-reference-verifier/test/reference-verifier.test.mjs#L83-L89) · `c6008ab`

<a id="security-report-model"></a>
### Check security drafts for missing evidence edges

**Declared observation, impact and report structure**

JavaScript · Closed input schema · Negative controls

The teaching model flags placeholders, missing actor/product bindings and proposed severity above the declared evidence tier. Counterexamples cover these transitions.

**Review scope:** Structural checks on synthetic reports; real findings remain bound to their case evidence.

**Source and counterexample**

- Implementation — [Juri-Halveth/halveth-forschungslabor/branches/security-impact-learning/submission-review.mjs:1](https://github.com/Juri-Halveth/halveth-forschungslabor/blob/c6008ab5f8847921dc140d973b9a526750a89933/branches/security-impact-learning/submission-review.mjs#L1-L17) · `c6008ab`
- Counterexample — [Juri-Halveth/halveth-forschungslabor/branches/security-impact-learning/submission-review.test.mjs:1](https://github.com/Juri-Halveth/halveth-forschungslabor/blob/c6008ab5f8847921dc140d973b9a526750a89933/branches/security-impact-learning/submission-review.test.mjs#L1-L11) · `c6008ab`

<a id="data"></a>
## Sources & data integrity

<a id="node-browser-packet"></a>
### Read the same source packets in Node and browser

**Source bytes, transport packet and two data consumers**

Node.js · Browser Web Crypto · SHA-256 · Base64

A packet binds source revision, byte count and SHA-256. A differential test covers matching Node/browser interpretation and rejection of changed boundaries and bytes.

**Review scope:** Data integrity and bound interpretation within the implemented packet format.

**Source and counterexample**

- Implementation — [Juri-Halveth/halveth-forschungslabor/scripts/packet.mjs:1](https://github.com/Juri-Halveth/halveth-forschungslabor/blob/c6008ab5f8847921dc140d973b9a526750a89933/scripts/packet.mjs#L1-L25) · `c6008ab`
- Counterexample — [Juri-Halveth/halveth-forschungslabor/scripts/source-packet-browser.test.mjs:1](https://github.com/Juri-Halveth/halveth-forschungslabor/blob/c6008ab5f8847921dc140d973b9a526750a89933/scripts/source-packet-browser.test.mjs#L1-L20) · `c6008ab`

<a id="artifact-provenance"></a>
### Bind source revision and output files separately

**Git working tree, website build and artifact bytes**

Node.js · Git · SHA-256 · Filesystem

The build check digests sorted paths and exact output bytes. The test detects changed and additional output files and a dirty source tree.

**Review scope:** Integrity checks for a bound website artifact and its source revision.

**Source and counterexample**

- Implementation — [Juri-Halveth/halveth-scarlet/tools/artifact_tree.mjs:1](https://github.com/Juri-Halveth/halveth-scarlet/blob/b768ca093d9bd68b1453a8ccc5b6d02ecaa1eb07/tools/artifact_tree.mjs#L1-L33) · `b768ca0`
- Counterexample — [Juri-Halveth/halveth-scarlet/tests/source-state.test.mjs:11](https://github.com/Juri-Halveth/halveth-scarlet/blob/b768ca093d9bd68b1453a8ccc5b6d02ecaa1eb07/tests/source-state.test.mjs#L11-L55) · `b768ca0`

<a id="models"></a>
## Graphics & numerical models

<a id="optics-counterexample"></a>
### Check a graphics model against a counterexample

**Geometric model, numerical prediction and comparison**

JavaScript · Ray geometry · Numerical tests

The optics lab calculates refracted rays and focus. A separate test shows extrapolation helping straight motion but worsening the result after an unseen reversal.

**Review scope:** Geometric teaching model with synthetic rays and motion traces.

**Source and counterexample**

- Implementation — [Juri-Halveth/halveth-forschungslabor/branches/eye-optics-and-prediction/model.mjs:1](https://github.com/Juri-Halveth/halveth-forschungslabor/blob/c6008ab5f8847921dc140d973b9a526750a89933/branches/eye-optics-and-prediction/model.mjs#L1-L33) · `c6008ab`
- Counterexample — [Juri-Halveth/halveth-forschungslabor/branches/eye-optics-and-prediction/model.test.mjs:24](https://github.com/Juri-Halveth/halveth-forschungslabor/blob/c6008ab5f8847921dc140d973b9a526750a89933/branches/eye-optics-and-prediction/model.test.mjs#L24-L31) · `c6008ab`

<a id="pixel-comparison"></a>
### Measure image changes within a declared region

**Supplied RGBA frames and bounded change detection**

JavaScript · RGBA arrays · Sampling

The comparator counts changed pixels within a region and threshold. It explicitly reports gaps between the supplied sample times.

**Review scope:** Pure offline comparison of synthetic arrays; acquisition and capture are separate interfaces.

**Source and counterexample**

- Implementation — [Juri-Halveth/halveth-forschungslabor/branches/pixel-region-change-observer/src/observer.js:130](https://github.com/Juri-Halveth/halveth-forschungslabor/blob/c6008ab5f8847921dc140d973b9a526750a89933/branches/pixel-region-change-observer/src/observer.js#L130-L192) · `c6008ab`
- Counterexample — [Juri-Halveth/halveth-forschungslabor/branches/pixel-region-change-observer/test/observer.test.js:44](https://github.com/Juri-Halveth/halveth-forschungslabor/blob/c6008ab5f8847921dc140d973b9a526750a89933/branches/pixel-region-change-observer/test/observer.test.js#L44-L54) · `c6008ab`

<a id="delivery"></a>
## Builds & delivery

<a id="pages-delivery"></a>
### Check generated output before deployment

**Project catalog, static build, CI and Pages**

GitHub Actions · Node.js · GitHub Pages

The portfolio pipeline builds from the catalog, requires matching committed output, runs tests and publishes main through a separate deploy job.

**Review scope:** A specific static publication path; CI and deployment have separate outcomes.

**Source and counterexample**

- Pipeline — [Juri-Halveth/Juri-Halveth.github.io/.github/workflows/pages.yml:17](https://github.com/Juri-Halveth/Juri-Halveth.github.io/blob/945eef06bf0a03822e7db589d31ef3dbb902cc69/.github/workflows/pages.yml#L17-L54) · `945eef0`
- Implementation — [Juri-Halveth/Juri-Halveth.github.io/tools/build-portfolio.cjs:13](https://github.com/Juri-Halveth/Juri-Halveth.github.io/blob/945eef06bf0a03822e7db589d31ef3dbb902cc69/tools/build-portfolio.cjs#L13-L33) · `945eef0`
- Counterexample — [Juri-Halveth/Juri-Halveth.github.io/tests/portfolio.test.cjs:9](https://github.com/Juri-Halveth/Juri-Halveth.github.io/blob/945eef06bf0a03822e7db589d31ef3dbb902cc69/tests/portfolio.test.cjs#L9-L24) · `945eef0`

<a id="gradle-windows"></a>
### Verify Windows tools in a Java build

**java-tron fork, Gradle metadata and compiler artifacts**

Java ecosystem · Gradle · Protobuf · gRPC

The contribution adds SHA-256 entries for Windows protoc and protoc-gen-grpc-java. The linked diff shows its exact scope.

**Review scope:** A build-metadata contribution within inherited java-tron sources. The blockchain implementation remains attributed to upstream.

**Source and counterexample**

- Implementation — [Juri-Halveth/halveth-tron-security-lab/gradle/verification-metadata.xml:856](https://github.com/Juri-Halveth/halveth-tron-security-lab/blob/d25e104e6b887bc4d782185a96ecf3c4eb782d8c/gradle/verification-metadata.xml#L856-L858) · `d25e104`
- Implementation — [Juri-Halveth/halveth-tron-security-lab/gradle/verification-metadata.xml:1253](https://github.com/Juri-Halveth/halveth-tron-security-lab/blob/d25e104e6b887bc4d782185a96ecf3c4eb782d8c/gradle/verification-metadata.xml#L1253-L1255) · `d25e104`
- [Contribution commit](https://github.com/Juri-Halveth/halveth-tron-security-lab/commit/0472a5b9551ac838a2feecee2de1b1fac3f3fba9)

---

This map indexes published work by interface and describes its visible implementation scope, not formal qualifications. Connections are engineering cross-references, not a claim of one shared product runtime.

Project lead and curation: Juri / HALVETH. AI-assisted development. Linked sources retain their attribution and licences. Each sample is bound to a specific revision.

[Project overview](https://juri-halveth.github.io/en/) · [JSON](data/technical-map.json)
