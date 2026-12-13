# -*- coding: utf-8 -*-
"""বিল্ড-টুলের দুটো পরিচিত সমস্যা সারায় / patches two known upstream bugs.

ব্যবহার / usage:
    python3 ci_fix_build.py buildozer
    python3 ci_fix_build.py p4a <path-to-pythonforandroid/build.py>

১. buildozer সবচেয়ে "নতুন" build-tools হিসেবে rc/alpha/beta সংস্করণ বেছে নেয়
   (যেমন 38.0.0rc1), যা sdkmanager ইনস্টল করতে পারে না — ফলে aidl মেলে না।

২. python-for-android নির্ভরশীল প্যাকেজ খোঁজার সময় Android-এর wheel বাছে,
   কিন্তু বসানোর সময় --platform না দেওয়ায় pip সেটি নিতে চায় না:
   "charset_normalizer-...-android_24_arm64_v8a.whl is not a supported wheel
   on this platform"।
"""
import importlib.util
import pathlib
import sys

BZ_GUARD = "if any(t in version for t in ('rc', 'alpha', 'beta')):"
BZ_OLD = "            build_tools_versions.append(parse(version))"
BZ_NEW = "            " + BZ_GUARD + "\n                continue\n" + BZ_OLD

P4A_GUARD = '--platform=" + _t'
P4A_OLD = """                "install -v --target '{0}' --no-deps -r requirements.txt\""""
P4A_NEW = """                "install -v --target '{0}' --no-deps " +
                " ".join(
                    "--platform=" + _t
                    for _t in PyProjectRecipe.get_wheel_platform_tags(
                        arch.arch, ctx
                    )
                ) + " -r requirements.txt\""""


def apply(path, guard, old, new, label):
    if path is None or not path.exists():
        print("পাওয়া গেল না / not found:", label, path, file=sys.stderr)
        return 1
    src = path.read_text()
    if guard in src:
        print("আগেই করা আছে / already patched:", label)
        return 0
    if old not in src:
        print("WARNING: খোঁজা অংশ নেই / pattern not found:", label, path,
              file=sys.stderr)
        return 1
    path.write_text(src.replace(old, new, 1))
    print("সারানো হল / patched:", label, "->", path)
    return 0


def find(module):
    try:
        spec = importlib.util.find_spec(module)
        if spec and spec.origin:
            return pathlib.Path(spec.origin)
    except Exception:
        pass
    return None


def main(argv):
    mode = argv[1] if len(argv) > 1 else "all"
    rc = 0
    if mode in ("buildozer", "all"):
        rc |= apply(find("buildozer.targets.android"),
                    BZ_GUARD, BZ_OLD, BZ_NEW, "buildozer build-tools")
    if mode in ("p4a", "all"):
        target = pathlib.Path(argv[2]) if len(argv) > 2 else find("pythonforandroid.build")
        rc |= apply(target, P4A_GUARD, P4A_OLD, P4A_NEW, "p4a pip platform tags")
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv))
