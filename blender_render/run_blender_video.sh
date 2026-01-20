#!/bin/bash

blender="/data/yiming/tools/blender-4.5.3-linux-x64/blender"
file_YCB="nerf_object.blend"
LOG_FILE="./logs/video_render_log.txt"

# nohup $blender $file_YCB -b -noaudio --python blender_video.py -- > $LOG_FILE 2>&1 &
$blender $file_YCB -b -noaudio --python blender_video.py --