# Import concrete and brick surface instances

ID: 20261122-080138-concrete-brick-materials | Risk: normal | Status: verified

Convert concrete and brick BCM/NDpR sources to separate BCM/R/N PNGs in E:/Drone_Sim/Textures, import into Unreal, create usable instances of existing master.

## acceptance

- Six 2048x2048 PNGs; exact BaseColor RGB and Roughness A extraction; reconstructed DirectX normals.
- Six imported texture assets with correct sRGB/compression and two Material Instances using existing master and layer parameters.
- Existing map edits and FlightRecords preserved; no map assignments or changes to shared materials.

## changes

- Converted concrete and brick to six 2048x2048 PNGs in E:/Drone_Sim/Textures; exact BaseColor/Roughness channel checks and DirectX normal reconstruction.
- Imported six textures with explicit color space/compression; created MI_Concrete and MI_Brick on existing MM_Backrooms with LayerParameter index 0.
- Added reproducible additive conversion/import scripts; no maps or shared materials saved.

## decisions

- Normal risk: isolated additive content; no changes to shared master, input, physics or packaging.
- BCM target means RGB BaseColor only. Source alpha mask and displacement not used by three-map material; originals preserved.

## files

- Scripts/ImportConcreteBrickMaterials.py
- Scripts/ConvertConcreteBrickTextures.py
- Content/DroneTest/Materials/Masters/MM_Backrooms.uasset
- Content/DroneTest/Materials/Layers/ML_Surface.uasset
- Content/Content/Common/Textures/T_Concrete_BCM.uasset
- Content/Content/Common/Textures/T_Concrete_R.uasset
- Content/Content/Common/Textures/T_Concrete_N.uasset
- Content/Content/Common/MI/MI_Concrete.uasset
- Content/Content/Common/Textures/T_Brick_BCM.uasset
- Content/Content/Common/Textures/T_Brick_R.uasset
- Content/Content/Common/Textures/T_Brick_N.uasset
- Content/Content/Common/MI/MI_Brick.uasset

## limitations

- No manual viewport/PIE appearance check under map lighting; follow up by applying instances to intended meshes and checking scale. Native gameplay tests not run for additive surface content.
- Three-map target omits source mask and displacement; original source files retained.
- First asynchronous resource-size verification failed; synchronous fresh-process check passed. Initial pwsh harness exit-code mismatch resolved by documented Windows PowerShell invocation; compiler itself succeeded.

## contentNotes

- Concrete and old gray brick surfaces are available as ready-to-use instances alongside asphalt.
- NDpR blue channel is displacement; reconstructed normal Z from RG instead of treating packed RGB as normal.
- DroneSimulator attribution: Baptiste Hutteau (Evols), https://github.com/Evols/DroneSimulator.

## Checks and reviews

- [passed] compiler : Exit=0; build script: Scripts/BuildDroneSimTestEditor.ps1 (evidence: Saved/QualityHarness/20261122-080138-concrete-brick-materials/20261122-080956-409/editor-build.log)
- [passed] author-self-review : Reviewed additive scripts and eight new assets; existing 65 deleted actors unchanged; shared material hashes unchanged from snapshot. (evidence: Saved/SurfaceImport/DiffReview.txt)
- [passed] pixel-comparison : Both 2048x2048 pairs: exact RGB/A extraction, PNG pixel roundtrip, DirectX Z reconstruction; XY outside unit disk=0; previews inspected. (evidence: Saved/SurfaceImport/Conversion.json)
- [passed] fresh-process-unreal-readback : Fresh DX12 Unreal commandlet with Editor.AsyncTextureCompilation=0 checked six saved texture sizes, compression, sRGB, normal orientation, two instance parents/LayerParameter bindings; master recompile no errors. Saved/SurfaceVerificationSync.log exit 0. (evidence: Saved/SurfaceImport/Verification.json)

Editable source: 20261122-080138-concrete-brick-materials.json. Raw Saved evidence is local and not versioned.
