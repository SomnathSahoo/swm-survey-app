# -*- coding: utf-8 -*-
"""
Google Apps Script Web App-এর সঙ্গে কথা বলার অংশ।
Talks to the Apps Script Web App. Standard library only, so nothing
extra has to be bundled into the APK.
"""
import json
import ssl
import urllib.error
import urllib.request

import config

_CTX = ssl.create_default_context()


class ApiError(Exception):
    pass


def _post(payload, timeout=None):
    """Apps Script-এ POST করে JSON উত্তর ফেরত দেয়।"""
    url = config.API_URL
    if not url or "PASTE_YOUR" in url:
        raise ApiError("API_URL বসানো হয়নি · API_URL not configured")

    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={
            "Content-Type": "application/json",
            "User-Agent": "SWM-Survey-Android/1.0",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(
            req, timeout=timeout or config.HTTP_TIMEOUT_SEC, context=_CTX
        ) as resp:
            body = resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        raise ApiError("সার্ভার ত্রুটি · HTTP %s" % e.code)
    except urllib.error.URLError as e:
        raise ApiError("নেট সংযোগ নেই · %s" % getattr(e, "reason", e))
    except Exception as e:                                   # socket timeout ইত্যাদি
        raise ApiError("সংযোগ ব্যর্থ · %s" % e)

    try:
        return json.loads(body)
    except ValueError:
        # Apps Script অনুমতি না পেলে HTML লগইন পাতা ফেরত দেয়
        raise ApiError(
            "উত্তর বোঝা গেল না — Deployment-এ 'Anyone' অ্যাক্সেস দেওয়া আছে কি না দেখুন"
        )


def login(code, pin=""):
    """সার্ভেয়ার কোড যাচাই / verify a surveyor code."""
    return _post({"action": "login", "code": code, "pin": pin})


def get_villages(code):
    """GP অনুযায়ী গ্রামের তালিকা / GP-wise village list."""
    return _post({"action": "getVillages", "code": code})


def get_my_data(code):
    """সার্ভেয়ারের GP-র সারসংক্ষেপ / summary for the surveyor's GPs."""
    return _post({"action": "getMyData", "code": code})


def save_entry(entry):
    """একটি এন্ট্রি শিটে পাঠায় / push one entry to the sheet."""
    payload = dict(entry)
    payload["action"] = "saveEntry"
    return _post(payload)


# ── শুধু ADMIN-এর জন্য / admin only ──────────────────────────────
def admin_list(code):
    """সব সার্ভেয়ার, GP ও গ্রামের তালিকা / all surveyors, GPs and villages."""
    return _post({"action": "adminList", "code": code})


def admin_save(code, surveyor):
    """সার্ভেয়ার তৈরি বা সম্পাদনা / create or update a surveyor."""
    return _post({"action": "adminSave", "code": code, "surveyor": surveyor})


def admin_set_active(code, target, active):
    """কোড চালু বা বন্ধ করা / enable or disable a code."""
    return _post({"action": "adminSetActive", "code": code,
                  "target": target, "active": bool(active)})
