#!/system/bin/sh
# Install staged APKs once on first boot; idempotent, logged.
STACK=/data/adb/osama-stack
LOG=$STACK/apk-install.log
[ -f "$STACK/.apks-done" ] && exit 0
sleep 20
for apk in "$STACK"/apks/*.apk; do
  [ -e "$apk" ] || continue
  echo "$(date) installing $apk" >> "$LOG"
  pm install -r "$apk" >> "$LOG" 2>&1
done
touch "$STACK/.apks-done"
