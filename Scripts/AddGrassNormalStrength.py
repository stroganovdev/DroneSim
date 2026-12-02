import unreal,json
from pathlib import Path
L=unreal.MaterialEditingLibrary
m=unreal.load_asset('/Game/Content/Common/Landscape/M_Landscape_GrassDirt')
mi=unreal.load_asset('/Game/Content/Common/Landscape/MI_Landscape_GrassDirt')
blend=L.get_material_property_input_node(m,unreal.MaterialProperty.MP_NORMAL)
inputs=L.get_inputs_for_material_expression(m,blend)
g=next(x for x in inputs if isinstance(x,unreal.MaterialExpressionTextureSampleParameter2D) and str(x.get_editor_property('parameter_name'))=='Grass_Normal')
with unreal.ScopedEditorTransaction('Add Grass Normal Strength'):
 p=L.create_material_expression(m,unreal.MaterialExpressionScalarParameter,-650,750)
 p.set_editor_property('parameter_name','Grass_Normal_Strength');p.set_editor_property('default_value',0.5)
 p.set_editor_property('group','Grass');p.set_editor_property('slider_min',0.0);p.set_editor_property('slider_max',1.0)
 flat=L.create_material_expression(m,unreal.MaterialExpressionConstant3Vector,-650,900)
 flat.set_editor_property('constant',unreal.LinearColor(0,0,1,1))
 lerp=L.create_material_expression(m,unreal.MaterialExpressionLinearInterpolate,-100,700)
 norm=L.create_material_expression(m,unreal.MaterialExpressionNormalize,70,700)
 assert L.connect_material_expressions(flat,'',lerp,'A')
 assert L.connect_material_expressions(g,'RGB',lerp,'B')
 assert L.connect_material_expressions(p,'',lerp,'Alpha')
 assert L.connect_material_expressions(lerp,'',norm,'')
 assert L.connect_material_expressions(norm,'',blend,'Layer Grass')
 errors=list(L.recompile_material(m));assert not errors,errors
 L.set_material_instance_scalar_parameter_value(mi,'Grass_Normal_Strength',0.5)
 L.update_material_instance(mi)
assert unreal.EditorAssetLibrary.save_loaded_asset(m,False)
assert unreal.EditorAssetLibrary.save_loaded_asset(mi,False)
value=L.get_material_instance_scalar_parameter_value(mi,'Grass_Normal_Strength');assert abs(value-0.5)<0.001
path=Path(unreal.Paths.project_saved_dir())/'GrassNormalStrength.json'
path.write_text(json.dumps({'success':True,'parameter':'Grass_Normal_Strength','value':value,'compile_errors':errors,'material':m.get_path_name(),'instance':mi.get_path_name(),'review':'Only Grass input of existing normal blend replaced; Dirt normal, BC, roughness and paint untouched. Neutral (0,0,1) lerp normalized. 0 neutral, 1 original.'},indent=2))
unreal.log('GRASS_NORMAL_STRENGTH_SUCCESS')

