# SWM সমীক্ষা — অ্যান্ড্রয়েড অ্যাপ (Python / Kivy)

কঠিন বর্জ্য ব্যবস্থাপনা মাস্টার সমীক্ষার জন্য অ্যান্ড্রয়েড অ্যাপ।
হরিহরপাড়া উন্নয়ন ব্লক, মুর্শিদাবাদ।

সার্ভেয়ার কোড দিয়ে লগইন করে, নিজের গ্রাম পঞ্চায়েতের গ্রাম বেছে এন্ট্রি করবে —
তথ্য সরাসরি আপনার Google Sheet-এ গিয়ে জমা হবে। নেট না থাকলে এন্ট্রি ফোনে
জমা থাকে, নেট এলে নিজে থেকেই চলে যায়।

---

## ফাইলগুলো কী কাজ করে

| ফাইল | কাজ |
|---|---|
| `main.py` | অ্যাপের পর্দা — লগইন, হোম, এন্ট্রি ফর্ম |
| `api.py` | Google Apps Script-এর সঙ্গে যোগাযোগ |
| `storage.py` | ফোনে সেশন, অপেক্ষমাণ এন্ট্রি ও গ্রামের তালিকা রাখা |
| `config.py` | **API_URL এখানে বসাতে হবে**, রং ও ড্রপডাউনের তালিকা |
| অ্যাডমিন স্ক্রিন | ADMIN কোডে লগইন করলে হোম পাতায় "⚙ সার্ভেয়ার ব্যবস্থাপনা" আসে — সেখান থেকে সার্ভেয়ার তৈরি, GP ও গ্রাম অ্যাসাইন, কোড চালু/বন্ধ |
| `buildozer.spec` | APK তৈরির সেটিংস |
| `.github/workflows/build-apk.yml` | GitHub-এ নিজে থেকেই APK তৈরি |

---

## ধাপ ১ — স্প্রেডশিটের দিক

আগের `Code.gs`-এ `doPost` যোগ করা হয়েছে। নতুন `Code.gs` বসিয়ে
**Deploy → Manage deployments → Edit → New version** করুন
(Who has access অবশ্যই **Anyone**)। Web App URL কপি করুন।

`config.py` খুলে বসান:

```python
API_URL = "https://script.google.com/macros/s/XXXXXXXX/exec"
```

ওয়েব অ্যাপ আর মোবাইল অ্যাপ — দুটোই একই শিট, একই Surveyors ও Villages তালিকা
ব্যবহার করে। দুদিক থেকে এন্ট্রি করলেও সব এক `Responses` শীটেই জমা হবে।

---

## ধাপ ২ — APK তৈরি (সবচেয়ে সহজ পথ)

নিজের কম্পিউটারে কিছু বসাতে হবে না — GitHub-ই বানিয়ে দেবে।

1. github.com-এ একটা নতুন repository খুলুন (private রাখলেও চলবে)
2. এই ফোল্ডারের সব ফাইল সেখানে আপলোড করুন (`.github` ফোল্ডারসহ)
3. repo-র **Actions** ট্যাব → **Build APK** → **Run workflow**
4. ২০–৪০ মিনিট পরে ওই পাতার নিচে **Artifacts → swm-survey-apk** থেকে
   zip নামান, ভিতরে `.apk` ফাইল পাবেন

APK-টি WhatsApp বা পেনড্রাইভে সার্ভেয়ারদের দিন। ফোনে ইনস্টল করার সময়
"Install from unknown sources" অনুমতি দিতে হবে — Play Store-এ না থাকা
অ্যাপের ক্ষেত্রে এটাই স্বাভাবিক।

প্রথমবার তৈরি হতে সময় বেশি লাগে (Android SDK নামে)। পরের বার ক্যাশ থাকায়
অনেক তাড়াতাড়ি হয়।

### কম্পিউটারেই বানাতে চাইলে

Buildozer শুধু Linux-এ চলে। Windows-এ করতে হলে WSL2 (Ubuntu) দরকার:

```bash
sudo apt install -y git zip unzip openjdk-17-jdk python3-pip \
     autoconf libtool pkg-config zlib1g-dev libncurses-dev libffi-dev libssl-dev
pip install buildozer==1.5.0 cython==0.29.36
# বাংলা ফন্ট
mkdir -p assets && curl -L -o assets/NotoSansBengali-Regular.ttf \
  https://raw.githubusercontent.com/notofonts/bengali/main/fonts/NotoSansBengali/hinted/ttf/NotoSansBengali-Regular.ttf
buildozer -v android debug      # bin/ ফোল্ডারে APK পাবেন
```

---

## ধাপ ৩ — কম্পিউটারে পরীক্ষা (ঐচ্ছিক)

APK বানানোর আগে অ্যাপটা কম্পিউটারেই চালিয়ে দেখতে পারেন:

```bash
pip install kivy plyer
mkdir -p assets && curl -L -o assets/NotoSansBengali-Regular.ttf \
  https://raw.githubusercontent.com/notofonts/bengali/main/fonts/NotoSansBengali/hinted/ttf/NotoSansBengali-Regular.ttf
python main.py
```

ফন্ট ফাইল না থাকলে বাংলা লেখা বাক্সের মতো দেখাবে — অ্যাপ চলবে, কিন্তু পড়া যাবে না।

---

## বদলানোর দরকার হলে

- **নতুন ঘর যোগ করা** — `main.py`-র KV অংশে ঘরটা বসান, তারপর `save()`
  ফাংশনে `entry` ডিকশনারিতে যোগ করুন, আর Apps Script-এর `HEADERS` ও
  `saveEntry` সারিতে একই ক্রমে যোগ করুন
- **ড্রপডাউনের তালিকা** — `config.py`-তে (শ্রেণি, নিষ্পত্তির পদ্ধতি ইত্যাদি)
- **গ্রাম পঞ্চায়েত ও গ্রাম** — স্প্রেডশিটের `Surveyors` ও `Villages` শীটে,
  অথবা অ্যাপেই ADMIN কোডে ঢুকে সার্ভেয়ার ব্যবস্থাপনা স্ক্রিন থেকে
- **ভার্সন** — `buildozer.spec`-এ `version = 1.0` বদলে নতুন APK বানান

---

## মনে রাখার মতো

- Apps Script deployment-এ **Anyone** অ্যাক্সেস না দিলে অ্যাপ লগইন করতে পারবে না
- একই এন্ট্রি দুবার গেলে শিটে ডুপ্লিকেট হয় না (`Entry ID` দিয়ে যাচাই হয়)
- সার্ভেয়ার নিজের GP ছাড়া অন্য GP-তে এন্ট্রি করতে পারবে না — সার্ভারেও যাচাই হয়
- লোকেশন নেওয়ার জন্য ফোনে GPS অনুমতি চাইবে; না দিলেও এন্ট্রি হবে
