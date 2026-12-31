#!/usr/bin/env bash
set -euo pipefail
phase="$1"
out="$RUNNER_TEMP/proof"
mkdir -p "$out"
avd=proof_api36
printf 'no\n' | avdmanager create avd --force --name "$avd" --package 'system-images;android-36;google_apis;x86_64' --device pixel_2
"$ANDROID_SDK_ROOT/emulator/emulator" -avd "$avd" -no-window -no-audio -no-boot-anim -no-snapshot -gpu swiftshader_indirect >"$out/emulator.log" 2>&1 &
pid=$!
trap 'adb logcat -d >"$out/logcat.txt" 2>&1 || true; adb emu kill >/dev/null 2>&1 || true; kill $pid 2>/dev/null || true' EXIT
timeout 300 adb wait-for-device
for _ in $(seq 150); do
  [[ "$(adb shell getprop sys.boot_completed 2>/dev/null | tr -d '\r')" == 1 ]] && break
  sleep 2
done
test "$(adb shell getprop sys.boot_completed | tr -d '\r')" = 1
sleep 20
for s in window_animation_scale transition_animation_scale animator_duration_scale; do adb shell settings put global "$s" 0; done
adb shell settings put global hide_error_dialogs 1
adb shell cmd uimode night no
# Tall virtual display so the whole roster fits in one frame; identical for both phases.
adb shell wm size 1080x4800
adb shell wm density 400
apks=(apps/android/app/build/outputs/apk/play/debug/*-play-debug.apk)
adb install -r "${apks[0]}"
adb shell pm clear ai.openclaw.app.debug
adb shell pm grant ai.openclaw.app.debug android.permission.RECORD_AUDIO
{
  echo "phase=$phase"
  echo "source_sha=$(git rev-parse HEAD)"
  echo "android_release=$(adb shell getprop ro.build.version.release | tr -d '\r')"
  echo "api=$(adb shell getprop ro.build.version.sdk | tr -d '\r')"
  echo "build=$(adb shell getprop ro.build.fingerprint | tr -d '\r')"
  echo "avd=pixel_2 x86_64 google_apis; wm 1080x4800 @400; night=no"
  "$ANDROID_SDK_ROOT/emulator/emulator" -version 2>/dev/null | head -1 || true
  git status --short
} >"$out/$phase-manifest.txt"
python3 proof/capture.py "$phase" "$out"
