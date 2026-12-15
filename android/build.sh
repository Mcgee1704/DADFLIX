#!/usr/bin/env bash
# State and signing keys are per household and kept outside the checkout.
set -euo pipefail
umask 077
cd "$(dirname "$0")/.."
state=$(realpath -m "${1:?Pass a private directory for keys and build output}")
case "$state/" in "$PWD/"*) echo 'Keep keys outside Git.' >&2; exit 1;; esac
sdk="${ANDROID_HOME:?Set ANDROID_HOME}/platforms/android-35/android.jar"
export PATH="$ANDROID_HOME/build-tools/35.0.0:$PATH"
mkdir -p "$state"
tmp=$(mktemp -d "$state/build.XXXXXX")
mkdir "$tmp"/{classes,assets,dex}
if [ ! -e "$state/catalog.pem" ]; then
 openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:3072 -out "$state/catalog.pem" 2>"$tmp/keygen.log"
fi
openssl pkey -in "$state/catalog.pem" -pubout -outform DER -out "$tmp/assets/family.der"
if [ ! -e "$state/app.p12" ]; then
 openssl rand -hex 36 > "$state/app.pass"
 keytool -genkeypair -keystore "$state/app.p12" -storetype PKCS12 -storepass:file "$state/app.pass" \
   -alias dadflix -keyalg RSA -keysize 3072 -dname 'CN=DADFLIX' -validity 10000
fi
mkdir "$tmp/assets/web"
cp web/{index.html,wordmark.svg,style.css,saison.js,app.js} "$tmp/assets/web/"
aapt2 compile --dir android/res -o "$tmp/res.zip"
aapt2 link -I "$sdk" --manifest android/AndroidManifest.xml -A "$tmp/assets" -o "$tmp/base.apk" "$tmp/res.zip"
javac -source 8 -target 8 -classpath "$sdk" -d "$tmp/classes" android/{MainActivity,UsbArchive,UsbPlayer}.java
jar cf "$tmp/classes.jar" -C "$tmp/classes" .
d8 --min-api 26 --lib "$sdk" --output "$tmp/dex" "$tmp/classes.jar"
python3 -c 'import zipfile,sys;zipfile.ZipFile(sys.argv[1],"a").write(sys.argv[2],"classes.dex")' "$tmp/base.apk" "$tmp/dex/classes.dex"
zipalign -f 4 "$tmp/base.apk" "$tmp/aligned.apk"
apksigner sign --ks "$state/app.p12" --ks-pass file:"$state/app.pass" --out "$tmp/DADFLIX.apk" "$tmp/aligned.apk"
apksigner verify "$tmp/DADFLIX.apk"
install -m 0600 "$tmp/DADFLIX.apk" "$state/DADFLIX.apk"
echo "Verified $state/DADFLIX.apk"
