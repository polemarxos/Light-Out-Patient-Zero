#!/bin/sh
# installs the APK on an emulated phone, starts a game by touch and keeps pictures
mkdir -p shots
adb install -r out/LightsOut-Android.apk || exit 1
adb shell settings put secure immersive_mode_confirmations confirmed
adb logcat -c
adb shell am start -W -n com.polemarxos.lightsout/.MainActivity
sleep 40; adb exec-out screencap -p > shots/0-beta.png
adb shell input keyevent 4; sleep 3; adb exec-out screencap -p > shots/1-title.png
S=$(adb shell wm size | tail -1 | sed 's/.*: //' | tr -d '\r'); W=$(echo $S | cut -dx -f2); H=$(echo $S | cut -dx -f1)
echo "screen $W x $H"
# Start is at the lower right of the title
adb shell input tap $((W * 88 / 100)) $((H * 89 / 100)); sleep 6; adb exec-out screencap -p > shots/2-zero.png
adb shell input tap $((W * 50 / 100)) $((H * 55 / 100)); sleep 10; adb exec-out screencap -p > shots/3-game.png; adb shell input tap $((W * 37 / 100)) $((H * 71 / 100)); sleep 2
adb shell input tap $((W * 53 / 100)) $((H * 45 / 100)); sleep 2; adb shell input tap $((W * 86 / 100)) $((H * 90 / 100)); sleep 6; adb exec-out screencap -p > shots/4-country.png
# the same country again: the last button of its card opens the city
adb shell input tap $((W * 53 / 100)) $((H * 45 / 100)); sleep 2; adb exec-out screencap -p > shots/4b-card.png; sleep 6; adb shell input swipe $((W * 86 / 100)) $((H * 90 / 100)) $((W * 86 / 100)) $((H * 90 / 100)) 90; sleep 4; adb exec-out screencap -p > shots/4c-way.png; sleep 40; adb exec-out screencap -p > shots/4c-city.png; adb shell input tap $((W * 37 / 100)) $((H * 88 / 100)); sleep 25; adb exec-out screencap -p > shots/4d-city.png; adb shell input keyevent 4; sleep 2
adb shell input keyevent 3; sleep 4; adb shell am start -n com.polemarxos.lightsout/.MainActivity; sleep 8; adb exec-out screencap -p > shots/5-back.png
adb logcat -d > shots/log.txt
grep -E "FATAL EXCEPTION|chromium.*(Uncaught|SyntaxError)" shots/log.txt && exit 1
adb shell pidof com.polemarxos.lightsout || { echo "the game is not running"; exit 1; }
