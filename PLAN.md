---
this_file: PLAN.md
---

# Plan

## Working constraints

Keep the library dependency-free. Import `fontgate`, `fontlab` and `PythonQt` lazily. Match fontTools pen semantics and use fontTools as a test oracle. Native pens take a layer or an element. Recognise native types by name and avoid probing or formatting objects. Retain the MIT and BSD-3 notices for ports. Do not copy FontLab C++ or Python implementation bodies.

Prioritise the next reproduced reader, writer or Scripts defect. Fix the affected Pens and Fly/App/Glyport paths together and run focused geometry and package checks. Fontport, Glyport and the App keep their path-editable Pens sources. Keep required delivery hooks, one native run at a time, owner recovery and the Issue 123 pause.

## Installer

- **Issue 271.** Confirm the independent installer review.
- **Installed cohort.** Verify the released installer on macOS and Windows: provider versions, false-marker sibling staging, Script and Extension installation and preservation of owner files across the consumer cohort.
- **Issue 254 (owner).** Run the App installer. After the owner restarts FontLab, confirm that the installed Pens satisfies the App floor of 1.0.0 and exports `FONTGATE_NODE_TYPES`.

## Native Pens and Scripts

- Compare both readers with native node data for every master layer and element of an owned multi-master font, including transforms and components. Write through both point pens into a new element and an existing element on each master. Compare read-back and the saved/reopened font.
- Check application Undo/Redo across several glyphs after notified writes, including geometry and timestamps on unrelated glyphs. Exercise first-contour publication and re-fetch failures and inspect partial writes before canonical adoption.
- **Issue 255.** Run the released Scripts, including New Stroke Demo, with matching installed Fly (at least 1.3) and Pens in the same interpreter. For the drawing demos, check geometry on each target master, one-step Undo/Redo and save/reopen. Check that Measurements prints bounds and signed area while preserving the layer.
- **Strokes.** After upstream fixes for fontlab/fl#8654 and fontlab/fl#8630, compare the expanded outline’s join live, after reopen and after Redo. Use application Undo until a fixed fontlab/fl#8665 passes an outline comparison for scripted Undo. Verify nib rotation through Copy/Paste Style by hand (fontlab/fl#8627).
- **Smart corners.** Smoke-test the getter and setter in the installed release, including read-back of both fields. Once fontlab/fl#8628 documents the contract, decide whether existing builders and other masters should change.

## Service-layer experiment and shutdown

- Refresh the exact experiment source, native provider, runtime and parent identities before admission. Obtain independent approval for the owned fixture and initial state. Check constructor/wrapper lifetime, flags5 A-to-B-to-C persistence, full-font preservation, dependencies, history/Undo/Redo, UI, SDK/fast-path behaviour and normal same-handle retirement. Qualify ordinary and canonical adoption separately. Retain all 2,151 registry rows, four 615-layer phase inventories and 15 extension categories. The working inventory has 616 layers.
- Specify and independently review the stock `getMaskLayer(True)` association, flags13 and original-body preservation. Measure the complete real-mask request through the unchanged encoder at both transaction and actual-client boundaries. Repeat on growth of literal source, data or owned paths. Preserve the 32,768-byte limit, refusal before dispatch above it, and existing source, artifact, input and approval checks.
- Complete the outstanding source contracts for notification/history, state-carrying dependencies, actual UI pixels and normal same-handle retirement. Revisit a native fast path only when the host exposes a layer- or element-bound pen. The existing `fgPen` binds to a glyph’s work shape.
- Refresh Proteus master and Fontlab/Proteus#12, then match the source, provider, runtime, parent and SDK/build revisions. After separate admission, compile, link and run the suite and shutdown harness. Verify the upstream destructor focus guard, package-close teardown and distinct direct-quit regression through normal retirement and exit code 0.
