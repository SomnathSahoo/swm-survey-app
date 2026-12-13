[app]

# অ্যাপের নাম / app name
title = SWM Survey Hariharpara
package.name = swmsurvey
package.domain = in.gov.wb.hariharpara

source.dir = .
source.include_exts = py,png,jpg,ttf,json,kv
source.include_patterns = assets/*

version = 1.0

# প্রয়োজনীয় পাইথন প্যাকেজ / python requirements
# openssl ও certifi না থাকলে https কাজ করবে না
# Python 3.14 is not compatible with the project's Android 23/NDK r25b
# toolchain (remote_debugging.c uses preadv/pwritev). Pin a supported release.
# hostpython3 and python3 must use the same version.
requirements = hostpython3==3.12.12,python3==3.12.12,kivy==2.3.0,openssl,certifi,plyer,android

orientation = portrait
fullscreen = 0

# অনুমতি / Android permissions
android.permissions = INTERNET,ACCESS_NETWORK_STATE,ACCESS_FINE_LOCATION,ACCESS_COARSE_LOCATION

android.api = 34
# Python 3.12 and the pinned NDK require Android 8.0 (API 26) or newer.
android.minapi = 26
android.ndk = 25b
android.archs = arm64-v8a, armeabi-v7a
android.allow_backup = True
android.accept_sdk_license = True

# আইকন ও স্প্ল্যাশ বসাতে চাইলে assets-এ ছবি রেখে নিচের দুটি লাইন খুলে দিন
# icon.filename = %(source.dir)s/assets/icon.png
# presplash.filename = %(source.dir)s/assets/presplash.png

[buildozer]
log_level = 2
warn_on_root = 0
