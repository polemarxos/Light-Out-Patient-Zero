#!/bin/sh
# Android: puts in an old build (0.0.1), lets it find the published version, taps Install and checks that it changed by itself
P=com.polemarxos.lightsout; mkdir -p shots; WANT=$1
adb uninstall $P > /dev/null 2>&1; adb install old/LightsOut-Android.apk || exit 1
adb shell appops set $P REQUEST_INSTALL_PACKAGES allow; adb shell settings put global hide_error_dialogs 1; adb shell settings put secure immersive_mode_confirmations confirmed
ver() { adb shell dumpsys package $P | grep versionName | head -1 | sed 's/.*=//' | tr -d '\r '; }
adb logcat -c; adb shell am start -W -n $P/.MainActivity; echo "old: $(ver)"
S=$(adb shell wm size | tail -1 | sed 's/.*: //' | tr -d '\r'); W=$(echo $S | cut -dx -f2); H=$(echo $S | cut -dx -f1)
i=0; while [ $i -lt 60 ]; do i=$((i+1)); sleep 10; L=$(adb logcat -d -s LightsOutUpdate | tail -1); echo "$L"
  # GitHub sometimes refuses the feed for a moment: the player would open the game again
  case "$L" in *" at "*|"") [ $((i % 9)) = 0 ] && { adb shell am force-stop $P; adb shell am start -n $P/.MainActivity; };; esac
  # a slow emulator puts "Pixel Launcher isn't responding" on top of the game and it takes the taps
  adb shell dumpsys window | grep -q "Application Not Responding" && { adb shell am force-stop com.google.android.apps.nexuslauncher; adb shell input keyevent 111; sleep 2; }
  case "$L" in *" new "*|*" ready "*) adb exec-out screencap -p > shots/update-$i.png; adb shell input tap $((W * 50 / 100)) $((H * 8 / 100));; esac
  case "$L" in *"status -1"*) adb exec-out screencap -p > shots/update-ask.png; adb shell uiautomator dump /sdcard/u.xml > /dev/null; B=$(adb shell cat /sdcard/u.xml | tr '>' '\n' | grep -i 'text="update"' | sed 's/.*bounds="\[\([0-9]*\),\([0-9]*\)\]\[\([0-9]*\),\([0-9]*\)\].*/\1 \2 \3 \4/'); set -- $B; [ -n "$4" ] && adb shell input tap $((($1+$3)/2)) $((($2+$4)/2));; esac
  [ "$(ver)" = "$WANT" ] && break; done
adb logcat -d -s LightsOutUpdate > shots/update-log.txt; echo "now: $(ver)"; [ "$(ver)" = "$WANT" ] || exit 1
# Google's own services restart on a fresh emulator and take apps down with them: up to three tries
for t in 1 2 3; do sleep 20; adb logcat -c; adb shell am start -W -n $P/.MainActivity; sleep 40; adb exec-out screencap -p > shots/update-after.png; adb logcat -d > shots/after-log.txt; adb shell pidof $P && exit 0; done
grep -E "lightsout|FATAL" shots/after-log.txt | tail -30; exit 1
