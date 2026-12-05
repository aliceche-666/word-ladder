#!/bin/bash
# 词阶 Android APK 构建脚本（不依赖 Gradle，纯命令行工具链）
# 用法：./build.sh  ——  需要 JDK17、Android build-tools 34、platform-34 android.jar
set -e
cd "$(dirname "$0")"

: "${JAVA_HOME:?请设置 JAVA_HOME 指向 JDK 17}"
: "${BT:?请设置 BT 指向 android build-tools 目录，如 android-14}"
: "${AJAR:?请设置 AJAR 指向 platform android.jar}"
PATH="$JAVA_HOME/bin:$PATH"

# 1) 同步网页产物到 assets（assets 不纳入版本库，构建前从 web/ 拷入）
rm -rf assets && mkdir -p assets
cp ../web/index.html assets/index.html
cp ../web/icon-192.png ../web/icon-512.png assets/

# 2) 编译资源与清单
rm -rf out && mkdir -p out/classes
"$BT/aapt2" compile --dir res -o out/res.zip
"$BT/aapt2" link -o out/base.apk --manifest AndroidManifest.xml -I "$AJAR" -A assets -R out/res.zip --auto-add-overlay

# 3) 编译 Java，dex 化并塞回 apk
javac -source 8 -target 8 -bootclasspath "$AJAR" -cp "$AJAR" -d out/classes src/MainActivity.java
"$BT/d8" --lib "$AJAR" --min-api 21 --output out out/classes/com/wordladder/app/*.class
cp out/base.apk out/withdex.apk
python3 -c "import zipfile;z=zipfile.ZipFile('out/withdex.apk','a',zipfile.ZIP_DEFLATED);z.write('out/classes.dex','classes.dex');z.close()"

# 4) 对齐 + 签名（密钥自备，不纳入版本库）
"$BT/zipalign" -f 4 out/withdex.apk out/aligned.apk
"$BT/apksigner" sign --ks "${KS:-out/release.jks}" --ks-pass "${KS_PASS:?}" --key-pass "${KS_PASS}" --out out/word-ladder.apk out/aligned.apk
"$BT/apksigner" verify out/word-ladder.apk
"$BT/aapt2" dump badging out/word-ladder.apk | head -1
echo "done: out/word-ladder.apk"
