#!/bin/bash

# dwm sets SIGCHLD=SIG_IGN (SA_NOCLDWAIT). Ignored signal dispositions survive exec(),
# so processes started from dwm's autostart (via system()) inherit SIGCHLD=SIG_IGN.
# That breaks programs that wait() for children (e.g. qutebrowser/Chromium sandbox).
# Re-exec this script once with SIGCHLD reset to SIG_DFL.
if [ -z "${_DWM_AUTOSTART_SIGCHLD_FIXED:-}" ]; then
  export _DWM_AUTOSTART_SIGCHLD_FIXED=1
  exec python3 -c 'import signal,os,sys; signal.signal(signal.SIGCHLD, signal.SIG_DFL); os.execv(sys.argv[1], sys.argv[1:])' /bin/bash "$0" "$@"
fi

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

pkill -f "kitty --class spterm"
reload_prog sxhkd
reload_prog dunst -c ~/.config/dunst/dunstrc
redshift -x
run_program redshift-gtk
run_program warpd
kill_process pomopyc
run_program pomopyd
kill_process kegelpyc
run_program kegelpyd
run_program ~/.fehbg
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
