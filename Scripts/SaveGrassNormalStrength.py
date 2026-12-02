import unreal,json
from pathlib import Path
L=unreal.MaterialEditingLibrary
m=unreal.load_asset('/Game/Content/Common/Landscape/M_Landscape_GrassDirt')
mi=unreal.load_asset('/Game/Content/Common/Landscape/MI_Landscape_GrassDirt')
errors=list(L.recompile_material(m));assert not errors
L.update_material_instance(mi)
value=L.get_material_instance_scalar_parameter_value(mi,'Grass_Normal_Strength')
assert abs(value-0.5)<0.001,value
assert unreal.EditorAssetLibrary.save_loaded_asset(m,False)
assert unreal.EditorAssetLibrary.save_loaded_asset(mi,False)
(Path(unreal.Paths.project_saved_dir())/'GrassNormalStrength.json').write_text(json.dumps({'success':True,'parameter':'Grass_Normal_Strength','value':value,'compile_errors':errors,'scope':'Grass normal input only, normalized lerp neutral tangent normal to original; zero neutral, one original. Dirt and paint unchanged.'},indent=2))
