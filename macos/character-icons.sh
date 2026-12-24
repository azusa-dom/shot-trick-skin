#!/bin/zsh
# ./character-icons.sh          her icons on Claude, Antigravity and the home folders (run again after an app update)
# ./character-icons.sh restore  the original icons
cd "${0:A:h}"
[[ -x icon ]] || swiftc -O icon.swift -o icon || exit 1
typeset -A on=(
  claude          "/Applications/Claude.app"
  antigravity     "/Applications/Antigravity.app"
  antigravity-ide "/Applications/Antigravity IDE.app"
  downloads ~/Downloads  desktop ~/Desktop  documents ~/Documents
  pictures  ~/Pictures   music   ~/Music    movies    ~/Movies
)
bad=0
for name target in ${(kv)on}; do
  if [[ "${1:-}" == restore ]]; then ./icon reset "$target"; else ./icon set "icons/$name.png" "$target"; fi || bad=1
done
killall Dock
exit $bad
