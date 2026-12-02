"""Verify live Landscape paint setup and save only its actor packages."""
import unreal,json
from pathlib import Path
actors=[a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors() if isinstance(a,unreal.LandscapeProxy)]
root=next(a for a in actors if isinstance(a,unreal.Landscape))
mi=unreal.load_asset('/Game/Content/Common/Landscape/MI_Landscape_GrassDirt')
assert len(actors)==17
assert all(a.get_editor_property('landscape_material')==mi for a in actors)
names=[str(n) for n in root.get_target_layer_names()]
assert set(names)=={'Grass','Dirt'},names
infos=[]
for name in ['Grass','Dirt']:
 a=unreal.load_asset('/Game/L_DroneTest_sharedassets/'+name+'_LayerInfo')
 assert a and str(a.get_editor_property('layer_name'))==name
 assert a.get_editor_property('blend_method')==unreal.LandscapeTargetLayerBlendMethod.FINAL_WEIGHT_BLENDING
 infos.append(a.get_path_name())
packages=list({a.get_outermost() for a in actors})
assert unreal.EditorLoadingAndSavingUtils.save_packages(packages,True)
result={'success':True,'actors':len(actors),'target_layers':names,'layer_infos':infos,'material':mi.get_path_name(),'saved_packages':[p.get_name() for p in packages],'manual_editor_observation':'Grass base across terrain; one continuous tan Dirt strip with soft edges left of white test blocks. Dirt selected in Landscape Paint; strength 0.3, size 600, falloff 0.5.','scope':'Active L_DroneTest Editor content verification, no PIE or flight simulation test.'}
p=Path(unreal.Paths.project_saved_dir())/'LandscapePaintSetup'/'Verification.json'
p.write_text(json.dumps(result,indent=2))
unreal.log('LANDSCAPE_PAINT_VERIFIED_AND_SAVED')
