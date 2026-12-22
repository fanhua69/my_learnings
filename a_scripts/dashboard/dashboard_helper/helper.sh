#!/bin/zsh
# dashboardhelper://scan?kind=textbook|cpp|exercises|python
# dashboardhelper://open?root=<dir>&file=<file>
# Launched by the dashboard pages; no VS Code URI involved, so
# VS Code does not restore its previous windows.
url="$1"
param() {
  local v="${url##*$1=}"
  v="${v%%&*}"
  printf '%s' "$v" | python3 -c 'import sys,urllib.parse;print(urllib.parse.unquote(sys.stdin.read()))'
}
case "$url" in
  dashboardhelper://open*)
    root="$(param root)"
    file="$(param file)"
    if [ -n "$file" ] && [ ! -e "$file" ]; then
      folder="${file%.md}"
      intro=("$folder"/*_介绍.md(N))
      [ ${#intro} -gt 0 ] && file="${intro[1]}"
    fi
    CODE="/Applications/Visual Studio Code.app/Contents/Resources/app/bin/code"
    [ -x "$CODE" ] || CODE="$(command -v code)"
    if [ -n "$file" ]; then
      "$CODE" -n "$root" "$file"
    else
      "$CODE" -n "$root"
    fi
    ;;
  *)
    kind="$(param kind)"
    case "$kind" in
      learning)  script="$HOME/Learning/a_scripts/dashboard/dash_scan.py" ;;
      textbook)  script="$HOME/Learning/a_scripts/dashboard/dash_scan.py" ;;
      cpp)       script="$HOME/Learning/a_scripts/scan_cpp_dashboard.py" ;;
      exercises) script="$HOME/Learning/a_scripts/scan_exercises_dashboard.py" ;;
      python)    script="$HOME/Learning/a_scripts/scan_python_dashboard.py" ;;
      *) exit 0 ;;
    esac
    /usr/bin/python3 "$script" --force >/dev/null 2>&1
    osascript -e 'display notification "仪表盘已重新扫描，刷新页面即可" with title "DashboardHelper"' >/dev/null 2>&1
    ;;
esac
