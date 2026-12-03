#!/bin/sh
# Generates the test clips (needs ffmpeg). Run from the repo root: sh tests/make_samples.sh
set -e
D=tests/samples; mkdir -p $D
F=/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf
ffmpeg -loglevel error -y -f lavfi -i "testsrc2=size=1280x720:rate=30:duration=6" -f lavfi -i "sine=frequency=440:duration=6" -vf "drawtext=fontfile=$F:text='%{frame_num}':start_number=0:fontsize=120:fontcolor=white:box=1:boxcolor=black@0.7:x=40:y=40" -c:v libx264 -pix_fmt yuv420p -g 30 -c:a aac -shortest $D/sample30.mp4
ffmpeg -loglevel error -y -f lavfi -i "testsrc2=size=720x1280:rate=50:duration=3" -c:v libx264 -pix_fmt yuv420p $D/portrait50.mp4
ffmpeg -loglevel error -y -f lavfi -i "testsrc2=size=1920x1080:rate=30000/1001:duration=4" -c:v libx264 -pix_fmt yuv420p $D/ntsc.mp4
ffmpeg -loglevel error -y -f lavfi -i "testsrc2=size=1920x1080:rate=30:duration=3" -f lavfi -i "sine=duration=3" -c:v libx264 -pix_fmt yuv420p -c:a aac -shortest -f mov $D/IMG_0906.MOV
cp $D/sample30.mp4 $D/noext_clip; cp $D/sample30.mp4 $D/clip.m4v
echo "samples written to $D"
