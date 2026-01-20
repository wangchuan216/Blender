import os
import json
import cv2

def load_json(path):
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)

def write_json(path, data):
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

def process(source_dir, target_dir, i_test):
    transforms = load_json(os.path.join(source_dir, 'transforms_train.json'))
    frames = transforms['frames']
    target_img_dir = os.path.join(target_dir, 'images')
    os.makedirs(target_img_dir, exist_ok=True)
    for i, frame in enumerate(frames):
        file_path = frame['file_path']
        img = cv2.imread(os.path.join(source_dir, file_path + '_0360.png'))
        resized_img = cv2.resize(img, (400, 400), interpolation=cv2.INTER_AREA)

        target_file_path = f'images/{i:04d}.png'
        frame['file_path'] = target_file_path
        cv2.imwrite(os.path.join(target_dir, target_file_path), resized_img)
        print('write image: ', os.path.join(target_dir, target_file_path))

    train_view = [frames[i] for i in range(len(frames)) if i not in i_test]
    test_view = [frames[i] for i in range(len(frames)) if i in i_test]
    camera_angle_x = transforms['camera_angle_x']
    camera_angle_y = transforms['camera_angle_y']

    transforms_train = {
        "camera_angle_x": camera_angle_x,
        "camera_angle_y": camera_angle_y,
        "frames": train_view
    }
    transforms_test = {
        "camera_angle_x": camera_angle_x,
        "camera_angle_y": camera_angle_y,
        "frames": test_view
    }
    write_json(os.path.join(target_dir, 'transforms_train.json'), transforms_train)
    write_json(os.path.join(target_dir, 'transforms_test.json'), transforms_test)
    write_json(os.path.join(target_dir, 'transforms_val.json'), transforms_test)

if __name__ == '__main__':
    source_dir = './lego_air'
    target_dir = '../3dgrut/data/synthetic/lego_36view_dense'
    i_test = [1, 7, 15, 21, 29, 35]
    process(source_dir, target_dir, i_test)
