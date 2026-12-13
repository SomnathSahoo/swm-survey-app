# -*- coding: utf-8 -*-
"""
কঠিন বর্জ্য ব্যবস্থাপনা — মাস্টার সমীক্ষা (অ্যান্ড্রয়েড অ্যাপ)
Solid Waste Management Master Survey — Android app
হরিহরপাড়া উন্নয়ন ব্লক, মুর্শিদাবাদ

কাজের ধারা / flow:
    লগইন (সার্ভেয়ার কোড) → হোম (নিজের GP-র হিসাব) → নতুন এন্ট্রি → Google Sheet
নেট না থাকলে এন্ট্রি ফোনে জমা থাকে, নেট এলে নিজে থেকেই চলে যায়।
"""
import datetime
import os
import threading
import uuid

from kivy.app import App
from kivy.clock import Clock, mainthread
from kivy.core.text import LabelBase, DEFAULT_FONT
from kivy.core.window import Window
from kivy.lang import Builder
from kivy.metrics import dp
from kivy.properties import BooleanProperty, StringProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.screenmanager import ScreenManager, Screen, SlideTransition
from kivy.uix.togglebutton import ToggleButton

import api
import config
import storage

# ── বাংলা ফন্ট / Bengali font ────────────────────────────────────
# আগে অ্যাপের সঙ্গে দেওয়া ফন্ট খোঁজে; না পেলে অ্যান্ড্রয়েডের নিজের বাংলা ফন্ট
# ব্যবহার করে (প্রায় সব ফোনেই থাকে)। তাই বিল্ডের সময় ফন্ট নামানো না গেলেও চলে।
_HERE = os.path.dirname(os.path.abspath(__file__))
_FONT_CANDIDATES = [
    os.path.join(_HERE, "assets", "NotoSansBengali-Regular.ttf"),
    "/system/fonts/NotoSansBengali-Regular.ttf",
    "/system/fonts/NotoSansBengaliUI-Regular.ttf",
    "/system/fonts/NotoSerifBengali-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansBengali-Regular.ttf",   # কম্পিউটারে পরীক্ষার জন্য
]
for _f in _FONT_CANDIDATES:
    if os.path.exists(_f):
        LabelBase.register(DEFAULT_FONT, _f)         # গোটা অ্যাপে বাংলা ফন্ট
        break

KV = r'''
#:import C config

<Lbl@Label>:
    color: C.INK
    size_hint_y: None
    height: self.texture_size[1] + dp(4)
    text_size: self.width, None
    halign: 'left'
    font_size: '15sp'

<Field@TextInput>:
    size_hint_y: None
    height: dp(46)
    multiline: False
    padding: [dp(12), dp(12), dp(12), dp(12)]
    background_color: 1, 1, 1, 1
    foreground_color: C.INK
    cursor_color: C.PRIMARY
    font_size: '16sp'
    write_tab: False

<Pick@Spinner>:
    size_hint_y: None
    height: dp(46)
    background_normal: ''
    background_color: 0.97, 0.98, 0.99, 1
    color: C.INK
    font_size: '15sp'
    sync_height: True

<Btn@Button>:
    size_hint_y: None
    height: dp(50)
    background_normal: ''
    background_color: C.PRIMARY
    color: 1, 1, 1, 1
    font_size: '17sp'

<GhostBtn@Button>:
    size_hint_y: None
    height: dp(44)
    background_normal: ''
    background_color: 0.91, 0.93, 0.96, 1
    color: C.PRIMARY
    font_size: '15sp'

<Card@BoxLayout>:
    orientation: 'vertical'
    size_hint_y: None
    height: self.minimum_height
    padding: dp(14)
    spacing: dp(9)
    canvas.before:
        Color:
            rgba: C.CARD
        RoundedRectangle:
            pos: self.pos
            size: self.size
            radius: [dp(14)]

<Header@BoxLayout>:
    size_hint_y: None
    height: dp(62)
    padding: [dp(14), dp(8)]
    canvas.before:
        Color:
            rgba: C.PRIMARY
        Rectangle:
            pos: self.pos
            size: self.size

# ───────────────────────── লগইন / LOGIN ─────────────────────────
<LoginScreen>:
    BoxLayout:
        orientation: 'vertical'
        canvas.before:
            Color:
                rgba: C.BG
            Rectangle:
                pos: self.pos
                size: self.size
        Header:
            BoxLayout:
                orientation: 'vertical'
                Label:
                    text: 'কঠিন বর্জ্য ব্যবস্থাপনা — মাস্টার সমীক্ষা'
                    color: 1, 1, 1, 1
                    font_size: '15sp'
                    text_size: self.width, None
                    halign: 'left'
                Label:
                    text: C.BLOCK_NAME
                    color: 1, 1, 1, 0.82
                    font_size: '11sp'
                    text_size: self.width, None
                    halign: 'left'
        ScrollView:
            BoxLayout:
                orientation: 'vertical'
                padding: dp(14)
                spacing: dp(12)
                size_hint_y: None
                height: self.minimum_height
                Card:
                    Label:
                        text: 'সার্ভেয়ার লগইন'
                        color: C.INK
                        bold: True
                        font_size: '19sp'
                        size_hint_y: None
                        height: dp(28)
                    Label:
                        text: 'Surveyor Login'
                        color: C.MUTED
                        font_size: '13sp'
                        size_hint_y: None
                        height: dp(20)
                    Lbl:
                        text: 'সার্ভেয়ার কোড · Surveyor Code'
                    Field:
                        id: code
                        hint_text: 'SV01'
                        on_text_validate: root.do_login()
                    Lbl:
                        text: 'পিন · PIN (যদি দেওয়া থাকে)'
                    Field:
                        id: pin
                        password: True
                        hint_text: '••••'
                        input_type: 'number'
                        on_text_validate: root.do_login()
                    Btn:
                        text: 'প্রবেশ করুন · Sign in'
                        on_release: root.do_login()
                    Label:
                        id: msg
                        text: ''
                        color: C.ERR
                        font_size: '13sp'
                        size_hint_y: None
                        height: self.texture_size[1] + dp(6)
                        text_size: self.width, None
                        halign: 'center'
                Label:
                    text: 'কোড না জানা থাকলে ব্লক অফিসে যোগাযোগ করুন\nIf you do not have a code, contact the Block Office'
                    color: C.MUTED
                    font_size: '12sp'
                    size_hint_y: None
                    height: dp(44)
                    halign: 'center'

# ───────────────────────── হোম / HOME ─────────────────────────
<HomeScreen>:
    BoxLayout:
        orientation: 'vertical'
        canvas.before:
            Color:
                rgba: C.BG
            Rectangle:
                pos: self.pos
                size: self.size
        Header:
            BoxLayout:
                orientation: 'vertical'
                Label:
                    text: root.who
                    color: 1, 1, 1, 1
                    font_size: '15sp'
                    text_size: self.width, None
                    halign: 'left'
                Label:
                    text: root.sub
                    color: 1, 1, 1, 0.82
                    font_size: '11sp'
                    text_size: self.width, None
                    halign: 'left'
            Button:
                text: 'লগআউট'
                size_hint_x: None
                width: dp(78)
                background_normal: ''
                background_color: 1, 1, 1, 0.18
                color: 1, 1, 1, 1
                font_size: '12sp'
                on_release: root.do_logout()
        ScrollView:
            BoxLayout:
                orientation: 'vertical'
                padding: dp(14)
                spacing: dp(12)
                size_hint_y: None
                height: self.minimum_height
                Card:
                    Label:
                        text: 'আমার গ্রাম পঞ্চায়েত · My Gram Panchayat'
                        color: C.PRIMARY
                        bold: True
                        font_size: '14sp'
                        size_hint_y: None
                        height: dp(24)
                        text_size: self.width, None
                        halign: 'left'
                    Label:
                        id: gpbox
                        text: 'তথ্য আনা হচ্ছে… · loading'
                        color: C.INK
                        font_size: '14sp'
                        size_hint_y: None
                        height: self.texture_size[1] + dp(8)
                        text_size: self.width, None
                        halign: 'left'
                Card:
                    Label:
                        text: 'সাম্প্রতিক এন্ট্রি · Recent entries'
                        color: C.PRIMARY
                        bold: True
                        font_size: '14sp'
                        size_hint_y: None
                        height: dp(24)
                        text_size: self.width, None
                        halign: 'left'
                    Label:
                        id: recent
                        text: '—'
                        color: C.INK
                        font_size: '13sp'
                        size_hint_y: None
                        height: self.texture_size[1] + dp(8)
                        text_size: self.width, None
                        halign: 'left'
                    GhostBtn:
                        text: 'রিফ্রেশ · Refresh'
                        on_release: root.refresh()
                    GhostBtn:
                        id: pendbtn
                        text: 'অপেক্ষমাণ এন্ট্রি পাঠান · Send pending'
                        on_release: root.flush_now()
                Card:
                    id: admincard
                    opacity: 1 if root.is_admin else 0
                    disabled: not root.is_admin
                    height: self.minimum_height if root.is_admin else 0
                    Label:
                        text: 'ব্লক অফিস · Block office'
                        color: C.PRIMARY
                        bold: True
                        font_size: '14sp'
                        size_hint_y: None
                        height: dp(24)
                        text_size: self.width, None
                        halign: 'left'
                    GhostBtn:
                        text: '⚙ সার্ভেয়ার ব্যবস্থাপনা · Manage surveyors'
                        on_release: root.open_admin()
        BoxLayout:
            size_hint_y: None
            height: dp(68)
            padding: dp(10)
            canvas.before:
                Color:
                    rgba: 1, 1, 1, 1
                Rectangle:
                    pos: self.pos
                    size: self.size
            Btn:
                text: '+ নতুন এন্ট্রি · New entry'
                on_release: root.open_form()

# ───────────────────────── ফর্ম / FORM ─────────────────────────
<FormScreen>:
    BoxLayout:
        orientation: 'vertical'
        canvas.before:
            Color:
                rgba: C.BG
            Rectangle:
                pos: self.pos
                size: self.size
        Header:
            Button:
                text: '←'
                size_hint_x: None
                width: dp(44)
                background_normal: ''
                background_color: 1, 1, 1, 0.18
                color: 1, 1, 1, 1
                on_release: root.go_back()
            Label:
                text: 'নতুন এন্ট্রি · New entry'
                color: 1, 1, 1, 1
                font_size: '16sp'
        ScrollView:
            BoxLayout:
                orientation: 'vertical'
                padding: dp(14)
                spacing: dp(12)
                size_hint_y: None
                height: self.minimum_height

                Card:
                    Label:
                        text: '১ · এলাকা · Area'
                        color: C.PRIMARY
                        bold: True
                        font_size: '14sp'
                        size_hint_y: None
                        height: dp(24)
                        text_size: self.width, None
                        halign: 'left'
                    Lbl:
                        text: 'গ্রাম পঞ্চায়েত * · Gram Panchayat'
                    Pick:
                        id: gp
                        text: '— বাছুন · Select —'
                        on_text: root.on_gp_change()
                    Lbl:
                        text: 'গ্রাম / মৌজা · Village / Mouza'
                    Pick:
                        id: village
                        text: '— বাছুন · Select —'
                        on_text: root.on_village_change()
                    Field:
                        id: village_other
                        hint_text: 'গ্রামের নাম লিখুন · type village name'
                        disabled: True
                        opacity: 0
                        size_hint_y: None
                        height: 0
                    Lbl:
                        text: 'ওয়ার্ড / সংসদ নং · Ward No.'
                    Field:
                        id: ward
                        input_type: 'number'
                    Lbl:
                        text: 'সার্ভের তারিখ · Survey Date (YYYY-MM-DD)'
                    Field:
                        id: sdate

                Card:
                    Label:
                        text: '২ · বর্জ্য উৎপাদনকারী · Waste Generator'
                        color: C.PRIMARY
                        bold: True
                        font_size: '14sp'
                        size_hint_y: None
                        height: dp(24)
                        text_size: self.width, None
                        halign: 'left'
                    Lbl:
                        text: 'শ্রেণি * · Category'
                    Pick:
                        id: category
                        text: '— বাছুন · Select —'
                    Lbl:
                        text: 'পরিবার / প্রতিষ্ঠানের নাম · Household / Institution'
                    Field:
                        id: hhname
                    Lbl:
                        text: 'প্রধান / মালিকের নাম · Head / Owner'
                    Field:
                        id: headname
                    Lbl:
                        text: 'মোবাইল নং · Mobile'
                    Field:
                        id: mobile
                        input_type: 'number'
                    Lbl:
                        text: 'সদস্য সংখ্যা · Family members'
                    Field:
                        id: members
                        input_type: 'number'

                Card:
                    Label:
                        text: '৩ · দৈনিক বর্জ্য (কেজি) · Daily waste (kg)'
                        color: C.PRIMARY
                        bold: True
                        font_size: '14sp'
                        size_hint_y: None
                        height: dp(24)
                        text_size: self.width, None
                        halign: 'left'
                    Lbl:
                        text: 'ভিজে · Wet'
                    Field:
                        id: wet
                        input_type: 'number'
                        on_text: root.recalc()
                    Lbl:
                        text: 'শুকনো · Dry'
                    Field:
                        id: dry
                        input_type: 'number'
                        on_text: root.recalc()
                    Lbl:
                        text: 'স্যানিটারি · Sanitary'
                    Field:
                        id: sanitary
                        input_type: 'number'
                        on_text: root.recalc()
                    Lbl:
                        text: 'বিশেষ যত্ন · Special care'
                    Field:
                        id: special
                        input_type: 'number'
                        on_text: root.recalc()
                    Label:
                        id: total
                        text: 'মোট · Total: 0.00 kg/day'
                        color: C.OK
                        bold: True
                        font_size: '15sp'
                        size_hint_y: None
                        height: dp(34)

                Card:
                    Label:
                        text: '৪ · বর্তমান অভ্যাস · Present practice'
                        color: C.PRIMARY
                        bold: True
                        font_size: '14sp'
                        size_hint_y: None
                        height: dp(24)
                        text_size: self.width, None
                        halign: 'left'
                    Lbl:
                        text: 'উৎসে পৃথকীকরণ? · Segregation'
                    Pick:
                        id: segregation
                        text: '—'
                    Lbl:
                        text: 'বাড়িতে পাত্র · Bins at home'
                    Pick:
                        id: bins
                        text: '—'
                    Lbl:
                        text: 'নিষ্পত্তির পদ্ধতি · Disposal method'
                    Pick:
                        id: disposal
                        text: '—'
                    Lbl:
                        text: 'মাশুল দিতে রাজি? · Willing to pay'
                    Pick:
                        id: willing
                        text: '—'
                    Lbl:
                        text: 'কত টাকা / মাস · Amount (Rs/month)'
                    Field:
                        id: amount
                        input_type: 'number'
                    Lbl:
                        text: 'কাছাকাছি GVP? · Garbage vulnerable point'
                    Pick:
                        id: gvp
                        text: '—'
                    Lbl:
                        text: 'মন্তব্য · Remarks'
                    Field:
                        id: remarks
                    GhostBtn:
                        id: geobtn
                        text: '📍 লোকেশন নিন · Get location'
                        on_release: root.get_location()

        BoxLayout:
            size_hint_y: None
            height: dp(68)
            padding: dp(10)
            spacing: dp(10)
            canvas.before:
                Color:
                    rgba: 1, 1, 1, 1
                Rectangle:
                    pos: self.pos
                    size: self.size
            GhostBtn:
                text: 'মুছুন · Clear'
                size_hint_x: 0.4
                height: dp(50)
                on_release: root.clear_form()
            Btn:
                text: 'সেভ করুন · Save'
                on_release: root.save()

# ───────────────── অ্যাডমিন: তালিকা / ADMIN LIST ─────────────────
<AdminScreen>:
    BoxLayout:
        orientation: 'vertical'
        canvas.before:
            Color:
                rgba: C.BG
            Rectangle:
                pos: self.pos
                size: self.size
        Header:
            Button:
                text: '←'
                size_hint_x: None
                width: dp(44)
                background_normal: ''
                background_color: 1, 1, 1, 0.18
                color: 1, 1, 1, 1
                on_release: root.go_back()
            Label:
                text: 'সার্ভেয়ার ব্যবস্থাপনা · Surveyors'
                color: 1, 1, 1, 1
                font_size: '15sp'
        ScrollView:
            BoxLayout:
                orientation: 'vertical'
                padding: dp(14)
                spacing: dp(10)
                size_hint_y: None
                height: self.minimum_height
                Card:
                    BoxLayout:
                        id: rows
                        orientation: 'vertical'
                        size_hint_y: None
                        height: self.minimum_height
                        spacing: dp(2)
        BoxLayout:
            size_hint_y: None
            height: dp(68)
            padding: dp(10)
            canvas.before:
                Color:
                    rgba: 1, 1, 1, 1
                Rectangle:
                    pos: self.pos
                    size: self.size
            Btn:
                text: '+ নতুন সার্ভেয়ার · Add surveyor'
                on_release: root.new_surveyor()

# ───────────────── অ্যাডমিন: সম্পাদনা / ADMIN EDIT ─────────────────
<AdminEditScreen>:
    BoxLayout:
        orientation: 'vertical'
        canvas.before:
            Color:
                rgba: C.BG
            Rectangle:
                pos: self.pos
                size: self.size
        Header:
            Button:
                text: '←'
                size_hint_x: None
                width: dp(44)
                background_normal: ''
                background_color: 1, 1, 1, 0.18
                color: 1, 1, 1, 1
                on_release: root.go_back()
            Label:
                id: title
                text: 'নতুন সার্ভেয়ার · New surveyor'
                color: 1, 1, 1, 1
                font_size: '15sp'
        ScrollView:
            BoxLayout:
                orientation: 'vertical'
                padding: dp(14)
                spacing: dp(12)
                size_hint_y: None
                height: self.minimum_height
                Card:
                    Lbl:
                        text: 'কোড * · Code'
                    Field:
                        id: code
                        hint_text: 'SV11'
                    Lbl:
                        text: 'নাম · Name'
                    Field:
                        id: name
                    Lbl:
                        text: 'মোবাইল · Mobile'
                    Field:
                        id: mobile
                        input_type: 'number'
                    Lbl:
                        text: 'পিন · PIN (খালি রাখলে লাগবে না)'
                    Field:
                        id: pin
                        input_type: 'number'
                    Lbl:
                        text: 'অবস্থা · Status'
                    Pick:
                        id: active
                        text: 'সক্রিয় · Active'
                        values: ['সক্রিয় · Active', 'বন্ধ · Inactive']
                Card:
                    Label:
                        text: 'গ্রাম পঞ্চায়েত · Assign Gram Panchayat'
                        color: C.PRIMARY
                        bold: True
                        font_size: '14sp'
                        size_hint_y: None
                        height: dp(24)
                        text_size: self.width, None
                        halign: 'left'
                    BoxLayout:
                        id: gpbox
                        orientation: 'vertical'
                        size_hint_y: None
                        height: self.minimum_height
                        spacing: dp(5)
                Card:
                    Label:
                        text: 'গ্রাম · Assign villages'
                        color: C.PRIMARY
                        bold: True
                        font_size: '14sp'
                        size_hint_y: None
                        height: dp(24)
                        text_size: self.width, None
                        halign: 'left'
                    Label:
                        text: 'খালি রাখলে ওই GP-র সব গ্রাম পাবে · leave empty for all'
                        color: C.MUTED
                        font_size: '12sp'
                        size_hint_y: None
                        height: dp(20)
                        text_size: self.width, None
                        halign: 'left'
                    BoxLayout:
                        id: vilbox
                        orientation: 'vertical'
                        size_hint_y: None
                        height: self.minimum_height
                        spacing: dp(5)
        BoxLayout:
            size_hint_y: None
            height: dp(68)
            padding: dp(10)
            spacing: dp(10)
            canvas.before:
                Color:
                    rgba: 1, 1, 1, 1
                Rectangle:
                    pos: self.pos
                    size: self.size
            GhostBtn:
                text: 'বাতিল · Cancel'
                size_hint_x: 0.4
                height: dp(50)
                on_release: root.go_back()
            Btn:
                text: 'সেভ করুন · Save'
                on_release: root.save()
'''

OTHER_VILLAGE = "অন্যান্য · Other"
SELECT = "— বাছুন · Select —"


def today_str():
    return datetime.date.today().strftime("%Y-%m-%d")


def toast(text):
    """ছোট বার্তা / small message at the bottom."""
    try:
        from kivy.uix.label import Label
        from kivy.uix.modalview import ModalView
        mv = ModalView(size_hint=(0.86, None), height=dp(64),
                       background_color=(0, 0, 0, 0.82), auto_dismiss=True)
        mv.add_widget(Label(text=text, font_size="14sp"))
        mv.open()
        Clock.schedule_once(lambda *_: mv.dismiss(), 2.4)
    except Exception:
        print(text)


class LoginScreen(Screen):
    def do_login(self):
        code = self.ids.code.text.strip()
        pin = self.ids.pin.text.strip()
        if not code:
            self.ids.msg.text = "কোড দিন · Enter your code"
            return
        self.ids.msg.color = config.MUTED
        self.ids.msg.text = "দেখা হচ্ছে… · checking"
        threading.Thread(target=self._worker, args=(code, pin), daemon=True).start()

    def _worker(self, code, pin):
        try:
            res = api.login(code, pin)
        except api.ApiError as e:
            self._done(None, str(e))
            return
        if res.get("ok"):
            self._done(res, "")
        else:
            self._done(None, res.get("msg") or "লগইন হয়নি · Sign-in failed")

    @mainthread
    def _done(self, res, err):
        if err:
            self.ids.msg.color = config.ERR
            self.ids.msg.text = err
            return
        storage.set_session({"code": res["code"], "name": res.get("name", res["code"]),
                             "gps": res.get("gps", []),
                             "isAdmin": bool(res.get("isAdmin"))})
        self.ids.msg.text = ""
        self.ids.pin.text = ""
        App.get_running_app().go_home()


class HomeScreen(Screen):
    who = StringProperty("")
    sub = StringProperty("")
    is_admin = BooleanProperty(False)

    def on_pre_enter(self, *a):
        s = storage.get_session() or {}
        self.who = s.get("name", "—")
        self.sub = "কোড · Code: %s" % s.get("code", "—")
        self.is_admin = bool(s.get("isAdmin"))
        self.update_pending()
        self.show_local()
        self.refresh()

    def update_pending(self):
        n = storage.queue_count()
        btn = self.ids.pendbtn
        btn.text = ("অপেক্ষমাণ %d টি পাঠান · Send %d pending" % (n, n)) if n else \
                   "সব এন্ট্রি পাঠানো হয়েছে · All sent"
        btn.disabled = (n == 0)

    def show_local(self):
        """নেট না থাকলেও ফোনের হিসাব দেখায়।"""
        s = storage.get_session() or {}
        rows = [e for e in storage.log_all() if e.get("code") == s.get("code")]
        today = len([e for e in rows if e.get("date") == today_str()])
        self.ids.gpbox.text = "\n".join(
            "• %s" % g for g in s.get("gps", [])) or "—"
        lines = ["আজ · Today: %d      আমার মোট · My total: %d" % (today, len(rows))]
        for e in reversed(rows[-8:]):
            lines.append("· %s — %s (%s)" % (
                e.get("name") or e.get("category", ""),
                e.get("gp", "").split(" (")[0], e.get("date", "")))
        self.ids.recent.text = "\n".join(lines)

    def refresh(self):
        s = storage.get_session()
        if not s:
            return
        threading.Thread(target=self._worker, args=(s["code"],), daemon=True).start()

    def _worker(self, code):
        try:
            data = api.get_my_data(code)
        except api.ApiError:
            return
        try:
            vil = api.get_villages(code)
            if vil.get("ok"):
                storage.set_villages(vil.get("byGp", {}))
        except api.ApiError:
            pass
        if data.get("ok"):
            self._render(data)

    @mainthread
    def _render(self, d):
        cards = []
        for c in d.get("cards", []):
            cards.append(
                "• %s\n   এন্ট্রি · Entries: %d   |   %0.0f কেজি/দিন   |   আমার · Mine: %d\n"
                "   ভিজে %0.0f · শুকনো %0.0f · স্যানিটারি %0.0f · বিশেষ %0.0f"
                % (c["gp"], c["count"], c["total"], c["mine"],
                   c["wet"], c["dry"], c["san"], c["spc"]))
        self.ids.gpbox.text = "\n".join(cards) or "—"
        lines = ["আজ · Today: %d      আমার মোট · My total: %d"
                 % (d.get("today", 0), d.get("mine", 0))]
        for e in d.get("recent", [])[:8]:
            lines.append("· %s — %s (%s)%s" % (
                e.get("name") or e.get("category", ""),
                str(e.get("gp", "")).split(" (")[0], e.get("date", ""),
                "  ✓" if e.get("mine") else ""))
        self.ids.recent.text = "\n".join(lines)
        self.update_pending()

    def flush_now(self):
        App.get_running_app().flush(show=True)

    def open_form(self):
        App.get_running_app().go_form()

    def open_admin(self):
        App.get_running_app().go_admin()

    def do_logout(self):
        storage.set_session(None)
        App.get_running_app().go_login()


class FormScreen(Screen):
    def on_pre_enter(self, *a):
        s = storage.get_session() or {}
        gps = s.get("gps", [])
        self.ids.gp.values = gps
        if len(gps) == 1:
            self.ids.gp.text = gps[0]
        elif self.ids.gp.text not in gps:
            self.ids.gp.text = SELECT
        self.ids.category.values = config.CATEGORIES
        self.ids.segregation.values = config.SEGREGATION
        self.ids.bins.values = config.BINS
        self.ids.disposal.values = config.DISPOSAL
        self.ids.willing.values = config.YES_NO
        self.ids.gvp.values = config.YES_NO
        if not self.ids.sdate.text:
            self.ids.sdate.text = today_str()
        self.fill_villages()
        self._geo = ("", "")

    # ── গ্রামের তালিকা / villages ───────────────────────────────
    def fill_villages(self):
        by_gp = storage.get_villages() or {}
        gp = self.ids.gp.text
        items = by_gp.get(gp, []) if gp and gp != SELECT else []
        self._village_wards = {x["v"]: x.get("w", "") for x in items}
        names = [x["v"] for x in items] + [OTHER_VILLAGE]
        self.ids.village.values = names
        if self.ids.village.text not in names:
            self.ids.village.text = SELECT

    def on_gp_change(self):
        if self.ids.village.text != SELECT:
            self.ids.village.text = SELECT
        self.fill_villages()

    def on_village_change(self):
        other = (self.ids.village.text == OTHER_VILLAGE)
        f = self.ids.village_other
        f.disabled = not other
        f.opacity = 1 if other else 0
        f.height = dp(46) if other else 0
        if not other:
            w = getattr(self, "_village_wards", {}).get(self.ids.village.text, "")
            if w and not self.ids.ward.text:
                self.ids.ward.text = str(w)

    def village_value(self):
        if self.ids.village.text == OTHER_VILLAGE:
            return self.ids.village_other.text.strip()
        return "" if self.ids.village.text == SELECT else self.ids.village.text

    # ── মোট / running total ────────────────────────────────────
    def recalc(self):
        t = 0.0
        for k in ("wet", "dry", "sanitary", "special"):
            try:
                t += float(self.ids[k].text or 0)
            except ValueError:
                pass
        self.ids.total.text = "মোট · Total: %0.2f kg/day" % t
        return t

    # ── লোকেশন / GPS ──────────────────────────────────────────
    def get_location(self):
        self.ids.geobtn.text = "নেওয়া হচ্ছে… · getting"
        try:
            from plyer import gps

            def on_loc(**kw):
                self._geo = ("%.6f" % kw.get("lat", 0), "%.6f" % kw.get("lon", 0))
                self._geo_done()
                try:
                    gps.stop()
                except Exception:
                    pass

            gps.configure(on_location=on_loc, on_status=lambda *a: None)
            gps.start(minTime=1000, minDistance=0)
            Clock.schedule_once(lambda *_: self._geo_timeout(), 15)
        except Exception:
            self.ids.geobtn.text = "লোকেশন পাওয়া যায়নি · unavailable"

    @mainthread
    def _geo_done(self):
        self.ids.geobtn.text = "📍 %s, %s" % self._geo

    def _geo_timeout(self):
        if not self._geo[0]:
            self.ids.geobtn.text = "লোকেশন পাওয়া যায়নি · not available"

    # ── সেভ / save ────────────────────────────────────────────
    def save(self):
        s = storage.get_session() or {}
        gp = self.ids.gp.text
        if not gp or gp == SELECT:
            toast("গ্রাম পঞ্চায়েত বাছুন · Select GP")
            return
        if self.ids.category.text in ("", SELECT):
            toast("শ্রেণি বাছুন · Select category")
            return
        total = self.recalc()
        entry = {
            "entryId": "E%s" % uuid.uuid4().hex[:12],
            "code": s.get("code", ""),
            "surveyDate": self.ids.sdate.text.strip() or today_str(),
            "gp": gp,
            "ward": self.ids.ward.text.strip(),
            "mouza": self.village_value(),
            "category": self.ids.category.text,
            "hhName": self.ids.hhname.text.strip(),
            "headName": self.ids.headname.text.strip(),
            "mobile": self.ids.mobile.text.strip(),
            "members": self.ids.members.text.strip(),
            "wet": self.ids.wet.text.strip(),
            "dry": self.ids.dry.text.strip(),
            "sanitary": self.ids.sanitary.text.strip(),
            "special": self.ids.special.text.strip(),
            "segregation": "" if self.ids.segregation.text == "—" else self.ids.segregation.text,
            "bins": "" if self.ids.bins.text == "—" else self.ids.bins.text,
            "disposal": "" if self.ids.disposal.text == "—" else self.ids.disposal.text,
            "willingPay": "" if self.ids.willing.text == "—" else self.ids.willing.text,
            "amount": self.ids.amount.text.strip(),
            "gvp": "" if self.ids.gvp.text == "—" else self.ids.gvp.text,
            "remarks": self.ids.remarks.text.strip(),
            "lat": self._geo[0], "lng": self._geo[1],
        }
        storage.queue_add(entry)
        storage.log_add({"entryId": entry["entryId"], "code": entry["code"],
                         "name": entry["hhName"] or entry["headName"],
                         "gp": entry["gp"], "category": entry["category"],
                         "date": entry["surveyDate"], "total": total})
        toast("ফোনে রাখা হল, পাঠানো হচ্ছে… · saved")
        App.get_running_app().flush(show=False)
        self.clear_form(keep_area=True)

    def clear_form(self, keep_area=False):
        for k in ("hhname", "headname", "mobile", "members", "wet", "dry",
                  "sanitary", "special", "amount", "remarks"):
            self.ids[k].text = ""
        for k in ("category", "segregation", "bins", "disposal", "willing", "gvp"):
            self.ids[k].text = "—" if k != "category" else SELECT
        if not keep_area:
            self.ids.ward.text = ""
            self.ids.village.text = SELECT
            self.ids.village_other.text = ""
            self.on_village_change()
        self._geo = ("", "")
        self.ids.geobtn.text = "📍 লোকেশন নিন · Get location"
        self.recalc()

    def go_back(self):
        App.get_running_app().go_home()


class AdminScreen(Screen):
    """সার্ভেয়ারের তালিকা — শুধু ADMIN কোডে খোলে।"""

    def on_pre_enter(self, *a):
        self.ids.rows.clear_widgets()
        self.ids.rows.add_widget(Label(text="তালিকা আনা হচ্ছে… · loading",
                                       color=config.MUTED, font_size="14sp",
                                       size_hint_y=None, height=dp(40)))
        s = storage.get_session() or {}
        threading.Thread(target=self._worker, args=(s.get("code", ""),),
                         daemon=True).start()

    def _worker(self, code):
        try:
            data = api.admin_list(code)
        except api.ApiError as e:
            self._render({"ok": False, "msg": str(e)})
            return
        self._render(data)

    @mainthread
    def _render(self, data):
        box = self.ids.rows
        box.clear_widgets()
        if not data.get("ok"):
            box.add_widget(Label(text=data.get("msg", "আনা গেল না · failed"),
                                 color=config.ERR, font_size="14sp",
                                 size_hint_y=None, height=dp(40)))
            return
        app = App.get_running_app()
        app.admin_data = data
        for row in data.get("rows", []):
            box.add_widget(self._row_widget(row))

    def _row_widget(self, row):
        line = BoxLayout(size_hint_y=None, height=dp(58), spacing=dp(6))
        gp = row.get("gpRaw", "")
        gp_txt = "সব GP · All" if gp.upper() == "ALL" else ", ".join(
            p.strip().split(" (")[0] for p in gp.split(",") if p.strip())
        vil = row.get("vilRaw", "")
        if vil:
            gp_txt += " · গ্রাম %d টি" % len([v for v in vil.split(",") if v.strip()])
        info = BoxLayout(orientation="vertical")
        info.add_widget(Label(
            text="[b]%s[/b]%s" % (row.get("code", ""),
                                  "" if row.get("active") else "  (বন্ধ)"),
            markup=True, color=config.INK, font_size="15sp",
            halign="left", valign="bottom",
            text_size=(dp(170), None), size_hint_y=0.5))
        info.add_widget(Label(
            text="%s — %s" % (row.get("name") or "নাম নেই", gp_txt),
            color=config.MUTED, font_size="12sp", halign="left", valign="top",
            shorten=True, text_size=(dp(170), None), size_hint_y=0.5))
        line.add_widget(info)

        edit = Button(text="সম্পাদনা", size_hint_x=None, width=dp(86),
                      background_normal="", background_color=(0.91, 0.93, 0.96, 1),
                      color=config.PRIMARY, font_size="13sp")
        edit.bind(on_release=lambda *_: App.get_running_app().go_admin_edit(row))
        line.add_widget(edit)

        if not row.get("isAdmin"):
            tog = Button(text="চালু" if not row.get("active") else "বন্ধ",
                         size_hint_x=None, width=dp(58),
                         background_normal="", background_color=(0.91, 0.93, 0.96, 1),
                         color=config.PRIMARY, font_size="13sp")
            tog.bind(on_release=lambda *_: self.toggle(row))
            line.add_widget(tog)
        return line

    def toggle(self, row):
        s = storage.get_session() or {}
        nxt = not row.get("active")
        threading.Thread(target=self._toggle_worker,
                         args=(s.get("code", ""), row.get("code"), nxt),
                         daemon=True).start()

    def _toggle_worker(self, code, target, nxt):
        try:
            res = api.admin_set_active(code, target, nxt)
        except api.ApiError as e:
            res = {"ok": False, "msg": str(e)}
        self._toggle_done(res, nxt)

    @mainthread
    def _toggle_done(self, res, nxt):
        if res.get("ok"):
            toast("চালু হল · enabled" if nxt else "বন্ধ হল · disabled")
            self.on_pre_enter()
        else:
            toast(res.get("msg", "হয়নি · failed"))

    def new_surveyor(self):
        App.get_running_app().go_admin_edit(None)

    def go_back(self):
        App.get_running_app().go_home()


class AdminEditScreen(Screen):
    """সার্ভেয়ার তৈরি বা সম্পাদনা — GP ও গ্রাম অ্যাসাইন করা হয় এখানে।"""

    def on_pre_enter(self, *a):
        app = App.get_running_app()
        row = app.admin_editing or {}
        self.is_new = not bool(row.get("code"))
        self.old_code = row.get("code", "")
        self.ids.title.text = ("নতুন সার্ভেয়ার · New surveyor" if self.is_new
                               else "সম্পাদনা · Edit %s" % self.old_code)
        self.ids.code.text = row.get("code", "")
        self.ids.name.text = row.get("name", "")
        self.ids.mobile.text = row.get("mobile", "")
        self.ids.pin.text = row.get("pin", "")
        self.ids.active.text = "সক্রিয় · Active" if row.get("active", True) else "বন্ধ · Inactive"

        data = app.admin_data or {}
        self.gp_list = data.get("gpList", [])
        self.villages = data.get("villages", {})
        gp_raw = row.get("gpRaw", "")
        self.all_gp = (gp_raw.upper() == "ALL")
        picked = [] if self.all_gp else [p.strip() for p in gp_raw.split(",") if p.strip()]
        self.picked_villages = [v.strip() for v in row.get("vilRaw", "").split(",") if v.strip()]
        self._build_gp(picked)
        self._build_villages()

    # ── GP বাছাই / GP toggles ────────────────────────────────
    def _build_gp(self, picked):
        box = self.ids.gpbox
        box.clear_widgets()
        self.gp_btns = {}
        self.all_btn = ToggleButton(
            text="সব GP · All", size_hint_y=None, height=dp(42),
            state="down" if self.all_gp else "normal",
            background_normal="", background_down="",
            background_color=(0.89, 0.93, 0.98, 1), color=config.PRIMARY,
            font_size="14sp")
        self.all_btn.bind(on_release=lambda *_: self._on_all())
        box.add_widget(self.all_btn)
        for gp in self.gp_list:
            b = ToggleButton(
                text=gp.split(" (")[0], size_hint_y=None, height=dp(42),
                state="down" if gp in picked else "normal",
                background_normal="", background_down="",
                background_color=(0.96, 0.97, 0.99, 1), color=config.INK,
                font_size="14sp", disabled=self.all_gp)
            b.bind(on_release=lambda *_: self._build_villages())
            self.gp_btns[gp] = b
            box.add_widget(b)
        self._paint()

    def _on_all(self):
        self.all_gp = (self.all_btn.state == "down")
        for b in self.gp_btns.values():
            b.disabled = self.all_gp
            if self.all_gp:
                b.state = "normal"
        self._paint()
        self._build_villages()

    def _paint(self):
        """বাছা বোতাম নীল, বাকিগুলো সাদা।"""
        self.all_btn.background_color = ((0.78, 0.87, 0.96, 1) if self.all_btn.state == "down"
                                         else (0.96, 0.97, 0.99, 1))
        for b in self.gp_btns.values():
            b.background_color = ((0.78, 0.87, 0.96, 1) if b.state == "down"
                                  else (0.96, 0.97, 0.99, 1))

    def picked_gps(self):
        if self.all_btn.state == "down":
            return list(self.gp_list)
        return [g for g, b in self.gp_btns.items() if b.state == "down"]

    # ── গ্রাম বাছাই / village toggles ────────────────────────
    def _build_villages(self):
        self._paint()
        box = self.ids.vilbox
        box.clear_widgets()
        self.vil_btns = {}
        if self.all_btn.state == "down":
            box.add_widget(Label(text="সব GP বাছা হয়েছে — সব গ্রাম পাবে",
                                 color=config.MUTED, font_size="13sp",
                                 size_hint_y=None, height=dp(32)))
            return
        gps = self.picked_gps()
        if not gps:
            box.add_widget(Label(text="আগে গ্রাম পঞ্চায়েত বাছুন · select a GP first",
                                 color=config.MUTED, font_size="13sp",
                                 size_hint_y=None, height=dp(32)))
            return
        for gp in gps:
            names = self.villages.get(gp, [])
            if names and isinstance(names[0], dict):
                names = [x.get("v", "") for x in names]
            box.add_widget(Label(text=gp.split(" (")[0], color=config.PRIMARY,
                                 bold=True, font_size="13sp", halign="left",
                                 text_size=(dp(260), None),
                                 size_hint_y=None, height=dp(26)))
            if not names:
                box.add_widget(Label(text="Villages শীটে এই GP-র গ্রাম নেই",
                                     color=config.MUTED, font_size="12sp",
                                     halign="left", text_size=(dp(260), None),
                                     size_hint_y=None, height=dp(24)))
                continue
            for v in names:
                on = v in self.picked_villages
                b = ToggleButton(text=v, size_hint_y=None, height=dp(40),
                                 state="down" if on else "normal",
                                 background_normal="", background_down="",
                                 background_color=((0.78, 0.87, 0.96, 1) if on
                                                   else (0.96, 0.97, 0.99, 1)),
                                 color=config.INK, font_size="13.5sp")
                b.bind(on_release=lambda btn: setattr(
                    btn, "background_color",
                    (0.78, 0.87, 0.96, 1) if btn.state == "down" else (0.96, 0.97, 0.99, 1)))
                self.vil_btns[v] = b
                box.add_widget(b)

    def picked_vils(self):
        return [v for v, b in self.vil_btns.items() if b.state == "down"]

    # ── সেভ / save ───────────────────────────────────────────
    def save(self):
        code = self.ids.code.text.strip().upper()
        if not code:
            toast("কোড দিন · enter a code"); return
        if not all(c.isalnum() or c in "-_" for c in code) or not 2 <= len(code) <= 12:
            toast("কোডে শুধু ইংরেজি অক্ষর ও সংখ্যা · A–Z, 0–9 only"); return
        all_gp = (self.all_btn.state == "down")
        gps = "ALL" if all_gp else ", ".join(self.picked_gps())
        if not gps:
            toast("অন্তত একটি GP বাছুন · pick at least one GP"); return
        payload = {
            "oldCode": "" if self.is_new else self.old_code,
            "code": code,
            "name": self.ids.name.text.strip(),
            "mobile": self.ids.mobile.text.strip(),
            "pin": self.ids.pin.text.strip(),
            "gpRaw": gps,
            "vilRaw": "" if all_gp else ", ".join(self.picked_vils()),
            "active": self.ids.active.text.startswith("সক্রিয়"),
        }
        s = storage.get_session() or {}
        toast("সেভ হচ্ছে… · saving")
        threading.Thread(target=self._save_worker,
                         args=(s.get("code", ""), payload), daemon=True).start()

    def _save_worker(self, code, payload):
        try:
            res = api.admin_save(code, payload)
        except api.ApiError as e:
            res = {"ok": False, "msg": str(e)}
        self._save_done(res)

    @mainthread
    def _save_done(self, res):
        if res.get("ok"):
            toast("নতুন সার্ভেয়ার যোগ হয়েছে ✓" if res.get("created")
                  else "বদল সেভ হয়েছে ✓")
            App.get_running_app().go_admin()
        else:
            toast(res.get("msg", "সেভ হয়নি · not saved"))

    def go_back(self):
        App.get_running_app().go_admin()


class Root(ScreenManager):
    pass


class SWMApp(App):
    title = config.APP_TITLE
    admin_data = None        # adminList থেকে পাওয়া তালিকা
    admin_editing = None     # যে সার্ভেয়ারকে সম্পাদনা করা হচ্ছে

    def build(self):
        Window.softinput_mode = "below_target"      # কীবোর্ড যেন ঘর ঢেকে না দেয়
        Builder.load_string(KV)
        self.sm = Root(transition=SlideTransition(duration=0.18))
        self.sm.add_widget(LoginScreen(name="login"))
        self.sm.add_widget(HomeScreen(name="home"))
        self.sm.add_widget(FormScreen(name="form"))
        self.sm.add_widget(AdminScreen(name="admin"))
        self.sm.add_widget(AdminEditScreen(name="adminedit"))
        self.sm.current = "home" if storage.get_session() else "login"
        Clock.schedule_interval(lambda *_: self.flush(show=False),
                                config.SYNC_INTERVAL_SEC)
        return self.sm

    # ── স্ক্রিন বদল / navigation ───────────────────────────────
    def go_home(self):
        self.sm.transition.direction = "left"
        self.sm.current = "home"

    def go_form(self):
        self.sm.transition.direction = "left"
        self.sm.current = "form"

    def go_login(self):
        self.sm.transition.direction = "right"
        self.sm.current = "login"

    def go_admin(self):
        self.sm.transition.direction = "left"
        self.sm.current = "admin"

    def go_admin_edit(self, row):
        self.admin_editing = dict(row) if row else {}
        self.sm.transition.direction = "left"
        self.sm.current = "adminedit"

    # ── অপেক্ষমাণ এন্ট্রি পাঠানো / sync ────────────────────────
    def flush(self, show=False):
        pending = storage.queue_all()
        if not pending:
            if show:
                toast("পাঠানোর মতো কিছু নেই · nothing pending")
            return
        threading.Thread(target=self._flush_worker,
                         args=(pending, show), daemon=True).start()

    def _flush_worker(self, pending, show):
        sent = failed = 0
        for entry in pending:
            try:
                res = api.save_entry(entry)
            except api.ApiError:
                failed += 1
                break                      # নেট নেই — বাকিগুলো পরে যাবে
            if res.get("ok"):
                storage.queue_remove(entry["entryId"])
                sent += 1
            else:
                failed += 1
        self._flush_done(sent, failed, show)

    @mainthread
    def _flush_done(self, sent, failed, show):
        scr = self.sm.get_screen("home")
        scr.update_pending()
        if sent:
            toast("%d টি এন্ট্রি শিটে জমা হয়েছে ✓" % sent)
            if self.sm.current == "home":
                scr.refresh()
        elif show and failed:
            toast("নেট নেই — পরে আবার পাঠানো হবে · will retry")

    def on_resume(self):
        self.flush(show=False)
        return True


if __name__ == "__main__":
    SWMApp().run()
