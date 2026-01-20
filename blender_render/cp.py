import os
import json
import cv2

def load_json(path):
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)

def write_json(path, data):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

source_dir = './lego-hard'
target_dir = '../3dgrut/data/synthetic/lego-hard'
appendix = '_0360.png'

def process_transform(file_path):
    file = load_json(file_path)
    for frame in file['frames']:
        frame['file_path'] = frame['file_path'] + appendix
    write_json(file_path, file)

def resize_images_in_dir(directory, size=(400, 400)):
    """
    将指定目录下所有图片 resize 成指定大小，并保存到原位置。

    参数:
    - directory: 图片所在的文件夹路径
    - size: 目标尺寸，默认 (400, 400)
    """
    # 支持的图片扩展名
    valid_exts = ('.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.webp')

    for filename in os.listdir(directory):
        if filename.lower().endswith(valid_exts):
            filepath = os.path.join(directory, filename)
            try:
                img = cv2.imread(filepath)
                if img is None:
                    print(f"无法读取图片: {filename}")
                    continue

                resized_img = cv2.resize(img, size, interpolation=cv2.INTER_AREA)
                cv2.imwrite(filepath, resized_img)
                print(f"已处理: {filename}")
            except Exception as e:
                print(f"处理失败: {filename}, 错误: {e}")


if __name__ == '__main__':
    cp_cmd = f'cp -r {source_dir} {target_dir}'
    print(cp_cmd)
    os.system(cp_cmd)

    process_transform(target_dir + '/transforms_train.json')
    print('transforms_train.json processed')
    process_transform(target_dir + '/transforms_test.json')
    print('transforms_test.json processed')

    cp_trans_cmd = f'cp {target_dir}/transforms_test.json {target_dir}/transforms_val.json'
    print(cp_trans_cmd)
    os.system(cp_trans_cmd)

    resize_images_in_dir(target_dir + '/train')
    resize_images_in_dir(target_dir + '/test')
