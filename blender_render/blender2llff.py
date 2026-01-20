import os
import json
import shutil
import numpy as np
import cv2
import math


def fov2focal(fov, pixels):
    return pixels / (2 * math.tan(fov / 2))

def focal2fov(focal, pixels):
    return 2*math.atan(pixels/(2*focal))

def blender_to_llff(transform_matrix):
    c2w = transform_matrix[:3, :4]
    # 重新排列轴顺序：Blender → LLFF
    new_c2w = np.stack([
        -c2w[:, 1],   # Blender Y → LLFF X（取负）
        c2w[:, 0],    # Blender X → LLFF Y
        c2w[:, 2],    # Blender Z → LLFF Z
        c2w[:, 3]     # 平移向量保持不变
    ], axis=1)
    return new_c2w


def transforms2poses(source_dir, output_dir, json_name, idx=0):
    transforms = f'{source_dir}/{json_name}'
    imgs_dir = f'{output_dir}/images'
    os.makedirs(imgs_dir, exist_ok=True)
    with open(transforms, 'r') as f:
        trans_json = json.load(f)

    frames = trans_json['frames']
    fovx = trans_json["camera_angle_x"]
    near, far = 1.33, 4
    pose_bounds_list = []
    for frame in frames:
        img_path = frame['file_path']
        img_source_path = os.path.join(source_dir, img_path)
        img_target_path = os.path.join(imgs_dir, f'{idx:04d}.png')
        shutil.copy(img_source_path, img_target_path)
        print('cpoy image to: ', img_target_path)

        img = cv2.imread(img_source_path)
        height, width = img.shape[:2]
        fx = fov2focal(fovx, width)

        trans_matrix = np.array(frame['transform_matrix'])
        c2w_llff = blender_to_llff(trans_matrix)
        intrinsics = np.array([height, width, fx])
        pose_intrinsics = np.hstack((c2w_llff, intrinsics.reshape(3, 1)))
        bounds = np.array([near, far])
        pose_bounds_list.append(np.concatenate([pose_intrinsics.reshape(-1), bounds]))

        idx = idx + 1
    print(pose_bounds_list)
    return pose_bounds_list, idx

def convert_blender_to_llff(source_dir, output_dir):
    pose_list1, idx = transforms2poses(source_dir, output_dir, 'transforms_train.json', 0)
    #pose_list2, idx = transforms2poses(source_dir, output_dir, 'transforms_test.json', idx)
    #pose_arr = np.array(pose_list1 + pose_list2)
    pose_arr = np.array(pose_list1)
    np.save(os.path.join(output_dir, 'poses_bounds.npy'), pose_arr)
    

if __name__ == "__main__":
    # source_dir = '../3dgrut/data/synthetic/lego_36view'
    # output_dir = '../NeRFrac/data/synthetic/lego_36view'
    source_dir = './outputs/test_easy'
    output_dir = './outputs/test_easy_llff'
    convert_blender_to_llff(
        source_dir=source_dir,
        output_dir=output_dir
    )
