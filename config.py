# -*- coding: utf-8 -*-
"""
অ্যাপের সেটিংস / App settings
──────────────────────────────────────────────────────────────
API_URL — Apps Script Web App-এর URL এখানে বসান।
          Apps Script → Deploy → New deployment → Web app
          → Execute as: Me, Who has access: Anyone → Deploy
          → যে লিংকটা পাবেন সেটাই এখানে দিন।
"""

API_URL = "https://script.google.com/macros/s/AKfycbwgvl9aAE1bPrtkLAR25EVPsig5I94hWn061n1ONiCNs5LG8ViASPZ9i8JmXSR5i_28/exec"

APP_TITLE = "SWM সমীক্ষা · SWM Survey"
BLOCK_NAME = "হরিহরপাড়া উন্নয়ন ব্লক · Hariharpara Block"
DISTRICT = "মুর্শিদাবাদ · Murshidabad"

# নেট না থাকলে কত সেকেন্ড পরপর আবার পাঠানোর চেষ্টা হবে
SYNC_INTERVAL_SEC = 60
HTTP_TIMEOUT_SEC = 25

# রং / colours
PRIMARY = (0.122, 0.306, 0.475, 1)      # #1F4E79
PRIMARY_LIGHT = (0.173, 0.424, 0.659, 1)
BG = (0.933, 0.949, 0.965, 1)
CARD = (1, 1, 1, 1)
INK = (0.090, 0.125, 0.165, 1)
MUTED = (0.357, 0.420, 0.486, 1)
OK = (0.118, 0.478, 0.259, 1)
WARN = (0.604, 0.420, 0, 1)
ERR = (0.702, 0.149, 0.118, 1)

# বর্জ্য উৎপাদনকারীর শ্রেণি / waste generator categories
CATEGORIES = [
    "গৃহস্থালি · Household",
    "চায়ের দোকান · Tea stall",
    "খাবারসহ চায়ের দোকান / হোটেল · Eatery",
    "বিবাহ / অনুষ্ঠান ভবন · Marriage hall",
    "সবজি বাজার · Vegetable market",
    "মাংস / মাছের স্টল · Meat / fish stall",
    "মুদি ও খাদ্যসামগ্রীর দোকান · Grocery shop",
    "বিদ্যালয় / অফিস / ক্লিনিক · School / office / clinic",
    "ধর্মীয় প্রতিষ্ঠান · Religious institution",
    "বাল্ক বর্জ্য উৎপাদনকারী · Bulk waste generator",
    "অন্যান্য · Other",
]

SEGREGATION = ["হ্যাঁ · Yes", "আংশিক · Partly", "না · No"]
BINS = ["৪টি · 4", "২টি · 2", "১টি · 1", "নেই · None"]
DISPOSAL = [
    "খোলা জায়গায় ফেলা · Open dumping",
    "খোলা জায়গায় পোড়ানো · Open burning",
    "মাটিতে পুঁতে দেওয়া · Burying",
    "গৃহপালিত পশুকে খাওয়ানো · Fed to animals",
    "নিজস্ব কম্পোস্ট গর্ত · Own compost pit",
    "গ্রাম পঞ্চায়েতের সংগ্রহ · GP collection",
    "অন্যান্য · Other",
]
YES_NO = ["হ্যাঁ · Yes", "না · No"]
