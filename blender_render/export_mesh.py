import bpy
import os
import sys
sys.path.append('/data/yiming/water-surface/blender')
from blender_utils import set_levels

# 设置导出时mesh细分次数
# levels_dict = {
#     "Canvas": 2,
#     "surface_sub2": 2,
#     "surface_sub4_norm": 0
# }
outdir = 'mesh'
os.makedirs(outdir, exist_ok=True)
obj_name = "Canvas" # 导出的物体 
frame_list = range(360, 361)
subdivision_levels = 2

target_obj = bpy.data.objects[obj_name]
for obj in bpy.data.objects:
    if obj != target_obj:
        obj.hide_render = True

#bpy.context.scene.view_layers['ViewLayer'].layer_collection.children['WaterSurfaceSim'].hide_viewport = False
bpy.ops.object.select_all(action='DESELECT')
bpy.data.objects[obj_name].select_set(True)
print(f'{obj_name} subdivision level: {bpy.data.objects[obj_name].modifiers["Subdivision"].levels}')
bpy.data.objects[obj_name].modifiers["Subdivision"].levels = subdivision_levels # mesh细分次数

for i, frame_i in enumerate(frame_list):
    bpy.context.scene.frame_set(frame_i)
    fname = os.path.join(outdir, f"{i:0>4d}.ply")
    print(fname)
    bpy.ops.wm.ply_export(filepath=fname, global_scale=1, export_selected_objects=True, export_normals=True)