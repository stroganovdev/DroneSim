# Convert five 2K surface variants and create material layers

ID: 20261126-071945-surface-layer-variants | Risk: normal | Status: verified

Convert selected Dirt, Grass, Leak, Rock, Stain 4K packed maps to 2048x2048 three-map variants; modest visual changes; export to E:/Drone_Sim/Textures; import and create Material Layer Instances.

## acceptance

- 15 PNGs exactly 2048x2048 with BC/R/N channels, DirectX normals, preserved BCA opacity in color alpha.
- Five additive MaterialFunctionMaterialLayerInstance assets with correctly bound textures; usable in existing layer stack.
- Visual variation affects palette/mottling/roughness; no claim that modified assets are independently licensed.
- Existing edits, map and FlightRecords unchanged; no overwrite or commit.

## changes

- Converted ten 4K packed source maps to fifteen 2K PNG maps; BC/R/N target names; source files retained.
- Applied imagegen-authored periodic macro variation to color and roughness with per-material palette changes; alpha retained and remapped for Leak/Stain.
- Imported fifteen Texture2D assets and created five genuine MaterialFunctionMaterialLayerInstance assets under Common/MLI; existing shared material assets not saved.
- Consumer test instantiates each saved layer in an in-memory copy of the master, recompiles, and verifies inherited texture bindings; consumers and maps not saved.

## decisions

- Normal risk: additive content using existing surface layer without modifying shared contracts.
- Use imagegen macro variation mask for albedo/roughness modulation, retain aligned microstructure; filter normals as vectors and renormalize after 4K to 2K resize.

## files

- Scripts/ConvertSurfaceLayerVariants.py
- Scripts/ImportSurfaceLayerVariants.py
- Scripts/TextureSources/SurfaceVariantMask.png
- Content/DroneTest/Materials/Layers/ML_Surface.uasset
- Content/DroneTest/Materials/Masters/MM_Backrooms.uasset
- Content/Content/Common/MLI/ML_Surface_Inst.uasset
- Content/Content/Common/Textures/T_Dirt_BCM.uasset
- Content/Content/Common/Textures/T_Dirt_R.uasset
- Content/Content/Common/Textures/T_Dirt_N.uasset
- Content/Content/Common/MLI/MLI_Dirt.uasset
- Content/Content/Common/Textures/T_Grass_BCM.uasset
- Content/Content/Common/Textures/T_Grass_R.uasset
- Content/Content/Common/Textures/T_Grass_N.uasset
- Content/Content/Common/MLI/MLI_Grass.uasset
- Content/Content/Common/Textures/T_Leak_BCM.uasset
- Content/Content/Common/Textures/T_Leak_R.uasset
- Content/Content/Common/Textures/T_Leak_N.uasset
- Content/Content/Common/MLI/MLI_Leak.uasset
- Content/Content/Common/Textures/T_Rock_BCM.uasset
- Content/Content/Common/Textures/T_Rock_R.uasset
- Content/Content/Common/Textures/T_Rock_N.uasset
- Content/Content/Common/MLI/MLI_Rock.uasset
- Content/Content/Common/Textures/T_Stain_BCM.uasset
- Content/Content/Common/Textures/T_Stain_R.uasset
- Content/Content/Common/Textures/T_Stain_N.uasset
- Content/Content/Common/MLI/MLI_Stain.uasset

## limitations

- Moderate visual variants retain recognizable source structure; modifications do not establish NDA/license compliance or independent authorship.
- Leak/Stain opacity is preserved in BCM alpha; ML_Surface does not automatically apply opacity as a blend mask. Use alpha in the material layer blend. No decal/translucent material created.
- Manual viewport/PIE appearance under map lighting not checked; native gameplay tests not run for additive content.
- Function overrides use verified parameter names; protected expression GUID unavailable in Python. Automatic parameter-rename migration not tested.
- Initial imports stopped on expression GUID API access; corrected script completed and fresh-process verification passed. Original and attempt logs retained in Saved/SurfaceLayerVariants.

## contentNotes

- Five surface layer variants are ready for the existing material layer stack: Dirt, Grass, Leak, Rock, Stain.
- Normals were decoded as vectors at 4K, filtered and renormalized at 2K; packed displacement was not mistaken for normal Z.
- Visual edits are variants of original assets, not a rights clearance or independently authored replacement.
- DroneSimulator by Baptiste Hutteau (Evols), https://github.com/Evols/DroneSimulator.

## Checks and reviews

- [passed] compiler : Exit=0; build script: Scripts/BuildDroneSimTestEditor.ps1 (evidence: Saved/QualityHarness/20261126-071945-surface-layer-variants/20261126-072801-147/editor-build.log)
- [passed] author-self-review : Reviewed two new scripts, generated mask, fifteen textures and five layer instances; existing tracked changes unchanged; shared material/template assets included in snapshot. (evidence: Saved/SurfaceLayerVariants/DiffReview.txt)
- [passed] pixel-vector-and-sha256 : Five 4096x4096 input pairs -> fifteen 2048x2048 PNGs; pixel roundtrip, normalized normals, source/output SHA256; generated macro modulation with per-material palette and roughness changes; BCA alpha retained/remapped. (evidence: Saved/SurfaceLayerVariants/Conversion.json)
- [passed] fresh-process-unreal-consumer : Fresh DX12 commandlet -SurfaceVerify with synchronous texture compilation; five genuine MaterialFunctionMaterialLayerInstance assets, fifteen 2K textures; per-layer in-memory master/MI consumer compile API no errors and inherited texture readback. Maps and consumers not saved; Verification.log success 0 errors. (evidence: Saved/SurfaceLayerVariants/Verification.json)

Editable source: 20261126-071945-surface-layer-variants.json. Raw Saved evidence is local and not versioned.
