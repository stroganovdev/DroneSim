import unreal,json
E=unreal.EditorAssetLibrary
r=[]
for name in ['Grass','Dirt']:
 a=unreal.load_asset('/Game/L_DroneTest_sharedassets/'+name+'_LayerInfo');assert a
 a.set_editor_property('blend_method',unreal.LandscapeTargetLayerBlendMethod.FINAL_WEIGHT_BLENDING)
 assert E.save_loaded_asset(a,False)
 r.append({'path':a.get_path_name(),'layer_name':str(a.get_editor_property('layer_name')),'blend_method':str(a.get_editor_property('blend_method'))})
from pathlib import Path
(Path(unreal.Paths.project_saved_dir())/'LandscapePaintSetup'/'LayerInfo.json').write_text(json.dumps(r,indent=2))
unreal.log('LANDSCAPE_LAYER_INFO_READY')
