import bpy
import json
import math
import os
import numpy as np
from mathutils import Matrix, Vector, Euler

def nerfrac_camera():
    delta = 0.2
    delta_angle = math.radians(6)

    train_cameras = [
        {"location": (-delta, -delta, 0), "rotation_euler": (delta_angle, -delta_angle, 0)},
        {"location": (-delta, 0, 0), "rotation_euler": (0, -delta_angle, 0)},
        {"location": (-delta, delta, 0), "rotation_euler": (-delta_angle, -delta_angle, 0)},
        {"location": (0, -delta, 0), "rotation_euler": (delta_angle, 0, 0)},
        {"location": (0, delta, 0), "rotation_euler": (-delta_angle, 0, 0)},
        {"location": (delta, -delta, 0), "rotation_euler": (delta_angle, delta_angle, 0)},
        {"location": (delta, 0, 0), "rotation_euler": (0, delta_angle, 0)},
        {"location": (delta, delta, 0), "rotation_euler": (-delta_angle, delta_angle, 0)},
    ]
    test_cameras = [
        {"location": (0, 0, 0), "rotation_euler": (0, 0, 0)},
    ]

    return train_cameras, test_cameras

def cal_dir_vec(loc, center):
    x1, y1, z1 = loc
    x2, y2, z2 = center
    x, y, z = x2 - x1, y2 - y1, z2 - z1
    norm = (x**2 + y**2 + z**2)**(1/2)
    return (x / norm, y / norm, z / norm)

def look_at_rotation(loc, target):
    direction = Vector(target) - Vector(loc)
    rot_quat = direction.to_track_quat('-Z', 'Y')  # 相机默认朝向 -Z
    return rot_quat.to_euler()


def round_cameras():
    train_cameras = []
    test_cameras = []

    # train 1
    n1 = 12
    radius = 2.0
    center=(0, 0, -1.8)
    theta1 = math.radians(30)  # 离顶部的极角（控制高度）
    for i in range(n1):
        phi = 2 * math.pi * i / n1
        x = radius * math.sin(theta1) * math.cos(phi)
        y = radius * math.sin(theta1) * math.sin(phi)
        z = center[2] + radius * math.cos(theta1)
        loc = (x, y, z)
        direction = look_at_rotation(loc, center)
        train_cameras.append({
            "location": loc,
            "rotation_euler": direction
        })

    # train 2
    n2 = 12
    radius=2.0
    center=(0, 0, -1.8)
    theta2 = math.radians(45)
    for i in range(n2):
        phi = 2 * math.pi * i / n2
        x = radius * math.sin(theta2) * math.cos(phi)
        y = radius * math.sin(theta2) * math.sin(phi)
        z = center[2] + radius * math.cos(theta2)
        loc = (x, y, z)
        direction = look_at_rotation(loc, center)
        train_cameras.append({
            "location": loc,
            "rotation_euler": direction
        })

    # test
    n1 = 6
    radius = 2.0
    center = (0, 0, -1.8)
    theta1 = math.radians(35)  # 离顶部的极角（控制高度）
    for i in range(n1):
        phi = 2 * math.pi * i / n1
        x = radius * math.sin(theta1) * math.cos(phi)
        y = radius * math.sin(theta1) * math.sin(phi)
        z = center[2] + radius * math.cos(theta1)
        loc = (x, y, z)
        direction = look_at_rotation(loc, center)
        test_cameras.append({
            "location": loc,
            "rotation_euler": direction
        })

    return train_cameras, test_cameras


def air_cameras():
    train_cameras = []
    test_cameras = []

    # train 1
    n1 = 120
    radius = 1.8
    center=(0, 0, -2.0)
    theta1 = math.radians(30)  # 离顶部的极角（控制高度）
    for i in range(n1):
        phi = 2 * math.pi * i / n1
        x = radius * math.sin(theta1) * math.cos(phi)
        y = radius * math.sin(theta1) * math.sin(phi)
        z = center[2] + radius * math.cos(theta1)
        loc = (x, y, z)
        direction = look_at_rotation(loc, center)
        train_cameras.append({
            "location": loc,
            "rotation_euler": direction
        })
    return train_cameras, train_cameras
