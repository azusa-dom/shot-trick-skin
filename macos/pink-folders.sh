#!/bin/zsh
# ./pink-folders.sh          #FF7CA2 folders; app icons stay original
# ./pink-folders.sh restore  the purple folders from before 2026-12-24
set -eu
tint="1.000000 0.486275 0.635294 1.000000"
[[ "${1:-}" == restore ]] && tint="0.777955 0.386591 0.893550 0.406067"
defaults write -g AppleIconAppearanceTintColor Other
defaults write -g AppleIconAppearanceCustomTintColor "$tint"
killall Dock Finder
