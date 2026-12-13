# -*- coding: utf-8 -*-
"""
ফোনের ভিতরে তথ্য রাখা — সেশন, অপেক্ষমাণ এন্ট্রি, গ্রামের তালিকা।
Local storage: session, pending entries, cached village list.
নেট না থাকলেও যাতে কাজ চলে, তাই সব কিছু ফোনেই জমা থাকে।
"""
import json
import os
import threading

_LOCK = threading.Lock()


def _base_dir():
    """অ্যান্ড্রয়েডে অ্যাপের নিজস্ব ফোল্ডার, কম্পিউটারে বর্তমান ফোল্ডার।"""
    try:
        from android.storage import app_storage_path  # type: ignore
        path = app_storage_path()
    except Exception:
        path = os.path.join(os.path.expanduser("~"), ".swm_survey")
    os.makedirs(path, exist_ok=True)
    return path


DATA_DIR = _base_dir()
SESSION_FILE = os.path.join(DATA_DIR, "session.json")
QUEUE_FILE = os.path.join(DATA_DIR, "queue.json")
VILLAGE_FILE = os.path.join(DATA_DIR, "villages.json")
LOG_FILE = os.path.join(DATA_DIR, "sent_log.json")


def _read(path, default):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def _write(path, value):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(value, f, ensure_ascii=False)
    os.replace(tmp, path)          # অর্ধেক লেখা ফাইল যাতে না থাকে


# ── সেশন / session ────────────────────────────────────────────
def get_session():
    return _read(SESSION_FILE, None)


def set_session(sess):
    with _LOCK:
        if sess is None:
            try:
                os.remove(SESSION_FILE)
            except OSError:
                pass
        else:
            _write(SESSION_FILE, sess)


# ── অপেক্ষমাণ এন্ট্রি / pending queue ──────────────────────────
def queue_all():
    return _read(QUEUE_FILE, [])


def queue_add(entry):
    with _LOCK:
        q = _read(QUEUE_FILE, [])
        q.append(entry)
        _write(QUEUE_FILE, q)
        return len(q)


def queue_remove(entry_id):
    with _LOCK:
        q = [e for e in _read(QUEUE_FILE, []) if e.get("entryId") != entry_id]
        _write(QUEUE_FILE, q)
        return len(q)


def queue_count():
    return len(queue_all())


# ── পাঠানো এন্ট্রির হিসাব / local log ──────────────────────────
def log_add(item):
    with _LOCK:
        lg = _read(LOG_FILE, [])
        lg.append(item)
        _write(LOG_FILE, lg[-500:])          # শেষ ৫০০টি রাখা হয়


def log_all():
    return _read(LOG_FILE, [])


def log_count_today(code, date_str):
    return len([e for e in log_all()
                if e.get("code") == code and e.get("date") == date_str])


# ── গ্রামের তালিকা / cached villages ──────────────────────────
def get_villages():
    return _read(VILLAGE_FILE, {})


def set_villages(by_gp):
    with _LOCK:
        _write(VILLAGE_FILE, by_gp or {})
