#!/bin/sh
set -eu
dir=build/AppIcon.iconset
mkdir -p "$dir"
for n in 16 32 128 256 512
do
    rsvg-convert -w "$n" -h "$n" apps/explore/macos/AppIcon.svg -o "$dir/icon_${n}x${n}.png"
    size=$((n * 2))
    rsvg-convert -w "$size" -h "$size" apps/explore/macos/AppIcon.svg -o "$dir/icon_${n}x${n}@2x.png"
done
iconutil -c icns "$dir" -o apps/explore/macos/AppIcon.icns
