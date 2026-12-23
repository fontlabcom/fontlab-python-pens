---
this_file: TODO.md
---

- [ ] After approval, test macOS and Windows installs, provider versions, false-marker sibling staging, Scripts, Extensions and preservation of user files.
- [ ] Issue 254 (owner) — Run the App installer, restart FontLab and check Pens ≥1.0.0 and the `FONTGATE_NODE_TYPES` export.
- [ ] Compare both readers against native data for every master and element, including transforms and components.
- [ ] Use both point pens to create and append to elements on every master. Compare geometry immediately and after reopening.
- [ ] Check Undo and Redo after notified writes across glyphs. Check unrelated glyphs for changed geometry or timestamps.
- [ ] Check first-contour publication and partial writes after failed re-fetches before canonical adoption.
- [ ] Issue 255 — After D43 recovery and approval, run all 12 released Scripts with installed Fly and Pens. Check geometry, Undo, Redo, reopening and read-only Measurements output.
- [ ] After fontlab/fl#8654 and fontlab/fl#8630 fixes, compare expanded joins live, after reopening and after Redo.
- [ ] After the fontlab/fl#8665 fix, check that scripted Undo restores outlines.
- [ ] Check nib rotation with Copy/Paste Style by hand (fontlab/fl#8627).
- [ ] Test smart-corner defaults in an installed release with the v1.0.14 API.
- [ ] Once fontlab/fl#8628 clarifies the contract, decide whether defaults should affect existing builders or other masters.
- [ ] After approval, test service layers on the matching native build and fixture. Check lifetime, flags5 persistence, preservation, dependencies, history, UI and retirement. Verify ordinary and canonical adoption separately.
- [ ] Review real-mask association, flags13 and original bodies. Measure the full request at both the transaction and client boundaries.
- [ ] Finish source checks for history, dependencies, UI and retirement. Recheck the fast path when a native pen can bind to a layer or element.
- [ ] After separate approval, test Proteus master and Fontlab/Proteus#12 on matching source, provider and SDK builds. Check package close, direct quit and exit code 0.
