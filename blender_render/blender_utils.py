import os
import bpy
from pathlib import Path


def setObjectsUnvisible(unvisible_objects_name_list):
    '''
    将物体设为渲染中不可见
    '''
    for obj in bpy.data.objects:
        if obj.type == 'MESH' and obj.name in unvisible_objects_name_list:
            obj.hide_render = True

def setObjectsVisible(visible_objects_name_list):
    '''
    将物体设为渲染中可见
    '''
    for obj in bpy.data.objects:
        if obj.type == 'MESH' and obj.name in visible_objects_name_list:
            obj.hide_render = False

def setVisibility(visibility_dict):
    visible_list = []
    unvisible_list = []
    for key in visibility_dict:
        if visibility_dict[key]:
            visible_list.append(key)
        else:
            unvisible_list.append(key)
            
    setObjectsVisible(visible_list)
    setObjectsUnvisible(unvisible_list)


def deviceSelect(device_list):
    cycles = bpy.context.scene.cycles

    # Set the device_type
    # or "OPENCL"
    bpy.context.preferences.addons["cycles"].preferences.compute_device_type = 'CUDA'
    # Set the device and feature set
    cycles.device = "GPU"

    # refresh_devices() to let Blender detects GPU device
    bpy.context.preferences.addons["cycles"].preferences.refresh_devices(
    )
    print("Compute device type :", 
        bpy.context.preferences.addons["cycles"].preferences.compute_device_type)
    for d in bpy.context.preferences.addons["cycles"].preferences.devices:
        # d["use"] = 1  # Using all devices, include GPU and CPU
        print("Device detected: ", d.name, "Type =", d.type)

    cuda_devices = bpy.context.preferences.addons["cycles"].preferences.get_devices_for_type(
        'CUDA')
    for i, device in enumerate(cuda_devices):
        if (i in device_list):
            device.use = True
            print("Device selected: ", device.name, "Type =", device.type)
        else:
            device.use = False

def set_brush_z(z_val):
    """ 设置扰动水面物体的z, z < 0.1时有波, z越小波动越大
    """
    bpy.data.objects["Brush"].location[2] = z_val
    bpy.ops.object.select_all(action='DESELECT')
    bpy.data.objects["Canvas"].select_set(True)
    bpy.ops.ptcache.free_bake_all()
    bpy.ops.ptcache.bake_all(bake=True)

def set_render_levels(render_levels_dict):
    for obj_name in render_levels_dict:
        bpy.data.objects[obj_name].modifiers["Subdivision"].render_levels = render_levels_dict[obj_name]

def set_levels(levels_dict):
    for obj_name in levels_dict:
        bpy.data.objects[obj_name].modifiers["Subdivision"].levels = levels_dict[obj_name]
