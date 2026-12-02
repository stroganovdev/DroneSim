"""Create isolated two-layer landscape material; preserve shared mesh materials.
Run inside the active Editor with py <script>. Does not save maps or other dirty assets.
"""
import unreal,json
from pathlib import Path
L=unreal.MaterialEditingLibrary;E=unreal.EditorAssetLibrary;T=unreal.AssetToolsHelpers.get_asset_tools()
ROOT='/Game/Content/Common/Landscape'
assert not Path(unreal.Paths.project_content_dir()+'Content/Common/Landscape/M_Landscape_GrassDirt.uasset').exists(), 'Refuse overwrite saved master'
assert not E.does_asset_exist(ROOT+'/MI_Landscape_GrassDirt')
actors=[a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if isinstance(a,unreal.LandscapeProxy)]
assert len([a for a in actors if isinstance(a,unreal.Landscape)])==1
before=[{'path':a.get_path_name(),'material':str(a.get_editor_property('landscape_material'))} for a in actors]
m=unreal.load_asset(ROOT+'/M_Landscape_GrassDirt') if E.does_asset_exist(ROOT+'/M_Landscape_GrassDirt') else T.create_asset('M_Landscape_GrassDirt',ROOT,unreal.Material,unreal.MaterialFactoryNew());assert m
L.delete_all_material_expressions(m)
pos=L.create_material_expression(m,unreal.MaterialExpressionWorldPosition,-1100,-400)
mask=L.create_material_expression(m,unreal.MaterialExpressionComponentMask,-900,-400)
mask.set_editor_property('r',True);mask.set_editor_property('g',True);mask.set_editor_property('b',False);mask.set_editor_property('a',False)
assert L.connect_material_expressions(pos,'',mask,'')
scale=L.create_material_expression(m,unreal.MaterialExpressionScalarParameter,-900,-200)
scale.set_editor_property('parameter_name','Texture_Size_cm');scale.set_editor_property('default_value',200.0)
scale.set_editor_property('slider_min',50.0);scale.set_editor_property('slider_max',1000.0)
uv=L.create_material_expression(m,unreal.MaterialExpressionDivide,-650,-400)
assert L.connect_material_expressions(mask,'',uv,'A');assert L.connect_material_expressions(scale,'',uv,'B')
for row,(suffix,prop) in enumerate([('BCM',unreal.MaterialProperty.MP_BASE_COLOR),('N',unreal.MaterialProperty.MP_NORMAL),('R',unreal.MaterialProperty.MP_ROUGHNESS)]):
 blend=L.create_material_expression(m,unreal.MaterialExpressionLandscapeLayerBlend,250,row*420)
 inputs=[]
 for name in ['Grass','Dirt']:
  inp=unreal.LayerBlendInput();inp.set_editor_property('layer_name',name);inp.set_editor_property('blend_type',unreal.LandscapeLayerBlendType.LB_WEIGHT_BLEND);inp.set_editor_property('preview_weight',1.0 if name=='Grass' else 0.0);inputs.append(inp)
 blend.set_editor_property('layers',inputs)
 for col,name in enumerate(['Grass','Dirt']):
  tex=unreal.load_asset('/Game/Content/Common/Textures/T_'+name+'_'+suffix);assert tex
  sample=L.create_material_expression(m,unreal.MaterialExpressionTextureSampleParameter2D,-350,row*420+col*170)
  sample.set_editor_property('parameter_name',name+'_'+{'BCM':'BaseColor','N':'Normal','R':'Roughness'}[suffix])
  sample.set_editor_property('texture',tex)
  sample.set_editor_property('sampler_type',{'BCM':unreal.MaterialSamplerType.SAMPLERTYPE_COLOR,'N':unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL,'R':unreal.MaterialSamplerType.SAMPLERTYPE_MASKS}[suffix])
  sample.set_editor_property('sampler_source',unreal.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS)
  assert L.connect_material_expressions(uv,'',sample,'UVs')
  assert L.connect_material_expressions(sample,'R' if suffix=='R' else 'RGB',blend,'Layer '+name)
 assert L.connect_material_property(blend,'',prop)
errors=list(L.recompile_material(m));assert not errors,errors
mi=T.create_asset('MI_Landscape_GrassDirt',ROOT,unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew());assert mi
L.set_material_instance_parent(mi,m);L.update_material_instance(mi)
assert E.save_loaded_asset(m,False);assert E.save_loaded_asset(mi,False)
with unreal.ScopedEditorTransaction('Assign paintable Grass Dirt landscape material'):
 for actor in actors:actor.set_editor_property('landscape_material',mi)
root=next(a for a in actors if isinstance(a,unreal.Landscape))
unreal.get_editor_subsystem(unreal.EditorActorSubsystem).set_selected_level_actors([root])
result={'success':True,'before':before,'new_material':mi.get_path_name(),'master':m.get_path_name(),'compile_errors':errors,'target_layers':[str(x) for x in root.get_target_layer_names()],'actor_packages':[a.get_outermost().get_name() for a in actors],'maps_saved':False,'texture_size_cm':200}
p=Path(unreal.Paths.project_saved_dir())/'LandscapePaintSetup';p.mkdir(exist_ok=True);(p/'Setup.json').write_text(json.dumps(result,indent=2))
unreal.log('LANDSCAPE_PAINT_SETUP_SUCCESS '+json.dumps(result))


