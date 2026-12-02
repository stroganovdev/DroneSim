"""Add five three-map texture sets and genuine Material Layer Instances.
Run with -AllowCommandletRendering -d3d12 -ini:Engine:[ConsoleVariables]:Editor.AsyncTextureCompilation=0.
Use -SurfaceVerify for a fresh-process read-only asset/consumer verification.
Does not save maps, existing assets, or disposable consumer materials.
"""
import unreal, json
from pathlib import Path
L=unreal.MaterialEditingLibrary;E=unreal.EditorAssetLibrary;T=unreal.AssetToolsHelpers.get_asset_tools()
ROOT='/Game/Content/Common'
NAMES=['Dirt','Grass','Leak','Rock','Stain']
SLOTS={'BCM':'BaseColor_Texture','R':'Roughness_Texture','N':'Normal_Texture'}
LAYER='/Game/DroneTest/Materials/Layers/ML_Surface'
VERIFY='-SurfaceVerify' in unreal.SystemLibrary.get_command_line()
RESUME='-SurfaceResume' in unreal.SystemLibrary.get_command_line()
layer=unreal.load_asset(LAYER);template=unreal.load_asset(ROOT+'/MLI/ML_Surface_Inst')
master=unreal.load_asset('/Game/DroneTest/Materials/Masters/MM_Backrooms')
assert layer and template and master
expected=[ROOT+'/Textures/T_'+n+'_'+s for n in NAMES for s in SLOTS]+[ROOT+'/MLI/MLI_'+n for n in NAMES]
def compression(s):
 return {'BCM':unreal.TextureCompressionSettings.TC_DEFAULT,'R':unreal.TextureCompressionSettings.TC_MASKS,'N':unreal.TextureCompressionSettings.TC_NORMALMAP}[s]
if not VERIFY:
 existing=[p for p in expected if E.does_asset_exist(p)]
 assert not existing or (RESUME and existing==[ROOT+'/Textures/T_Dirt_BCM']),'Existing destination: refusing overwrite'
 for name in NAMES:
  values=[]
  for suffix,param in SLOTS.items():
   task=unreal.AssetImportTask()
   task.set_editor_property('filename','E:/Drone_Sim/Textures/T_'+name+'_'+suffix+'.png')
   task.set_editor_property('destination_path',ROOT+'/Textures')
   task.set_editor_property('destination_name','T_'+name+'_'+suffix)
   task.set_editor_property('automated',True);task.set_editor_property('replace_existing',False);task.set_editor_property('save',False)
   path=ROOT+'/Textures/T_'+name+'_'+suffix
   if not E.does_asset_exist(path):T.import_asset_tasks([task])
   tex=unreal.load_asset(ROOT+'/Textures/T_'+name+'_'+suffix);assert tex
   assert str(tex.get_editor_property('asset_import_data').extract_filenames()[0]).replace('\\','/').lower()==str(task.get_editor_property('filename')).lower()
   tex.set_editor_property('srgb',suffix=='BCM');tex.set_editor_property('compression_settings',compression(suffix))
   tex.set_editor_property('virtual_texture_streaming',False);tex.set_editor_property('flip_green_channel',False)
   # Preserve opacity channel for Leak/Stain despite target BCM suffix.
   if suffix=='BCM' and name in ['Leak','Stain']:tex.set_editor_property('compression_no_alpha',False)
   assert E.save_loaded_asset(tex,False)
   value=unreal.TextureParameterValue()
   info=unreal.MaterialParameterInfo()
   info.set_editor_property('name',param)
   info.set_editor_property('association',unreal.MaterialParameterAssociation.GLOBAL_PARAMETER)
   info.set_editor_property('index',-1)
   value.set_editor_property('parameter_info',info);value.set_editor_property('parameter_value',tex)
   # Function-instance overrides resolve by parameter name. Expression GUID is
   # protected in Python; leave it unset rather than inventing a mismatched ID.
   values.append(value)
  inst=T.duplicate_asset('MLI_'+name,ROOT+'/MLI',template);assert inst
  inst.set_editor_property('texture_parameter_values',values)
  L.update_material_function(inst)
  assert E.save_loaded_asset(inst,False)

report={'mode':'verify' if VERIFY else 'import','success':False,'materials':[],'maps_saved':False,'consumers_saved':False}
for name in NAMES:
 inst=unreal.load_asset(ROOT+'/MLI/MLI_'+name)
 assert isinstance(inst,unreal.MaterialFunctionMaterialLayerInstance)
 assert inst.get_editor_property('parent')==layer
 overrides={str(v.get_editor_property('parameter_info').get_editor_property('name')):v.get_editor_property('parameter_value') for v in inst.get_editor_property('texture_parameter_values')}
 entry={'name':name,'layer_instance':inst.get_path_name(),'parent':layer.get_path_name(),'textures':{}}
 for suffix,param in SLOTS.items():
  tex=unreal.load_asset(ROOT+'/Textures/T_'+name+'_'+suffix)
  assert overrides[param]==tex
  assert tex.get_editor_property('srgb')==(suffix=='BCM')
  assert tex.get_editor_property('compression_settings')==compression(suffix)
  assert not tex.get_editor_property('flip_green_channel')
  assert not tex.get_editor_property('virtual_texture_streaming')
  assert tex.blueprint_get_size_x()==2048 and tex.blueprint_get_size_y()==2048,(name,suffix,tex.blueprint_get_size_x(),tex.blueprint_get_size_y())
  if suffix=='BCM' and name in ['Leak','Stain']:assert not tex.get_editor_property('compression_no_alpha')
  entry['textures'][param]={'path':tex.get_path_name(),'size':[2048,2048],'srgb':tex.get_editor_property('srgb'),'compression':str(compression(suffix))}
 # Real consumer of the saved layer instance; only held in memory.
 consumer=T.duplicate_asset('M_'+name+'_LayerCheck','/Game/__SurfaceLayerVerification',master)
 node=next(e for e in L.get_material_expressions(consumer) if isinstance(e,unreal.MaterialExpressionMaterialAttributeLayers))
 stack=node.get_editor_property('default_layers');stack.set_editor_property('layers',[inst]);node.set_editor_property('default_layers',stack)
 errors=list(L.recompile_material(consumer));assert not errors,(name,errors)
 mi=T.create_asset('MI_'+name+'_LayerCheck','/Game/__SurfaceLayerVerification',unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
 L.set_material_instance_parent(mi,consumer);L.update_material_instance(mi)
 for suffix,param in SLOTS.items():
  actual=L.get_material_instance_texture_parameter_value(mi,param,unreal.MaterialParameterAssociation.LAYER_PARAMETER)
  assert actual==overrides[param],(name,param,str(actual),str(overrides[param]))
 entry['consumer_compile_errors']=errors;entry['consumer_inherited_texture_readback']=True
 report['materials'].append(entry)
report['success']=True
dest=Path(unreal.Paths.project_saved_dir())/'SurfaceLayerVariants';dest.mkdir(exist_ok=True)
(dest/('Verification.json' if VERIFY else 'Import.json')).write_text(json.dumps(report,indent=2))
unreal.log('SURFACE_LAYER_VARIANTS_SUCCESS '+json.dumps(report))
