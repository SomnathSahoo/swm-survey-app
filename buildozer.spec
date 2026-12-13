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
# kivy-র সংস্করণ ইচ্ছে করেই লেখা হয়নি — python-for-android নিজের পরীক্ষিত
# সংস্করণটাই নেবে (বর্তমান p4a-তে Kivy 2.3.1, যা Python 3.14-এর সঙ্গে চলে)।
# হাতে পুরনো সংস্করণ (যেমন kivy==2.3.0) লিখলে কম্পাইল ভেঙে যায়।
#
# charset-normalizer ইচ্ছে করেই ৩.৪.৯-এ বাঁধা: ৩.৫.০ থেকে ওই প্যাকেজ PyPI-তে
# Android-এর আলাদা wheel দেয়, যা p4a বসাতে পারে না
# ("not a supported wheel on this platform")। ৩.৪.৯ শুধু সাধারণ wheel দেয়, তাই চলে।
requirements = python3,kivy,openssl,certifi,plyer,android,charset-normalizer==3.4.9

orientation = portrait
fullscreen = 0

# অনুমতি / Android permissions
android.permissions = INTERNET,ACCESS_NETWORK_STATE,ACCESS_FINE_LOCATION,ACCESS_COARSE_LOCATION

android.api = 34
# minapi 24 = Android 7.0 (2016)। 23 দিলে Python কম্পাইল হয় না — pwritev/preadv
# ফাংশনগুলো API 24 থেকে পাওয়া যায়।
android.minapi = 24
# p4a-র সুপারিশ করা NDK। পুরনো 25b দিলে নতুন Python-এর সঙ্গে মেলে না।
android.ndk = 28c

# প্রথম সফল বিল্ডের জন্য শুধু arm64 — সময় প্রায় অর্ধেক লাগে, আর ২০১৭-র পরের
# প্রায় সব ফোনই arm64। পুরনো ৩২-বিট ফোনও ধরতে চাইলে নিচের লাইনটা এভাবে করুন:
#   android.archs = arm64-v8a, armeabi-v7a
android.archs = arm64-v8a

android.allow_backup = True
android.accept_sdk_license = True

# আইকন ও স্প্ল্যাশ বসাতে চাইলে assets-এ ছবি রেখে নিচের দুটি লাইন খুলে দিন
# icon.filename = %(source.dir)s/assets/icon.png
# presplash.filename = %(source.dir)s/assets/presplash.png

[buildozer]
log_level = 2
warn_on_root = 0
