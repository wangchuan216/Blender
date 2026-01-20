#!/bin/bash

blender="/data/yiming/tools/blender-4.5.3-linux-x64/blender"
file_YCB="YCB3.1.blend"
LOG_FILE="./logs/export_mesh_log.txt"

# nohup $blender $file_YCB -b -noaudio --python blender.py -- > $LOG_FILE 2>&1 &
$blender $file_YCB -b -noaudio --python export_mesh.py --