import os
import math
import json
import numpy as np
import bpy
from pathlib import Path
import sys
sys.path.append('/data/yiming/water-surface/blender')
from blender_utils import *


def listify_matrix(matrix):
    matrix_list = []
    for row in matrix:
        matrix_list.append(list(row))
    return matrix_list

def save_json(directory, filename, data, indent=4):
    filepath = os.path.join(directory, filename)
    with open(filepath, 'w') as file:
        json.dump(data, file, indent=indent)
    print(f'saved: {filepath}')


def degree2radians(d):
    return d / 180 * math.pi

def radians2degree(rd):
    return rd / math.pi * 180

def render(image_dir, image_name):
    
    bpy.context.scene.render.image_settings.file_format = 'PNG'
    bpy.context.scene.render.image_settings.color_depth = '8'
    bpy.context.scene.render.image_settings.color_mode = 'RGBA'
    bpy.context.scene.render.image_settings.compression = 0

    bpy.context.scene.render.filepath = os.path.join(image_dir, image_name + '.png')
    bpy.ops.render.render(write_still=True)  # save straight to file
    print(f'saved: {bpy.context.scene.render.filepath}')

def batch_render(output_dir, mode='train', frame_list=None, theta_list=None, phi_list=None, radius=1, T_offset=None, ckpt=None):
    cnt = 0
    image_dir = os.path.join(output_dir, mode)
    os.makedirs(image_dir, exist_ok=True)
    camera = bpy.context.scene.camera

    view_id = 0
    for theta_i in theta_list:
        for phi_i in phi_list:
            for frame_i in frame_list:
                bpy.context.scene.frame_set(frame_i)
                # filename = str(cnt).zfill(4)
                # cnt += 1
                # if ckpt != None and cnt <= ckpt:
                #     continue
                filename = "%s_%s"%(str(view_id).zfill(4), str(frame_i).zfill(4))
                TransformCameraToSphere(camera, theta_i, phi_i, radius, T_offset)
                render(image_dir, filename)
            view_id += 1
            
def render_first_frame(output_dir, mode='train', frame_list=None, theta_list=None, phi_list=None, radius=1, T_offset=None, ckpt=None):
    cnt = 0
    image_dir = os.path.join('./')
    if not os.path.exists(image_dir):
        os.makedirs(image_dir)
    camera = bpy.context.scene.camera

    for theta_i in theta_list:
        for phi_i in phi_list:
            frame_i = frame_list[0]
            bpy.context.scene.frame_set(frame_i)
            filename = mode + str(cnt).zfill(4)
            cnt += 1
            if ckpt != None and cnt <= ckpt:
                continue
            TransformCameraToSphere(camera, theta_i, phi_i, radius, T_offset)
            render(image_dir, filename)

def TransformCameraToSphere(camera, theta, phi, radius, T_offset=None):
    rd_theta = degree2radians(theta)
    rd_phi = degree2radians(phi)
    
    camera.rotation_euler[0] = math.pi - rd_theta
    camera.rotation_euler[2] = rd_phi
    z = radius * math.cos(rd_theta)
    x = radius * math.sin(rd_theta) * math.sin(rd_phi)
    y = -radius * math.sin(rd_theta) * math.cos(rd_phi)
    camera.location = (x, y, z)
    for i in range(3):
        camera.location[i] += T_offset[i]
    bpy.context.view_layer.update() # must call to update matrix_world

def get_camera_intrinsics():
    camera = bpy.context.scene.camera
    camera_angle_x = camera.data.angle_x
    camera_angle_y = camera.data.angle_y

    camera_intr_dict = {
        'camera_angle_x': camera_angle_x,
        'camera_angle_y': camera_angle_y
    }

    return camera_intr_dict

# camera extrinsics (transform matrices)
def get_camera_extrinsics(mode='train', frame_list=None, theta_list=None, phi_list=None, radius=1, T_offset=None, ckpt=None):
    camera = bpy.context.scene.camera
    camera_extr_list = []
    camera_extr_dict = {}
    cnt = 0
    scale_mat = np.eye(4)
    for theta_i in theta_list:
        for phi_i in phi_list:
            for frame_i in frame_list:
                filename = str(cnt).zfill(4)
                
                TransformCameraToSphere(camera, theta_i, phi_i, radius, T_offset)
                frame_data = {
                    'file_path': Path(os.path.join(mode, filename)).as_posix(),
                    'transform_matrix': listify_matrix(camera.matrix_world)
                }

                camera_matrix_world = np.array(camera.matrix_world)
                #camera_matrix_world[:3,3] = camera_matrix_world[:3,3] * 2
                camera_extr_dict[f'world_mat_{cnt}'] = camera_matrix_world
                camera_extr_dict[f'scale_mat_{cnt}'] = scale_mat

                camera_extr_list.append(frame_data)
                cnt += 1

    return camera_extr_list, camera_extr_dict

def generate_poses(**kwargs):
    mode = kwargs['mode']
    output_data = get_camera_intrinsics()
    output_data['frames'], camera_dict = get_camera_extrinsics(**kwargs)
    save_json(output_dir, f'transforms_{mode}.json', output_data)
    np.savez(os.path.join(output_dir, f'{mode}_cameras_sphere.npz'), **camera_dict)

# camera settings
frame_start = 360
frame_end = 361
frame_step = 1
frame_list = range(frame_start, frame_end, frame_step)
# 与z轴夹角
theta_lists = [ 
    # range(85, 85-1, -10), # train
    # range(85, 85-1, -10), # test
    # range(60, 60-1, -10), # train
    # range(60, 60-1, -10), # test
    #[55, 40, 25],
    [40, 30, 20],
    [55, 40, 25],
]
# 水平方向与x轴夹角
phi_lists = [
    # range(-210, -150+1, 30), # train
    # range(-195, -150+1, 30), # test
    # range(-210, -190+1, 10), # train
    # range(-205, -190+1, 10), # test
    range(-180, 180, 30),
    range(-165, 180, 30),
]
# 相机半径
radius = 1.0
# 相机球面平移
T_offset = (0, 0, 0)

# rendering settings
output_dir = "./nerf_36view"
DEVICE_LIST = [1]
ckpt = None
MODE = ['train', 'test']
brush_z = 0.18 # 设置波动幅度，扰动水面的球体半径为0.1，z<0.1时有波，z越小波动越大
# 需要渲染的dataset
rendered_mode = {
    'train': 1,
    'test': 0,
}
# 渲染时可见性
visibiblity_dict = { # set object visibility
    "Canvas": 1, # 动态水面
    "surface_sub2": 0,
    "surface_sub4_norm": 0
}
# 渲染时mesh细分次数
render_levels_dict = {
    "Canvas": 4, # 动态水面
    "surface_sub2": 4,
    "surface_sub4_norm": 2
}

# main
os.makedirs(output_dir, exist_ok=True)
deviceSelect(DEVICE_LIST)
setVisibility(visibiblity_dict)
set_render_levels(render_levels_dict)
set_brush_z(brush_z) 

for i in range(2):
    mode = MODE[i]
    theta_list = theta_lists[i]
    phi_list = phi_lists[i]
    kwargs = {
        'mode': mode,
        'theta_list': theta_list,
        'phi_list': phi_list,
        'radius': radius,
        'T_offset': T_offset,
        'frame_list': frame_list,
        'ckpt': ckpt,
    }
    generate_poses(**kwargs)
    if rendered_mode[mode]:
        batch_render(output_dir, **kwargs)

# print settings to file
setting_file_path = os.path.join(output_dir, 'settings.txt')
with open(setting_file_path, 'w') as f:
    indent = '    '
    f.write(f'theta_lists = [\n')
    for theta_list_i in theta_lists:
        f.write(f'{indent}{theta_list_i},\n')
    f.write(f']\n')
    f.write(f'phi_lists = [\n')
    for phi_list_i in phi_lists:
        f.write(f'{indent}{phi_list_i},\n')
    f.write(f']\n')
    f.write(f'radius = {radius}\n')
    f.write(f'T_offset = {T_offset}\n')
    f.write(f'visibiblity_dict = {str(visibiblity_dict)}\n')
    f.write(f'brush_z = {brush_z}\n')