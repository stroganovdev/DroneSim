"""Add concrete/brick textures and instances; never overwrites assets or saves maps.
Run with UnrealEditor-Cmd -run=pythonscript -script=<this file> -AllowCommandletRendering -d3d12.
Add -SurfaceVerify for read-only verification in a fresh process.
"""
import unreal, json, os, hashlib
from pathlib import Path

L=unreal.MaterialEditingLibrary
E=unreal.EditorAssetLibrary
T=unreal.AssetToolsHelpers.get_asset_tools()
ROOT='/Game/Content/Common'
MASTER='/Game/DroneTest/Materials/Masters/MM_Backrooms'
ASSOC=unreal.MaterialParameterAssociation.LAYER_PARAMETER
SLOTS={'BCM':'BaseColor_Texture','R':'Roughness_Texture','N':'Normal_Texture'}
VERIFY='-SurfaceVerify' in unreal.SystemLibrary.get_command_line()
names=['Concrete','Brick']
paths=[ROOT+'/Textures/T_'+name+'_'+suffix for name in names for suffix in SLOTS]+[ROOT+'/MI/MI_'+name for name in names]
master=unreal.load_asset(MASTER)
assert master,MASTER
if not VERIFY:
 assert not any(E.does_asset_exist(p) for p in paths),'Destination exists; refusing overwrite'
 for name in names:
  textures={}
  for suffix in SLOTS:
   filename='E:/Drone_Sim/Textures/T_'+name+'_'+suffix+'.png'
   assert os.path.isfile(filename),filename
   task=unreal.AssetImportTask()
   task.set_editor_property('filename',filename)
   task.set_editor_property('destination_path',ROOT+'/Textures')
   task.set_editor_property('destination_name','T_'+name+'_'+suffix)
   task.set_editor_property('automated',True)
   task.set_editor_property('replace_existing',False)
   task.set_editor_property('save',False)
   T.import_asset_tasks([task])
   texture=unreal.load_asset(ROOT+'/Textures/T_'+name+'_'+suffix)
   assert texture,filename
   texture.set_editor_property('srgb',suffix=='BCM')
   compression={'BCM':unreal.TextureCompressionSettings.TC_DEFAULT,'R':unreal.TextureCompressionSettings.TC_MASKS,'N':unreal.TextureCompressionSettings.TC_NORMALMAP}[suffix]
   texture.set_editor_property('compression_settings',compression)
   texture.set_editor_property('virtual_texture_streaming',False)
   texture.set_editor_property('flip_green_channel',False)
   assert E.save_loaded_asset(texture,False)
   textures[suffix]=texture
  mi=T.create_asset('MI_'+name,ROOT+'/MI',unreal.MaterialInstanceConstant,unreal.MaterialInstanceConstantFactoryNew())
  assert mi
  L.set_material_instance_parent(mi,master)
  for suffix,param in SLOTS.items():
   L.set_material_instance_texture_parameter_value(mi,param,textures[suffix],ASSOC)
  L.update_material_instance(mi)
  assert E.save_loaded_asset(mi,False)

result={'mode':'verify' if VERIFY else 'import','success':False,'assets':[],'map_modified':False}
for name in names:
 mi=unreal.load_asset(ROOT+'/MI/MI_'+name)
 assert mi and mi.get_editor_property('parent')==master
 entry={'instance':mi.get_path_name(),'parent':master.get_path_name(),'textures':{}}
 for suffix,param in SLOTS.items():
  tex=unreal.load_asset(ROOT+'/Textures/T_'+name+'_'+suffix)
  assert tex and L.get_material_instance_texture_parameter_value(mi,param,ASSOC)==tex,(name,param)
  assert tex.get_editor_property('srgb')==(suffix=='BCM')
  expected={'BCM':unreal.TextureCompressionSettings.TC_DEFAULT,'R':unreal.TextureCompressionSettings.TC_MASKS,'N':unreal.TextureCompressionSettings.TC_NORMALMAP}[suffix]
  assert tex.get_editor_property('compression_settings')==expected
  assert not tex.get_editor_property('virtual_texture_streaming')
  assert not tex.get_editor_property('flip_green_channel')
  assert tex.blueprint_get_size_x()==2048 and tex.blueprint_get_size_y()==2048
  entry['textures'][param]={'path':tex.get_path_name(),'srgb':tex.get_editor_property('srgb'),'compression':str(expected),'size':[2048,2048]}
 errors=list(L.recompile_material(master));assert not errors,errors
 L.update_material_instance(mi)
 entry['compile_errors']=errors
 result['assets'].append(entry)
result['success']=True
dest=Path(unreal.Paths.project_saved_dir())/'SurfaceImport'
dest.mkdir(exist_ok=True)
(dest/('Verification.json' if VERIFY else 'Import.json')).write_text(json.dumps(result,indent=2))
unreal.log('CONCRETE_BRICK_SUCCESS '+json.dumps(result))
