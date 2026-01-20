import bpy
import json
import math
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
from mathutils import Matrix, Vector, Euler

import sys
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)
sys.path.append('/data/yiming/water-surface/blender')
from cameras import *


# === 函数 ===
def set_water_hidden(hidden=False, water_name="Canvas"):
    obj = bpy.data.objects.get(water_name)
    if obj:
        obj.hide_render = hidden
    else:
        print(f"未找到物体：{water_name}")

def create_camera(location, rotation_euler, lens=50., sensor_width=36., name="Camera"):
    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = lens
    cam_data.sensor_width = sensor_width
    cam_data.sensor_fit = 'HORIZONTAL'
    cam_obj = bpy.data.objects.new(name, cam_data)
    bpy.context.collection.objects.link(cam_obj)
    cam_obj.location = Vector(location)
    cam_obj.rotation_euler = Euler(rotation_euler)
    return cam_obj

def render_and_record(cam_obj, index, split, output_dir):
    bpy.context.scene.camera = cam_obj
    bpy.context.scene.render.filepath = os.path.join(output_dir, split, f"{index:05d}.png")
    bpy.ops.render.render(write_still=True)

    depsgraph = bpy.context.evaluated_depsgraph_get()
    cam_eval = cam_obj.evaluated_get(depsgraph)
    matrix_world = cam_eval.matrix_world

    #matrix_world = cam_obj.matrix_world
    transform = [list(row) for row in matrix_world]
    return {
        "file_path": f"./{split}/{index:05d}.png",
        "transform_matrix": transform
    }


def export_json(frames, split, camera_angle_x):
    out = {
        "camera_angle_x": camera_angle_x,
        "frames": frames
    }
    with open(os.path.join(output_dir, f"transforms_{split}.json"), "w") as f:
        json.dump(out, f, indent=4)


# === 配置 ===
output_dir = os.path.join(BASE_DIR, "outputs/kitchen")   # 替换为你的输出路径
camera_setting = air_cameras
target_frame = 300
hidden_water = True

image_resolution = (400, 400)
lens = 50.0
sensor_width = 36.0


if __name__ == '__main__':
    # === 主流程 ===
    bpy.context.scene.render.resolution_x = image_resolution[0]
    bpy.context.scene.render.resolution_y = image_resolution[1]
    bpy.context.scene.render.image_settings.file_format = 'PNG'

    bpy.context.scene.frame_set(target_frame)
    #bpy.data.objects["Canvas"].select_set(True)
    bpy.ops.ptcache.free_bake_all()
    bpy.ops.ptcache.bake_all(bake=True)

    os.makedirs(os.path.join(output_dir, "train"), exist_ok=True)
    os.makedirs(os.path.join(output_dir, "test"), exist_ok=True)

    set_water_hidden(hidden_water)
    camera_angle_x = 2 * math.atan(sensor_width / (2 * lens))  # 由焦距和传感器宽度计算视角
    train_cameras, test_cameras = camera_setting()

    train_frames = []
    for i, cam in enumerate(train_cameras):
        cam_obj = create_camera(cam["location"], cam["rotation_euler"], lens, sensor_width, name=f"TrainCam{i}")
        frame = render_and_record(cam_obj, i, "train", output_dir)
        train_frames.append(frame)

    test_frames = []
    for i, cam in enumerate(test_cameras):
        cam_obj = create_camera(cam["location"], cam["rotation_euler"], lens, sensor_width, name=f"TestCam{i}")
        frame = render_and_record(cam_obj, i, "test", output_dir)
        print(frame)
        test_frames.append(frame)

    export_json(train_frames, "train", camera_angle_x)
    export_json(test_frames, "test", camera_angle_x)
    export_json(test_frames, "val", camera_angle_x)

    print("✅ 渲染完成，JSON 文件已保存。")
