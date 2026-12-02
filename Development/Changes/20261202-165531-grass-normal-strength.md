# Adjust grass normal strength

ID: 20261202-165531-grass-normal-strength | Risk: normal | Status: verified

Add numeric grass normal strength and set 0.5.

## acceptance

- Grass_Normal_Strength editable in Landscape MI; zero flat, one original; default and override 0.5.
- Preserve Dirt normal, landscape paint and existing edits; save only master and MI.

## changes

- Added Grass_Normal_Strength 0..1, normalized neutral-to-Grass normal lerp before existing blend; set 0.5 and saved master and MI.
- UI observed Grass group with checked override Grass_Normal_Strength 0.5 and All Saved.

## decisions

- Normal isolated material parameter change; lerp neutral tangent normal to sampled grass normal then normalize before existing layer blend.

## files

- Scripts/AddGrassNormalStrength.py
- Scripts/SaveGrassNormalStrength.py
- Content/Content/Common/Landscape/M_Landscape_GrassDirt.uasset
- Content/Content/Common/Landscape/MI_Landscape_GrassDirt.uasset

## limitations

- No PIE or packaged rendering test; material compilation/API value and visible parameter UI checked.

## contentNotes

- Grass relief can now be reduced numerically in MI; 0 flat, 1 original.

## Checks and reviews

- [passed] compiler : Exit=0; build script: Scripts/BuildDroneSimTestEditor.ps1 (evidence: Saved/QualityHarness/20261202-165531-grass-normal-strength/20261202-165803-162/editor-build.log)
- [passed] editor-python-and-ui : Final four-file sourceHashes scope: no material compile errors, API value0.5, UI Grass_Normal_Strength override checked0.5, All Saved. No gameplay test. (evidence: Saved/GrassNormalStrength.json)
- [passed] author-self-review : Reviewed final scoped scripts: inserts lerp neutral(0,0,1) to Grass RGB then normalize only at Layer Grass normal input; Dirt and all other channels preserved. Saves master/MI only. Initial assertion on setter return failed before save; value verified and recovery saved, no duplicate graph insertion. (evidence: Saved/GrassNormalStrength.json)

Editable source: 20261202-165531-grass-normal-strength.json. Raw Saved evidence is local and not versioned.
