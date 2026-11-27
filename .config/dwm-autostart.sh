#!/bin/bash

kill_process() {
  pkill -9 -f "$1"
}

run_program() {
  if ! pgrep -x "$1" >/dev/null 2>&1; then
    "$@" &
  fi
}

reload_prog() {
  kill_process "$@"
  run_program "$@"
}

reload_prog sxhkd
reload_prog dunst -c ~/.config/dunst/dunstrc
redshift -x
run_program redshift-gtk
run_program warpd
kill_process pomopyc
run_program pomopyd
kill_process kegelpyc
run_program kegelpyd
run_program mpd
run_program ~/.fehbg
run_program fastcompmgr -r 12 -o 0.4
run_program idle-suspend
run_program batsignal -n BAT0,BAT1 -q -b -i -e -m 30 -f 95 -w 40 -c 15 -d 5 -D 'notify-send "SUSPEND IN 30 SECONDS\nPLUG IN CHARGER"; sleep 30; grep -q 1 /sys/class/power_supply/AC/online || systemctl suspend'

run_program caps-indicator
run_program xhidecursor
run_program toggle-touchpad -d
run_program toggle-trackpoint -d
run_program panel
# run_program slstatus
# kill_process succade
# kill_process lemonbar
# anel="$HOME/.local/share/dwm/panel.sh"
