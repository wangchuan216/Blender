#!/bin/bash

blender="/data/yiming/tools/blender-4.5.3-linux-x64/blender"
file_path="./scenes/geometry.blend"
script_path="./render.py"

$blender -b $file_path -P $script_path -E CYCLES -- --cycles-device CUDA