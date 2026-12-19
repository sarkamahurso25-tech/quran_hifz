import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, session, jsonify

app = Flask(__name__)
app.secret_key = "quran_hifz_modern_secret"
DB_PATH = "quran_hifz.db"

JUZ_SURAHS_MAP = {
    1: [(1, 7, "Suuraa guutuu (Juuza 1)", 1, 1), (2, 141, "Jalqaba Al-Baqarah (Aayata 1–141)", 1, 2)],
    2: [(2, 111, "Itti fufinsa Al-Baqarah (Aayata 142–252)", 2, 3)],
    3: [(2, 34, "Xumura Al-Baqarah (Aayata 253–286)", 3, 5), (3, 92, "Jalqaba Aal 'Imraan (Aayata 1–92)", 3, 6)],
    4: [(3, 108, "Itti fufinsa Aal 'Imraan (Aayata 93–200)", 4, 8), (4, 23, "Jalqaba An-Nisaa' (Aayata 1–23)", 4, 9)],
    5: [(4, 124, "Itti fufinsa An-Nisaa' (Aayata 24–147)", 5, 10)],
    6: [(4, 29, "Xumura An-Nisaa' (Aayata 148–176)", 6, 12), (5, 81, "Jalqaba Al-Maa'idah (Aayata 1–81)", 6, 12)],
    7: [(5, 39, "Xumura Al-Maa'idah (Aayata 82–120)", 7, 14), (6, 110, "Jalqaba Al-An'aam (Aayata 1–110)", 7, 15)],
    8: [(6, 55, "Xumura Al-An'aam (Aayata 111–165)", 8, 17), (7, 87, "Jalqaba Al-A'raaf (Aayata 1–87)", 8, 17)],
    9: [(7, 119, "Xumura Al-A'raaf (Aayata 88–206)", 9, 19), (8, 40, "Jalqaba Al-Anfaal (Aayata 1–40)", 9, 20)],
    10: [(8, 35, "Xumura Al-Anfaal (Aayata 41–75)", 10, 21), (9, 92, "Jalqaba At-Tawbah (Aayata 1–92)", 10, 21)],
    11: [(9, 37, "Xumura At-Tawbah (Aayata 93–129)", 11, 22), (10, 109, "Suuraa Yuunus", 11, 22), (11, 5, "Jalqaba Huud (Aayata 1–5)", 11, 24)],
    12: [(11, 118, "Itti fufinsa Huud (Aayata 6–123)", 12, 24), (12, 52, "Jalqaba Yuusuf (Aayata 1–52)", 12, 26)],
    13: [(12, 59, "Xumura Yuusuf (Aayata 53–111)", 13, 27), (13, 43, "Suuraa Ar-Ra'd", 13, 27), (14, 52, "Suuraa Ibraahiim", 13, 28)],
    14: [(15, 99, "Suuraa Al-Hijr", 14, 29), (16, 128, "Suuraa An-Nahl", 14, 30)],
    15: [(17, 111, "Suuraa Al-Israa'", 15, 31), (18, 74, "Jalqaba Al-Kahf (Aayata 1–74)", 15, 33)],
    16: [(18, 36, "Xumura Al-Kahf (Aayata 75–110)", 16, 34), (19, 98, "Suuraa Maryam", 16, 35), (20, 135, "Suuraa Taahaa", 16, 36)],
    17: [(21, 112, "Suuraa Al-Anbiyaa'", 17, 37), (22, 78, "Suuraa Al-Hajj", 17, 38)],
    18: [(23, 118, "Suuraa Al-Mu'minuun", 18, 39), (24, 64, "Suuraa An-Nuur", 18, 40), (25, 20, "Jalqaba Al-Furqaan (Aayata 1–20)", 18, 41)],
    19: [(25, 57, "Xumura Al-Furqaan (Aayata 21–77)", 19, 42), (26, 227, "Suuraa Ash-Shu'araa'", 19, 42), (27, 55, "Jalqaba An-Naml (Aayata 1–55)", 19, 44)],
    20: [(27, 38, "Xumura An-Naml (Aayata 56–93)", 20, 45), (28, 88, "Suuraa Al-Qasas", 20, 45), (29, 45, "Jalqaba Al-'Ankabuut (Aayata 1–45)", 20, 47)],
    21: [(29, 24, "Xumura Al-'Ankabuut (Aayata 46–69)", 21, 48), (30, 60, "Suuraa Ar-Ruum", 21, 48), (31, 34, "Suuraa Luqmaan", 21, 49), (32, 30, "Suuraa As-Sajdah", 21, 50), (33, 30, "Jalqaba Al-Ahzaab (Aayata 1–30)", 21, 50)],
    22: [(33, 43, "Xumura Al-Ahzaab (Aayata 31–73)", 22, 52), (34, 54, "Suuraa Saba'", 22, 52), (35, 45, "Suuraa Faatir", 22, 53), (36, 27, "Jalqaba Yaa Siin (Aayata 1–27)", 22, 54)],
    23: [(36, 56, "Xumura Yaa Siin (Aayata 28–83)", 23, 55), (37, 182, "Suuraa As-Saaffaat", 23, 55), (38, 88, "Suuraa Saad", 23, 57), (39, 31, "Jalqaba Az-Zumar (Aayata 1–31)", 23, 57)],
    24: [(39, 44, "Xumura Az-Zumar (Aayata 32–75)", 24, 58), (40, 85, "Suuraa Ghaafir", 24, 59), (41, 46, "Jalqaba Fussilat (Aayata 1–46)", 24, 60)],
    25: [(41, 8, "Xumura Fussilat (Aayata 47–54)", 25, 61), (42, 53, "Suuraa Ash-Shuuraa", 25, 61), (43, 89, "Suuraa Az-Zukhruf", 25, 62), (44, 59, "Suuraa Ad-Dukhaan", 25, 63), (45, 37, "Suuraa Al-Jaathiyah", 25, 64)],
    26: [(46, 35, "Suuraa Al-Ahqaaf", 26, 64), (47, 38, "Suuraa Muhammad", 26, 65), (48, 29, "Suuraa Al-Fat-h", 26, 66), (49, 18, "Suuraa Al-Hujuraat", 26, 66), (50, 45, "Suuraa Qaaf", 26, 67), (51, 30, "Jalqaba Adh-Dhaariyaat (Aayata 1–30)", 26, 67)],
    27: [(51, 30, "Xumura Adh-Dhaariyaat (Aayata 31–60)", 27, 68), (52, 49, "Suuraa At-Tuur", 27, 68), (53, 62, "Suuraa An-Najm", 27, 69), (54, 55, "Suuraa Al-Qamar", 27, 70), (55, 78, "Suuraa Ar-Rahmaan", 27, 71), (56, 96, "Suuraa Al-Waaqi'ah", 27, 72), (57, 29, "Suuraa Al-Hadiid", 27, 73)],
    28: [(58, 22, "Suuraa Al-Mujaadilah", 28, 74), (59, 24, "Suuraa Al-Hashr", 28, 74), (60, 13, "Suuraa Al-Mumtahanah", 28, 75), (61, 14, "Suuraa As-Saff", 28, 75), (62, 11, "Suuraa Al-Jumu'ah", 28, 76), (63, 11, "Suuraa Al-Munaafiquun", 28, 76), (64, 18, "Suuraa At-Taghaabun", 28, 76), (65, 12, "Suuraa At-Talaaq", 28, 77), (66, 12, "Suuraa At-Tahriim", 28, 77)],
    29: [(67, 30, "Suuraa Al-Mulk", 29, 78), (68, 52, "Suuraa Al-Qalam", 29, 79), (69, 52, "Suuraa Al-Haaqqah", 29, 80), (70, 44, "Suuraa Al-Ma'aarij", 29, 80), (71, 28, "Suuraa Nuuh", 29, 81), (72, 28, "Suuraa Al-Jinn", 29, 81), (73, 20, "Suuraa Al-Muzzammil", 29, 82), (74, 56, "Suuraa Al-Muddaththir", 29, 82), (75, 40, "Suuraa Al-Qiyaamah", 29, 83), (76, 31, "Suuraa Al-Insaan", 29, 83), (77, 50, "Suuraa Al-Mursalaat", 29, 84)],
    30: [(78, 40, "An-Naba'", 30, 85), (79, 46, "An-Naazi'aat", 30, 85), (80, 42, "'Abasa", 30, 86), (81, 29, "At-Takwiir", 30, 86), (82, 19, "Al-Infitaar", 30, 87), (83, 36, "Al-Mutaffifiin", 30, 87), (84, 25, "Al-Inshiqaaq", 30, 88), (85, 22, "Al-Buruuj", 30, 88), (86, 17, "At-Taariq", 30, 89), (87, 19, "Al-A'laa", 30, 89), (88, 26, "Al-Ghaashiyah", 30, 89), (89, 30, "Al-Fajr", 30, 90), (90, 20, "Al-Balad", 30, 90), (91, 15, "Ash-Shams", 30, 91), (92, 21, "Al-Layl", 30, 91), (93, 11, "Ad-Duhaa", 30, 92), (94, 8, "Ash-Sharh", 30, 92), (95, 8, "At-Tiin", 30, 92), (96, 19, "Al-'Alaq", 30, 92), (97, 5, "Al-Qadr", 30, 93), (98, 8, "Al-Bayyinah", 30, 93), (99, 8, "Az-Zalzalah", 30, 93), (100, 11, "Al-'Aadiyaat", 30, 93), (101, 11, "Al-Qaari'ah", 30, 94), (102, 8, "At-Takaathur", 30, 94), (103, 3, "Al-'Asr", 30, 94), (104, 9, "Al-Humazah", 30, 94), (105, 5, "Al-Fiil", 30, 94), (106, 4, "Quraysh", 30, 94), (107, 7, "Al-Maa'uun", 30, 95), (108, 3, "Al-Kawthar", 30, 95), (109, 6, "Al-Kaafiruun", 30, 95), (110, 3, "An-Nasr", 30, 95), (111, 5, "Al-Masad", 30, 95), (112, 4, "Al-Ikhlaas", 30, 95), (113, 5, "Al-Falaq", 30, 95), (114, 6, "An-Naas", 30, 95)],
}

UI_LANGS = {
    "om": {
        "app_title": "Appii Haffazuu Qur'aanaa",
        "ask_hifz": "QUR'AANA HAFFAZU NI FEETA?",
        "lang_label": "Afaan",
        "trans_label": "Hiika",
        "qari_label": "Qaarii",
        "theme_light": "Light",
        "theme_dark": "Dark",
        "banner_sub": "Hordoffii Haffazuu fi Muraja'ah",
        "total_progress": "Xumura Waliigalaa",
        "memorized": "Haffazame",
        "in_progress": "Irratti Hojiin Jira",
        "juz": "Juuza",
        "hizb": "Hizbii",
        "page_word": "Fuula",
        "surahs_in_juz": "Suuraawwan Juuza",
        "surahs_word": "Suuraa",
        "ayahs": "Aayata",
        "status_done": "Haffazame ✓",
        "status_started": "Jalqabame",
        "status_new": "Haaraa",
        "murajaah": "Muraja'ah",
        "btn_start": "Jalqabi",
        "btn_done": "Xumure",
        "btn_murajaah": "+1 Muraja'ah",
        "btn_reset": "Deebisi",
        "back_home": "Gara Fuula Ijootti Deebi'i",
        "open_juz_hint": "Cuqaasii fuula Juuzaa bani",
        "close": "Cufi",
        "play_btn": "▶ Play",
        "pause_btn": "⏸ Pause",
        "resume_btn": "▶ Resume",
        "live_play_btn": "▶ Live",
        "stop_btn": "⏹ Stop",
        "auto_next_label": "Auto-next",
        "ayah_prefix": "Aayata",
        "live_status": "Live",
        "paused_status": "Paused",
        "loading_audio": "Fe'aa jira",
        "finished_status": "Xumurameera.",
        "no_audio_status": "Sagaleen hin argamne.",
        "special_letters_label": "Qubeewwan addaa aayata kanaa:",
        "loading_ayahs": "Aayata Qur'aanaa fe'aa jira...",
        "meaning_label": "Hiika Maqaa",
        "reason_label": "Sababa Bu'uu",
        "dir": "ltr",
    },
    "am": {
        "app_title": "የቁርአን ማህፈዝ መተግበሪያ",
        "ask_hifz": "ቁርአን መሃፈዝ ይፈልጋሉ?",
        "lang_label": "ቋንቋ",
        "trans_label": "ትርጉም",
        "qari_label": "ቃሪዕ",
        "theme_light": "Light",
        "theme_dark": "Dark",
        "banner_sub": "የሂፍዝ እና የሙራጃአ ክትትል",
        "total_progress": "አጠቃላይ ውጤት",
        "memorized": "የተሸመደደ",
        "in_progress": "በሂደት ላይ",
        "juz": "ጁዝ",
        "hizb": "ሂዝብ",
        "page_word": "ገጽ",
        "surahs_in_juz": "የጁዝ ሱራዎች",
        "surahs_word": "ሱራ",
        "ayahs": "አያቶች",
        "status_done": "ተሸምድዷል ✓",
        "status_started": "ተጀምሯል",
        "status_new": "አዲስ",
        "murajaah": "ሙራጃአ",
        "btn_start": "ጀምር",
        "btn_done": "ጨርሻለሁ",
        "btn_murajaah": "+1 ሙራጃአ",
        "btn_reset": "ዳግም ጀምር",
        "back_home": "ወደ መነሻ ገጽ ተመለስ",
        "open_juz_hint": "የጁዝ ገጽ ለመክፈት ይጫኑ",
        "close": "ዝጋ",
        "play_btn": "▶ አጫውት",
        "pause_btn": "⏸ አቁም",
        "resume_btn": "▶ ቀጥል",
        "live_play_btn": "▶ ቀጥታ",
        "stop_btn": "⏹ አቋርጥ",
        "auto_next_label": "ቀጣይ አንቀጽ",
        "ayah_prefix": "አንቀጽ",
        "live_status": "ቀጥታ",
        "paused_status": "ቆሟል",
        "loading_audio": "በመጫን ላይ",
        "finished_status": "ንባቡ ተጠናቋል።",
        "no_audio_status": "ድምጽ አልተገኘም።",
        "special_letters_label": "የዚህ አንቀጽ ልዩ ፊደላት፡",
        "loading_ayahs": "የቁርአን አያቶችን በማምጣት ላይ...",
        "meaning_label": "የስሙ ትርጉም",
        "reason_label": "የመውረድ ምክንያት",
        "dir": "ltr",
    },
    "en": {
        "app_title": "Quran Memorization App",
        "ask_hifz": "DO YOU WANT TO MEMORIZE THE QURAN?",
        "lang_label": "Language",
        "trans_label": "Trans",
        "qari_label": "Qari",
        "theme_light": "Light",
        "theme_dark": "Dark",
        "banner_sub": "Hifz & Muraja'ah Progress Tracker",
        "total_progress": "Overall Progress",
        "memorized": "Memorized",
        "in_progress": "In Progress",
        "juz": "Juz",
        "hizb": "Hizb",
        "page_word": "Page",
        "surahs_in_juz": "Surahs in Juz",
        "surahs_word": "Surah",
        "ayahs": "Ayahs",
        "status_done": "Memorized ✓",
        "status_started": "In Progress",
        "status_new": "New",
        "murajaah": "Muraja'ah",
        "btn_start": "Start",
        "btn_done": "Done",
        "btn_murajaah": "+1 Muraja'ah",
        "btn_reset": "Reset",
        "back_home": "Back to Home",
        "open_juz_hint": "Click to open Juz page",
        "close": "Close",
        "play_btn": "▶ Play",
        "pause_btn": "⏸ Pause",
        "resume_btn": "▶ Resume",
        "live_play_btn": "▶ Live",
        "stop_btn": "⏹ Stop",
        "auto_next_label": "Auto-next",
        "ayah_prefix": "Ayah",
        "live_status": "Live",
        "paused_status": "Paused",
        "loading_audio": "Loading",
        "finished_status": "Recitation finished.",
        "no_audio_status": "Qari audio unavailable.",
        "special_letters_label": "Disconnected letters in this ayah:",
        "loading_ayahs": "Loading Quran verses...",
        "meaning_label": "Name Meaning",
        "reason_label": "Reason for Revelation",
        "dir": "ltr",
    },
    "so": {
        "app_title": "App-ka Xifdinta Qur'aanka",
        "ask_hifz": "MA DOONAYSAA INAAD QUR'AANKA XIFDISO?",
        "lang_label": "Luuqad",
        "trans_label": "Turjumaad",
        "qari_label": "Qaari",
        "theme_light": "Light",
        "theme_dark": "Dark",
        "banner_sub": "La-socodka Xifdinta iyo Muraja'ah",
        "total_progress": "Guudmar",
        "memorized": "La Xifdiyay",
        "in_progress": "Socda",
        "juz": "Juz",
        "hizb": "Xisbi",
        "page_word": "Bog",
        "surahs_in_juz": "Suuradaha Juzka",
        "surahs_word": "Suurad",
        "ayahs": "Aayado",
        "status_done": "La Xifdiyay ✓",
        "status_started": "La Bilaabay",
        "status_new": "Cusub",
        "murajaah": "Muraja'ah",
        "btn_start": "Bilow",
        "btn_done": "Dhameeyay",
        "btn_murajaah": "+1 Muraja'ah",
        "btn_reset": "Dib u dhig",
        "back_home": "Ku noqo Bogga Hore",
        "open_juz_hint": "Guji si aad u furto bogga Juzka",
        "close": "Xidh",
        "play_btn": "▶ Daar",
        "pause_btn": "⏸ Jooji",
        "resume_btn": "▶ Sii wad",
        "live_play_btn": "▶ Toos",
        "stop_btn": "⏹ Jooji",
        "auto_next_label": "Xigta",
        "ayah_prefix": "Aayad",
        "live_status": "Toos",
        "paused_status": "La hakiyay",
        "loading_audio": "Soo raraya",
        "finished_status": "Akhristii waa dhammaaday.",
        "no_audio_status": "Codka qaari'ga lama helin.",
        "special_letters_label": "Xarfaha gaarka ah ee aayaddan:",
        "loading_ayahs": "Waxaa la soo rarayaa aayadaha...",
        "meaning_label": "Macnaha Magaca",
        "reason_label": "Sababta Soo Degista",
        "dir": "ltr",
    },
    "ar": {
        "app_title": "تطبيق حفظ القرآن الكريم",
        "ask_hifz": "هل تريد حفظ القرآن الكريم؟",
        "lang_label": "اللغة",
        "trans_label": "الترجمة",
        "qari_label": "القارئ",
        "theme_light": "Light",
        "theme_dark": "Dark",
        "banner_sub": "متابعة الحفظ والمراجعة",
        "total_progress": "الإنجاز الكلي",
        "memorized": "المحفوظ",
        "in_progress": "قيد الحفظ",
        "juz": "الجزء",
        "hizb": "حزب",
        "page_word": "صفحة",
        "surahs_in_juz": "سور الجزء",
        "surahs_word": "سورة",
        "ayahs": "آيات",
        "status_done": "محفوظ ✓",
        "status_started": "بدأ",
        "status_new": "جديد",
        "murajaah": "مراجعة",
        "btn_start": "ابدأ",
        "btn_done": "أتممت",
        "btn_murajaah": "+1 مراجعة",
        "btn_reset": "إعادة",
        "back_home": "العودة إلى الرئيسية",
        "open_juz_hint": "اضغط لفتح صفحة الجزء",
        "close": "إغلاق",
        "play_btn": "▶ تشغيل",
        "pause_btn": "⏸ إيقاف",
        "resume_btn": "▶ استئناف",
        "live_play_btn": "▶ مباشر",
        "stop_btn": "⏹ إيقاف",
        "auto_next_label": "تلقائي",
        "ayah_prefix": "آية",
        "live_status": "مباشر",
        "paused_status": "متوقف",
        "loading_audio": "جاري التحميل",
        "finished_status": "اكتملت التلاوة.",
        "no_audio_status": "صوت القارئ غير متوفر.",
        "special_letters_label": "الحروف المقطعة في هذه الآية:",
        "loading_ayahs": "جاري تحميل الآيات...",
        "meaning_label": "معنى الاسم",
        "reason_label": "سبب النزول",
        "dir": "rtl",
    },
}

ALL_114_SURAHS = [
    (1, 1, "Al-Faatihah", "Al-Fatihah", "الفاتحة", 7, "Makkaa", "Banata / Jalqaba", "Akka furtuu fi kadhaa salaataa fi Qur'aanaatti bu'e; salaata hunda keessatti dubbifama."),
    (2, 1, "Al-Baqarah", "Al-Baqarah", "البقرة", 286, "Madiinaa", "Saawwa", "Seera hawaasaa, iimaana fi seenaa saawwa warra Banii Israa'iil ibsuuf Madiinaatti bu'e."),
    (3, 3, "Aal 'Imraan", "Ali 'Imran", "آل عمران", 200, "Madiinaa", "Maatii 'Imraan", "Waa'ee tokkummaa Rabbii, kiristaanota Najraan, fi duula Uhud ibsuuf bu'e."),
    (4, 4, "An-Nisaa'", "An-Nisa", "النساء", 176, "Madiinaa", "Dubartoota", "Mirga dubartootaa, dhaala, fuudhaa fi heerumaa, fi seera maatii qindeessuuf bu'e."),
    (5, 6, "Al-Maa'idah", "Al-Ma'idah", "المائدة", 120, "Madiinaa", "Maaddii / Saphii", "Waadaa eeguu, waan halaalii fi haraamii, fi maaddii samii irraa bu'e (Iisaa A.S.) ibsuuf bu'e."),
    (6, 7, "Al-An'aam", "Al-An'am", "الأنعام", 165, "Makkaa", "Beeylada", "Aqiidaa towheedaa jabeessuu fi waan mushrikoonni beeylada irratti uuman sirreessuuf Makkaa keessatti bu'e."),
    (7, 8, "Al-A'raaf", "Al-A'raf", "الأعراف", 206, "Makkaa", "Gidduu Jannataa fi Ibiddaa", "Seenaa anbiyootaa duraanii fi bakka A'raaf jedhamu irratti namoota wal-mormii ibsuuf bu'e."),
    (8, 9, "Al-Anfaal", "Al-Anfal", "الأنفال", 75, "Madiinaa", "Bu'aa Duulaa (Ganiimaa)", "Hirama bu'aa duula Badrii irratti wal-dhabdee furuuf Madiinaatti bu'e."),
    (9, 10, "At-Tawbah", "At-Tawbah", "التوبة", 129, "Madiinaa", "Towbaa / Deebi'uu", "Toora addaa (Baraa'ah) jalatti waadaa diiguu mushrikootaa fi duula Tabuuk ibsuuf bu'e."),
    (10, 11, "Yuunus", "Yunus", "يونس", 109, "Makkaa", "Nabii Yuunus (A.S.)", "Aqiidaa, Qur'aana dhugoomsuu, fi seenaa Nabii Yuunus (A.S.) fi ummata isaa ibsuuf bu'e."),
    (11, 11, "Huud", "Hud", "هود", 123, "Makkaa", "Nabii Huud (A.S.)", "Jajjabina ergamtootaa fi seenaa ummattoota darbanii (Huud, Saalih, Luux, Shu'eyb) ibsuuf bu'e."),
    (12, 12, "Yuusuf", "Yusuf", "يوسف", 111, "Makkaa", "Nabii Yuusuf (A.S.)", "Yeroo gaddi nabiyicha irratti baay'ate, obsa fi galtee seenaa Yuusuf itti jajjabeessuuf bu'e."),
    (13, 13, "Ar-Ra'd", "Ar-Ra'd", "الرعد", 43, "Madiinaa", "Kakawwee", "Dhugaa fi soba gidduu garaagarummaa agarsiisuu fi humna uumamaa ibsuuf bu'e."),
    (14, 13, "Ibraahiim", "Ibrahim", "إبراهيم", 52, "Makkaa", "Nabii Ibraahiim (A.S.)", "Qur'aanni dukkana keessaa gara ifaatti baasuuf bu'uu fi kadhaa Nabii Ibraahiim ibsuuf bu'e."),
    (15, 14, "Al-Hijr", "Al-Hijr", "الحجر", 99, "Makkaa", "Biyya Samuud (Al-Hijr)", "Eegumsa Qur'aanaa fi adabbii warra ergamtoota kijibsiisanii ibsuuf bu'e."),
    (16, 14, "An-Nahl", "An-Nahl", "النحل", 128, "Makkaa", "Kannisa", "Neemaa Rabbii hedduu fi ajaja Rabbiitiin hojjechuu ibsuuf bu'e."),
    (17, 15, "Al-Israa'", "Al-Isra", "الإسراء", 111, "Makkaa", "Imala Halkanii", "Imala Israa'ii fi Mi'raajii booda, ijaarsa Masjiida Aqsaatii fi amala gaarii ibsuuf bu'e."),
    (18, 15, "Al-Kahf", "Al-Kahf", "الكهف", 110, "Makkaa", "Holqa", "Gaaffii mushrikoonni waa'ee dargaggoota holqaa, Dhulqarneyn, fi Khadrii gaafataniif deebii ta'ee bu'e."),
    (19, 16, "Maryam", "Maryam", "مريم", 98, "Makkaa", "Maryam (A.S.)", "Seenaa dhalachuu Yahyaa fi Iisaa (A.S.) fi tokkummaa Rabbii ibsuuf bu'e."),
    (20, 16, "Taahaa", "Taha", "طه", 135, "Makkaa", "Taa-Haa", "Nabiyicha (S.A.W.) tasgabbeessuu fi seenaa Nabii Muusaa (A.S.) fi Fir'awni ibsuuf bu'e."),
    (21, 17, "Al-Anbiyaa'", "Al-Anbya", "الأنبياء", 112, "Makkaa", "Anbiyoota", "Dhihoo dhufuu guyyaa murtii fi tokkummaa ergaa anbiyoota hundaa ibsuuf bu'e."),
    (22, 17, "Al-Hajj", "Al-Hajj", "الحج", 78, "Madiinaa", "Hajjii", "Guyyaa Qiyaamaa, waamicha Hajjii Ibraahiim, fi heyyama of-ittisuu ibsuuf bu'e."),
    (23, 18, "Al-Mu'minuun", "Al-Mu'minun", "المؤمنون", 118, "Makkaa", "Mu'minoota", "Amaloota milkaa'ina mu'minootaa fi dhugaa du'aan boodaa ibsuuf bu'e."),
    (24, 18, "An-Nuur", "An-Nur", "النور", 64, "Madiinaa", "Ifa", "Qulqullina hawaasaa, seera eegumsa ijaa fi mana seenuu, fi ifa Rabbii ibsuuf bu'e."),
    (25, 18, "Al-Furqaan", "Al-Furqan", "الفرقان", 77, "Makkaa", "Adda Baasaa (Dhugaa fi Sobaa)", "Qur'aana akka madaallii dhugaa fi soba adda baasuutti ibsuuf bu'e."),
    (26, 19, "Ash-Shu'araa'", "Ash-Shu'ara", "الشعراء", 227, "Makkaa", "Walaleessitoota", "Gaddaa fi dhiphina Rasuulaa (S.A.W.) irraa kaasuuf fi seenaa ergamtootaa ibsuuf bu'e."),
    (27, 19, "An-Naml", "An-Naml", "النمل", 93, "Makkaa", "Mixii (Gungumaa)", "Seenaa Nabii Suleymaan (A.S.), mixii, fi mootii Saba' ibsuuf bu'e."),
    (28, 20, "Al-Qasas", "Al-Qasas", "القصص", 88, "Makkaa", "Seenaa / Oduu", "Seenaa guddachuu Nabii Muusaa (A.S.) fi furmaata Rabbii ibsuuf bu'e."),
    (29, 20, "Al-'Ankabuut", "Al-'Ankabut", "العنكبوت", 69, "Makkaa", "Saaphana / Gurracha", "Qormaanni iimaanaa akka barbaachisu fi qabeenyi sobaa akka saaphanaa laafaa ta'uu ibsuuf bu'e."),
    (30, 21, "Ar-Ruum", "Ar-Rum", "الروم", 60, "Makkaa", "Roomaa", "Injifannoo Roomaa booda deebi'ee injifachuu isaanii fi mallattoo uumamaa ibsuuf bu'e."),
    (31, 21, "Luqmaan", "Luqman", "لقمان", 34, "Makkaa", "Luqmaan Ogeessa", "Gorsa ogummaa Luqmaan ilma isaatiif kenne fi tokkummaa Rabbii ibsuuf bu'e."),
    (32, 21, "As-Sajdah", "As-Sajdah", "السجدة", 30, "Makkaa", "Sujuuda", "Dhugaa bu'uu Qur'aanaa fi sujuuda warra dhugoomsanii ibsuuf bu'e."),
    (33, 21, "Al-Ahzaab", "Al-Ahzab", "الأحزاب", 73, "Madiinaa", "Gareewwan Wal-ta'an", "Duula Ahzaab (Khandaq) fi maatii Nabiyyii (S.A.W.) qulqulleessuu ibsuuf bu'e."),
    (34, 22, "Saba'", "Saba", "سبأ", 54, "Makkaa", "Saba' (Biyya Saba')", "Galata galchuu Daawud fi Suleymaan fi seenaa ummata Saba' ibsuuf bu'e."),
    (35, 22, "Faatir", "Fatir", "فاطر", 45, "Makkaa", "Uumaa Jalqabaa", "Uumuu samii fi dachii, ergamoota, fi humna Rabbii ibsuuf bu'e."),
    (36, 22, "Yaa Siin", "Ya-Sin", "يس", 83, "Makkaa", "Yaa-Siin", "Onnee Qur'aanaa jedhama; dhugaa ergaa fi kaafamuu du'aan boodaa ibsuuf bu'e."),
    (37, 23, "As-Saaffaat", "As-Saffat", "الصافات", 182, "Makkaa", "Warra Hiriira Galan", "Maleykota hiriira galan, towheedaa, fi seenaa Ibraahiim fi Ismaa'iil ibsuuf bu'e."),
    (38, 23, "Saad", "Sad", "ص", 88, "Makkaa", "Saad", "Falmii mushrikootaa fi seenaa Daawud, Suleymaan, fi Ayyuub ibsuuf bu'e."),
    (39, 23, "Az-Zumar", "Az-Zumar", "الزمر", 75, "Makkaa", "Gareewwan", "Ikhlaasa (qulqullummaa hojii) Rabbii qofaaf gochuu fi garee gara Jannataa/Ibiddaa deeman ibsuuf bu'e."),
    (40, 24, "Ghaafir", "Ghafir", "غافر", 85, "Makkaa", "Dhiifama Godhaa", "Dhiifama Rabbii, warra arshii baatanii kadhaa isaanii, fi jala deemaa Fir'awni ibsuuf bu'e."),
    (41, 24, "Fussilat", "Fussilat", "فصلت", 54, "Makkaa", "Kan Ibsame / Addaan Bahe", "Ifa ta'uu Qur'aanaa fi deebii namoota aayata didaniif kenname ibsuuf bu'e."),
    (42, 25, "Ash-Shuuraa", "Ash-Shuraa", "الشورى", 53, "Makkaa", "Marii (Shuuraa)", "Wahyii ergamtootaatti bu'ee fi marii (shuuraa) warra amananii ibsuuf bu'e."),
    (43, 25, "Az-Zukhruf", "Az-Zukhruf", "الزخرف", 89, "Makkaa", "Faaya Warqee", "Warqee fi qabeenya addunyaa xiqqoo ta'uu fi aqiidaa qulqulluu ibsuuf bu'e."),
    (44, 25, "Ad-Dukhaan", "Ad-Dukhan", "الدخان", 59, "Makkaa", "Aara", "Beela fi rakkoo mushrikoota Makkaa irratti bu'e fi adabbii guyyaa murtii ibsuuf bu'e."),
    (45, 25, "Al-Jaathiyah", "Al-Jathiyah", "الجاثية", 37, "Makkaa", "Kan Jilbeenfatu", "Guyyaa murtii ummatni hundi jilbeenfatee murtii eeggatu ibsuuf bu'e."),
    (46, 26, "Al-Ahqaaf", "Al-Ahqaf", "الأحقاف", 35, "Makkaa", "Tabba Cirrachaa", "Gaara cirrachaa ummata Aad fi tola haadhaa fi abbaa ibsuuf bu'e."),
    (47, 26, "Muhammad", "Muhammad", "محمد", 38, "Madiinaa", "Nabii Muhammad (S.A.W.)", "Qabsoo dhugaa fi sobaa, bishaan Jannataa, fi ajaja mu'minootaa ibsuuf bu'e."),
    (48, 26, "Al-Fat-h", "Al-Fath", "الفتح", 29, "Madiinaa", "Injifannoo / Banamuu", "Waliigaltee Hudeybiyaa booda akka injifannoo guddaatti ibsamee bu'e."),
    (49, 26, "Al-Hujuraat", "Al-Hujurat", "الحجرات", 18, "Madiinaa", "Kutaalee Manaa", "Naamusa Rasuulaa (S.A.W.) duratti, odeeffannoo qorachuu, fi obbolummaa ibsuuf bu'e."),
    (50, 26, "Qaaf", "Qaf", "ق", 45, "Makkaa", "Qaaf", "Dhugaa kaafamuu du'aan boodaa fi galmee hojii namaa ibsuuf bu'e."),
    (51, 26, "Adh-Dhaariyaat", "Adh-Dhariyat", "الذاريات", 60, "Makkaa", "Warra Afarsan (Bubbee)", "Dhugaa guyyaa murtii fi keessummoota Nabii Ibraahiim ibsuuf bu'e."),
    (52, 27, "At-Tuur", "At-Tur", "الطور", 49, "Makkaa", "Gaara Tuur", "Kakuu Rabbii fi jazaa warra Rabbii sodaatanii ibsuuf bu'e."),
    (53, 27, "An-Najm", "An-Najm", "النجم", 62, "Makkaa", "Urjii", "Dhugaa wahyii Rasuulaa (S.A.W.) fi waaqeffannaa sanamootaa dhugaa dhabuu ibsuuf bu'e."),
    (54, 27, "Al-Qamar", "Al-Qamar", "القمر", 55, "Makkaa", "Ji'a", "Diigamuu ji'aa fi seenaa ummattoota kijibsiisanii ibsuuf bu'e."),
    (55, 27, "Ar-Rahmaan", "Ar-Rahman", "الرحمن", 78, "Madiinaa", "Rahmata Godhaa", "Rahmata Rabbii, uumama, fi qananii Jannataa ibsuuf bu'e."),
    (56, 27, "Al-Waaqi'ah", "Al-Waqi'ah", "الواقعة", 96, "Makkaa", "Ta'uu / Guyyaa Qiyaamaa", "Garee sadeen guyyaa Qiyaamaa (Sabbiqoota, Mirgaa, Bitaa) ibsuuf bu'e."),
    (57, 27, "Al-Hadiid", "Al-Hadid", "الحديد", 29, "Madiinaa", "Sibiila", "Faaruu Rabbii, sadaqaa kennuu, fi bu'aa sibiilaa ibsuuf bu'e."),
    (58, 28, "Al-Mujaadilah", "Al-Mujadila", "المجادلة", 22, "Madiinaa", "Dubartii Falmituu", "Dubartii Khawlaa bint Sa'labaan waa'ee zihaarii gaafattee bu'e."),
    (59, 28, "Al-Hashr", "Al-Hashr", "الحشر", 24, "Madiinaa", "Walitti Qabamuu", "Biyyaa baafamuu Banii Nadiir fi maqaawwan gaggaarii Rabbii ibsuuf bu'e."),
    (60, 28, "Al-Mumtahanah", "Al-Mumtahanah", "الممتحنة", 13, "Madiinaa", "Kan Qoramu", "Haala dubartoota hijraatanii dhufanii fi qunnamtii mushrikootaa ibsuuf bu'e."),
    (61, 28, "As-Saff", "As-Saf", "الصف", 14, "Madiinaa", "Hiriira / Tartiiwa", "Karaa Rabbii irratti hiriira galanii qabsaa'uu fi wangeela Iisaa ibsuuf bu'e."),
    (62, 28, "Al-Jumu'ah", "Al-Jumu'ah", "الجمعة", 11, "Madiinaa", "Guyyaa Jum'aa", "Salaata Jum'aa fi akeekkachiisa dhimma addunyaa irratti bu'e."),
    (63, 28, "Al-Munaafiquun", "Al-Munafiqun", "المنافقون", 11, "Madiinaa", "Munaafiqoota", "Amala munaafiqootaa saaxiluu fi akeekkachiisa qabeenya/ijoollee ibsuuf bu'e."),
    (64, 28, "At-Taghaabun", "At-Taghabun", "التغابن", 18, "Madiinaa", "Guyyaa Wal-Kasaaruu", "Guyyaa murtii kasaaraan dhugaa ifa ba'uu ibsuuf bu'e."),
    (65, 28, "At-Talaaq", "At-Talaq", "الطلاق", 12, "Madiinaa", "Hiikkaa (Walaaqaa)", "Seera yeroo fi haala hiikkaa (iddaa) sirreessuuf bu'e."),
    (66, 28, "At-Tahriim", "At-Tahrim", "التحريم", 12, "Madiinaa", "Dhorkuu / Haraam Gochuu", "Dhimmoota mana Rasuulaa (S.A.W.) keessatti uumaman sirreessuuf bu'e."),
    (67, 29, "Al-Mulk", "Al-Mulk", "الملك", 30, "Makkaa", "Mootummaa / Angoo", "Mootummaa fi dandeettii Rabbii uumama hunda irratti ibsuuf bu'e."),
    (68, 29, "Al-Qalam", "Al-Qalam", "القلم", 52, "Makkaa", "Qalama", "Kakuu qalamaatiin, amala gaarii Rasuulaa, fi abbootii maasaa ibsuuf bu'e."),
    (69, 29, "Al-Haaqqah", "Al-Haqqah", "الحاقة", 52, "Makkaa", "Dhugaa Hin Oolle (Qiyaamaa)", "Dhugoomuu guyyaa Qiyaamaa fi seenaa ummattoota darbanii ibsuuf bu'e."),
    (70, 29, "Al-Ma'aarij", "Al-Ma'arij", "المعارج", 44, "Makkaa", "Sadarkaawwan Ol-Ba'iinsaa", "Gaaffii namni tokko adabbii dhihoo ta'uu irratti gaafateef deebii ta'ee bu'e."),
    (71, 29, "Nuuh", "Nuh", "نوح", 28, "Makkaa", "Nabii Nuuh (A.S.)", "Waamicha Nabii Nuuh halkanii fi guyyaa ummata isaatiif godhe ibsuuf bu'e."),
    (72, 29, "Al-Jinn", "Al-Jinn", "الجن", 28, "Makkaa", "Jinniwwan", "Yeroo garee jinniwwanii Qur'aana dhaggeeffatanii amanatanitti bu'e."),
    (73, 29, "Al-Muzzammil", "Al-Muzzammil", "المزمل", 20, "Makkaa", "Kan Uffata Iti Marate", "Yeroo Rasuulli (S.A.W.) uffata itti maratanii salaata halkanii irratti jajjabeeffaman bu'e."),
    (74, 29, "Al-Muddaththir", "Al-Muddaththir", "المدثر", 56, "Makkaa", "Kan Uffata Haguuggate", "Ajaja akeekkachiisuu fi qulqullinaaf ka'uu Rasuulaaf (S.A.W.) bu'e."),
    (75, 29, "Al-Qiyaamah", "Al-Qiyamah", "القيامة", 40, "Makkaa", "Guyyaa Ka'umsaa", "Kakuu guyyaa Qiyaamaa fi walitti qabamuu Qur'aanaa ibsuuf bu'e."),
    (76, 29, "Al-Insaan", "Al-Insan", "الإنسان", 31, "Madiinaa", "Nama / Insaana", "Uumama namaa fi qananii Jannataa warra gaarii hojjetaniif ibsuuf bu'e."),
    (77, 29, "Al-Mursalaat", "Al-Mursalat", "المرسلات", 50, "Makkaa", "Ergamtoota (Bubbee/Maleykota)", "Dhugaa guyyaa murtii fi jabaachuu dhugaa ibsuuf bu'e."),
    (78, 30, "An-Naba'", "An-Naba", "النبأ", 40, "Makkaa", "Oduu Guddaa (Qiyaamaa)", "Gaaffii mushrikoonni waa'ee Qiyaamaa gaafataniif deebii ta'ee bu'e."),
    (79, 30, "An-Naazi'aat", "An-Nazi'at", "النازعات", 46, "Makkaa", "Warra Lubbuu Baasan", "Kaafamuu du'aan boodaa fi seenaa Muusaa fi Fir'awni ibsuuf bu'e."),
    (80, 30, "'Abasa", "'Abasa", "عبس", 42, "Makkaa", "Fuula Guure", "Yeroo Rasuulli (S.A.W.) namoota guguddoo wajjin dubbachaa namni jaamaan (Ibnu Ummi Maktuum) dhufe bu'e."),
    (81, 30, "At-Takwiir", "At-Takwir", "التكوير", 29, "Makkaa", "Maramuu / Dukkanaa'uu Aduu", "Mallattoo guyyaa Qiyaamaa fi dhugaa wahyii ibsuuf bu'e."),
    (82, 30, "Al-Infitaar", "Al-Infitar", "الإنفطار", 19, "Makkaa", "Tarsa'uu Samii", "Guyyaa hojiin namaa hundi galmaa'ee itti gaafatamu ibsuuf bu'e."),
    (83, 30, "Al-Mutaffifiin", "Al-Mutaffifin", "المطففين", 36, "Makkaa", "Warra Safartuu Hir'isan", "Akeekkachiisa warra safartuu fi madaallii hir'isanii nama miidhan irratti bu'e."),
    (84, 30, "Al-Inshiqaaq", "Al-Inshiqaq", "الانشقاق", 25, "Makkaa", "Dho'uu / Baqaqfamuu Samii", "Guyyaa murtii fi nama hundi gara Rabbii deebi'uu ibsuuf bu'e."),
    (85, 30, "Al-Buruuj", "Al-Buruj", "البروج", 22, "Makkaa", "Gurguddoo Samii / Urjii", "Seenaa Ashaabul Ukhduud (warra boolla ibiddaa) fi qormaata iimaanaa ibsuuf bu'e."),
    (86, 30, "At-Taariq", "At-Tariq", "الطارق", 17, "Makkaa", "Urjii Halkanii (Kan Dhahu)", "Eegumsa nama hunda irratti jiru fi humna uumamaa ibsuuf bu'e."),
    (87, 30, "Al-A'laa", "Al-A'la", "الأعلى", 19, "Makkaa", "Isa Hundaa Ol Ta'e", "Tasbiihii gochuu Rabbii fi dubbisa Qur'aanaa salphaa taasisuu ibsuuf bu'e."),
    (88, 30, "Al-Ghaashiyah", "Al-Ghashiyah", "الغاشية", 26, "Makkaa", "Kan Haguugu (Qiyaamaa)", "Haala warra azaabaa fi warra Jannataa guyyaa murtii ibsuuf bu'e."),
    (89, 30, "Al-Fajr", "Al-Fajr", "الفجر", 30, "Makkaa", "Barii", "Kakuu barii fi adabbii ummattoota darbanii fi qormaata qabeenyaa ibsuuf bu'e."),
    (90, 30, "Al-Balad", "Al-Balad", "البلد", 20, "Makkaa", "Magaalaa (Makkaa)", "Kakuu magaalaa Makkaatiin fi karaa rakkoo keessaa ba'uuf gargaaru ibsuuf bu'e."),
    (91, 30, "Ash-Shams", "Ash-Shams", "الشمس", 15, "Makkaa", "Aduu", "Qulqulleessuu lubbuu (tazkiyaa) fi seenaa ummata Samuud ibsuuf bu'e."),
    (92, 30, "Al-Layl", "Al-Layl", "الليل", 21, "Makkaa", "Halkan", "Garaagarummaa nama kennatuu fi nama don'omuu ibsuuf bu'e."),
    (93, 30, "Ad-Duhaa", "Ad-Duha", "الضحى", 11, "Makkaa", "Bariisaa / Ol-Ba'uu Aduu", "Yeroo wahyii yeroo muraasaaf tursiifamee Rasuulaaf (S.A.W.) tasgabbii kennuuf bu'e."),
    (94, 30, "Ash-Sharh", "Ash-Sharh", "الشرح", 8, "Makkaa", "Ballisuu (Qalbii)", "Tola Rabbii qalbii Rasuulaa (S.A.W.) ballisuu fi rakkoo booda laafina jiru ibsuuf bu'e."),
    (95, 30, "At-Tiin", "At-Tin", "التين", 8, "Makkaa", "Harbuu / Tiinii", "Uumama namaa bareedaa ta'uu fi iimaana + hojii gaarii ibsuuf bu'e."),
    (96, 30, "Al-'Alaq", "Al-'Alaq", "العلق", 19, "Makkaa", "Dhiiga Itichame / Qubsuma", "Aayata jalqabaa Qur'aanaa ('Iqra') fi dhowrii Abuu Jahliin Rasuula dhowwuuf bu'e."),
    (97, 30, "Al-Qadr", "Al-Qadr", "القدر", 5, "Makkaa", "Halkan Qadrii", "Bu'uu Qur'aanaa halkan Qadrii keessatti fi kabaja halkan sanaa ibsuuf bu'e."),
    (98, 30, "Al-Bayyinah", "Al-Bayyinah", "البينة", 8, "Madiinaa", "Ragaa Ifa Ta'e", "Dhufaatii ergaa ifa ta'een warra kitaabaa fi mushrikoota gargar baasuu ibsuuf bu'e."),
    (99, 30, "Az-Zalzalah", "Az-Zalzalah", "الزلزلة", 8, "Madiinaa", "Socho'uu / Hurgufamuu Dachii", "Hurgufamuu dachii guyyaa Qiyaamaa fi madaallii hojii namaa ibsuuf bu'e."),
    (100, 30, "Al-'Aadiyaat", "Al-'Adiyat", "العاديات", 11, "Makkaa", "Warra Fiigan (Fardeen)", "Kijibummaa namaa qabeenya irratti qabu fi gadi baafamuu waan qalbii keessa jiru ibsuuf bu'e."),
    (101, 30, "Al-Qaari'ah", "Al-Qari'ah", "القارعة", 11, "Makkaa", "Kan Onnee Rukutu (Qiyaamaa)", "Guyyaa murtii fi madaallii hojii (miizaana) ibsuuf bu'e."),
    (102, 30, "At-Takaathur", "At-Takathur", "التكاثر", 8, "Makkaa", "Wal-Dorgommii Baay'inaa", "Wal-dorgommii qabeenyaa fi baay'inaa kan nama aakhiraa irraanfachiisu ibsuuf bu'e."),
    (103, 30, "Al-'Asr", "Al-'Asr", "العصر", 3, "Makkaa", "Yeroo / Bara", "Kasaaraa nama hunda irra jiru fi ulaagaalee afur (iimaana, hojii gaarii, gorsa dhugaa fi obsaa) ibsuuf bu'e."),
    (104, 30, "Al-Humazah", "Al-Humazah", "الهمزة", 9, "Makkaa", "Nama Maqaa Xureessu / Hamatu", "Akeekkachiisa nama duubaan nama hamatu fi qabeenya lakkaawwatee abdattu irratti bu'e."),
    (105, 30, "Al-Fiil", "Al-Fil", "الفيل", 5, "Makkaa", "Arba", "Seenaa Abrahaa fi loltoota arbaatiin Ka'baa diiguuf dhufan Rabbii ittisuu ibsuuf bu'e."),
    (106, 30, "Quraysh", "Quraysh", "قريش", 4, "Makkaa", "Gosa Quraysh", "Qananii Quraysh imala gannaa fi bonaa irratti qabdu yaadachiisuu fi Rabbii waaqeffachuu ibsuuf bu'e."),
    (107, 30, "Al-Maa'uun", "Al-Ma'un", "الماعون", 7, "Makkaa", "Gargaarsa Xiqqoo / Meeshaa", "Amala nama guyyaa murtii kijibsiisuu, yatiima dhiibuu, fi gargaarsa dhowwachuu ibsuuf bu'e."),
    (108, 30, "Al-Kawthar", "Al-Kawthar", "الكوثر", 3, "Makkaa", "Kawthar (Qananii Baay'ee)", "Kennama Kawthar Rasuulaaf (S.A.W.) kennamuu fi diinni isaa kutamaa ta'uu ibsuuf bu'e."),
    (110, 30, "An-Nasr", "An-Nasr", "النصر", 3, "Madiinaa", "Gargaarsa (Rabbii)", "Banamuu Makkaa fi namoonni garee gareedhaan Islaamatti seenuu ibsuuf bu'e."),
    (109, 30, "Al-Kaafiruun", "Al-Kafirun", "الكافرون", 6, "Makkaa", "Kaafiroota", "Yeroo mushrikoonni waggaa tokko waaqeffannaa keessan keessa seenna jedhan adda baasuu ibsuuf bu'e."),
    (111, 30, "Al-Masad", "Al-Masad", "المسد", 5, "Makkaa", "Funyoo / Madaa", "Akeekkachiisa Abuu Lahab fi haadha isaa irratti bu'e."),
    (112, 30, "Al-Ikhlaas", "Al-Ikhlas", "الإخلاص", 4, "Makkaa", "Qulqullummaa / Tokkummaa Rabbii", "Gaaffii mushrikoonni waa'ee sanyii fi sifa Rabbii gaafataniif deebii ta'ee bu'e."),
    (113, 30, "Al-Falaq", "Al-Falaq", "الفلق", 5, "Makkaa", "Bariisaa / Subhii", "Sihrii (falfala) fi hamtuu uumama hundaa irraa Rabbiin maganfachuuf bu'e."),
    (114, 30, "An-Naas", "An-Nas", "الناس", 6, "Makkaa", "Ilmaan Namaa", "Waswaasa Sheyxaanaa kan namaa fi jinni irraa dhufu irraa Rabbiin eeggachuuf bu'e."),
]

QARIS = {
    "jabir": {"label": "Jabir (Ali Jabir)", "folder": "Ali_Jaber_64kbps"},
    "sudeysi": {"label": "Sudeysi (As-Sudais)", "folder": "Abdurrahmaan_As-Sudais_192kbps"},
    "shuraimi": {"label": "Shuraimi (Al-Shuraim)", "folder": "Saood_ash-Shuraym_128kbps"},
}

SURAH_BY_NUM = {s[0]: s for s in ALL_114_SURAHS}

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS surah_progress (
            surah_num INTEGER PRIMARY KEY,
            juz INTEGER NOT NULL,
            name_om TEXT NOT NULL,
            name_en TEXT NOT NULL,
            name_ar TEXT NOT NULL,
            ayah_count INTEGER NOT NULL,
            place TEXT NOT NULL DEFAULT 'Makkaa',
            meaning_om TEXT NOT NULL DEFAULT '',
            reason_om TEXT NOT NULL DEFAULT '',
            status TEXT NOT NULL DEFAULT 'Haaraa',
            murajaah_count INTEGER NOT NULL DEFAULT 0
        )
    """)
    cols = {r[1] for r in cur.execute("PRAGMA table_info(surah_progress)").fetchall()}
    if "place" not in cols:
        cur.execute("ALTER TABLE surah_progress ADD COLUMN place TEXT NOT NULL DEFAULT 'Makkaa'")
    if "meaning_om" not in cols:
        cur.execute("ALTER TABLE surah_progress ADD COLUMN meaning_om TEXT NOT NULL DEFAULT ''")
    if "reason_om" not in cols:
        cur.execute("ALTER TABLE surah_progress ADD COLUMN reason_om TEXT NOT NULL DEFAULT ''")

    for s_num, juz_num, n_om, n_en, n_ar, ay_cnt, place, m_om, r_om in ALL_114_SURAHS:
        cur.execute("""
            INSERT OR IGNORE INTO surah_progress (
                surah_num, juz, name_om, name_en, name_ar, ayah_count, place, meaning_om, reason_om
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (s_num, juz_num, n_om, n_en, n_ar, ay_cnt, place, m_om, r_om))
        cur.execute("""
            UPDATE surah_progress
            SET place = ?, meaning_om = ?, reason_om = ?
            WHERE surah_num = ?
        """, (place, m_om, r_om, s_num))

    conn.commit()
    conn.close()

def get_theme():
    return "dark" if session.get("theme", "light") == "dark" else "light"

def get_qari():
    q = session.get("qari", "sudeysi")
    return q if q in QARIS else "sudeysi"

def get_ui_lang():
    ul = session.get("ui_lang", "om")
    return ul if ul in UI_LANGS else "om"

def get_trans_lang():
    ul = get_ui_lang()
    tl = session.get("trans_lang", ul)
    return tl if tl in UI_LANGS else ul

def get_juz_surahs_enriched(juz_num, db_rows_map):
    entries = JUZ_SURAHS_MAP.get(juz_num, [])
    result = []
    for s_num, j_ayah_cnt, j_note, hizb_num, page_num in entries:
        base = SURAH_BY_NUM.get(s_num)
        if not base:
            continue
        _, _, name_om, name_en, name_ar, full_ayah_cnt, place, meaning_om, reason_om = base
        db_r = db_rows_map.get(s_num, {})
        result.append({
            "surah_num": s_num,
            "juz": juz_num,
            "hizb": hizb_num,
            "page_num": page_num,
            "name_om": name_om,
            "name_en": name_en,
            "name_ar": name_ar,
            "ayah_count": j_ayah_cnt,
            "full_ayah_count": full_ayah_cnt,
            "juz_note": j_note,
            "place": place,
            "meaning_om": meaning_om,
            "reason_om": reason_om,
            "status": db_r.get("status", "Haaraa"),
            "murajaah_count": db_r.get("murajaah_count", 0),
        })
    return result

@app.route("/toggle-theme", methods=["POST"])
def toggle_theme():
    session["theme"] = "dark" if get_theme() == "light" else "light"
    next_url = request.form.get("next_url")
    return redirect(next_url if next_url and next_url.startswith("/") else url_for("index"))

@app.route("/set-lang", methods=["POST"])
def set_lang():
    lang_code = request.form.get("lang_code", "om")
    if lang_code in UI_LANGS:
        session["ui_lang"] = lang_code
        session["trans_lang"] = lang_code
    next_url = request.form.get("next_url")
    return redirect(next_url if next_url and next_url.startswith("/") else url_for("index"))

@app.route("/set-qari", methods=["POST"])
def set_qari():
    q = request.form.get("qari", "sudeysi")
    if q in QARIS:
        session["qari"] = q
    next_url = request.form.get("next_url")
    return redirect(next_url if next_url and next_url.startswith("/") else url_for("index"))

@app.route("/set-trans-lang", methods=["POST"])
def set_trans_lang():
    tl = request.form.get("trans_lang", "om")
    if tl in UI_LANGS:
        session["trans_lang"] = tl
    next_url = request.form.get("next_url")
    return redirect(next_url if next_url and next_url.startswith("/") else url_for("index"))

@app.route("/")
def index():
    ui_lang = get_ui_lang()
    t = UI_LANGS.get(ui_lang, UI_LANGS["om"])
    theme = get_theme()
    qari = get_qari()
    trans_lang = get_trans_lang()

    conn = get_db()
    ensure_surah_progress_table()
    all_rows = conn.execute("SELECT * FROM surah_progress ORDER BY surah_num ASC").fetchall()
    db_map = {r["surah_num"]: dict(r) for r in all_rows}
    total = len(all_rows)
    memorized = sum(1 for r in all_rows if r["status"] == "Haffatame")
    in_progress = sum(1 for r in all_rows if r["status"] == "Jalqabame")
    percent = round((memorized / total) * 100, 1) if total else 0

    juz_surah_counts = {}
    juz_ayah_counts = {}
    juz_done_counts = {}
    for j in range(1, 31):
        items = get_juz_surahs_enriched(j, db_map)
        juz_surah_counts[j] = len(items)
        juz_ayah_counts[j] = sum(x["ayah_count"] for x in items)
        juz_done_counts[j] = sum(1 for x in items if x["status"] == "Haffatame")

    conn.close()

    return render_template(
        "index.html",
        t=t,
        ui_lang=ui_lang,
        theme=theme,
        qari=qari,
        qaris=QARIS,
        trans_lang=trans_lang,
        juz_list=list(range(1, 31)),
        juz_surah_counts=juz_surah_counts,
        juz_ayah_counts=juz_ayah_counts,
        juz_done_counts=juz_done_counts,
        total=total,
        memorized=memorized,
        in_progress=in_progress,
        percent=percent,
    )

@app.route("/juz/<int:juz_num>")
def juz_page(juz_num):
    if juz_num < 1 or juz_num > 30:
        return redirect(url_for("index"))

    ui_lang = get_ui_lang()
    t = UI_LANGS.get(ui_lang, UI_LANGS["om"])
    theme = get_theme()
    qari = get_qari()
    trans_lang = get_trans_lang()

    conn = get_db()
    ensure_surah_progress_table()
    all_rows = conn.execute("SELECT * FROM surah_progress ORDER BY surah_num ASC").fetchall()
    db_map = {r["surah_num"]: dict(r) for r in all_rows}
    juz_surahs = get_juz_surahs_enriched(juz_num, db_map)
    conn.close()

    return render_template(
        "juz_page.html",
        t=t,
        ui_lang=ui_lang,
        theme=theme,
        qari=qari,
        qaris=QARIS,
        trans_lang=trans_lang,
        juz_num=juz_num,
        juz_surahs=juz_surahs,
    )

@app.route("/update/<int:surah_num>", methods=["POST"])
def update_surah(surah_num):
    action = request.form.get("action")
    juz_num = request.form.get("juz_num", "30")
    conn = get_db()
    if action == "start":
        conn.execute("UPDATE surah_progress SET status = 'Jalqabame' WHERE surah_num = ?", (surah_num,))
    elif action == "done":
        conn.execute("UPDATE surah_progress SET status = 'Haffatame' WHERE surah_num = ?", (surah_num,))
    elif action == "reset":
        conn.execute("UPDATE surah_progress SET status = 'Haaraa', murajaah_count = 0 WHERE surah_num = ?", (surah_num,))
    elif action == "murajaah":
        conn.execute("UPDATE surah_progress SET murajaah_count = murajaah_count + 1 WHERE surah_num = ?", (surah_num,))
    conn.commit()
    conn.close()
    return redirect(url_for("juz_page", juz_num=juz_num))

@app.route("/api/surah/<int:surah_num>/ayahs")
def api_surah_ayahs(surah_num):
    meta = SURAH_BY_NUM.get(surah_num)
    if not meta:
        return jsonify({"error": "Surah not found"}), 404
    _, _, name_om, name_en, name_ar, ayah_count, place, meaning_om, reason_om = meta
    fallback_ayahs = []
    for i in range(1, ayah_count + 1):
        ar_txt = "الم" if (surah_num == 2 and i == 1) else ("بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ" if (surah_num == 1 and i == 1) else f"آية ({i}) — {name_ar}")
        om_txt = "الم (Alif, Laam, Miim — qubeewwan addaa kan hiikni isaanii Rabbii qofaan beekamu)." if (surah_num == 2 and i == 1) else ("Maqaa Rabbii (Allaah) isa baay'ee araaramaa, rahmata godhaa ta'een jalqaba." if (surah_num == 1 and i == 1) else f"{name_om} ({place}) — Aayata {i}ffaa: hiika aayata kanaa.")
        fallback_ayahs.append({
            "numberInSurah": i,
            "arabic": ar_txt,
            "translations": {
                "om": om_txt,
                "am": "አ.ለ.ም" if (surah_num == 2 and i == 1) else ("በአላህ ስም እጅግ በጣም ርኅሩህ፣ በጣም አዛኝ በሆነው እጀምራለሁ።" if (surah_num == 1 and i == 1) else f"{name_ar} — አንቀጽ {i}።"),
                "en": "Alif, Lam, Meem." if (surah_num == 2 and i == 1) else ("In the name of Allah, the Entirely Merciful, the Especially Merciful." if (surah_num == 1 and i == 1) else f"{name_en} — Ayah {i}."),
                "so": "Alif, Laam, Miim." if (surah_num == 2 and i == 1) else ("Waxaan ku bilaabayaa magaca Eebbe ee naxariista guud iyo midka gaaraba leh." if (surah_num == 1 and i == 1) else f"{name_en} — Aayadda {i}."),
                "ar": ar_txt,
            },
        })
    return jsonify({
        "surah_num": surah_num,
        "name_om": name_om,
        "name_en": name_en,
        "name_ar": name_ar,
        "ayah_count": ayah_count,
        "place": place,
        "meaning_om": meaning_om,
        "reason_om": reason_om,
        "ayahs": fallback_ayahs,
    })



@app.route("/manifest.json")
def manifest():
    data = {
        "name": "Quran Hifz & Muraja'ah",
        "short_name": "Quran Hifz",
        "start_url": "/",
        "scope": "/",
        "display": "standalone",
        "background_color": "#0f172a",
        "theme_color": "#16a34a",
        "icons": [
            {
                "src": "/icon-192.png",
                "sizes": "192x192",
                "type": "image/png",
                "purpose": "any maskable"
            },
            {
                "src": "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 512 512'%3E%3Cdefs%3E%3ClinearGradient id='g' x1='0' y1='0' x2='1' y2='1'%3E%3Cstop offset='0%25' stop-color='%2316a34a'/%3E%3Cstop offset='55%25' stop-color='%230284c7'/%3E%3Cstop offset='100%25' stop-color='%23ea580c'/%3E%3C/linearGradient%3E%3C/defs%3E%3Crect width='512' height='512' rx='112' fill='url(%23g)'/%3E%3Crect x='46' y='46' width='420' height='420' rx='84' fill='rgba(255,255,255,0.16)' stroke='rgba(255,255,255,0.45)' stroke-width='8'/%3E%3Ctext x='256' y='315' text-anchor='middle' font-size='205' font-family='serif' fill='%23ffffff'%3E%D9%82%3C/text%3E%3C/svg%3E",
                "sizes": "512x512",
                "type": "image/png",
                "purpose": "any maskable"
            }
        ]
    }
    return jsonify(data)




@app.route("/favicon.ico")
def favicon():
    return ("", 204)



def ensure_surah_progress_table():
    conn = sqlite3.connect(DB_PATH)
    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS surah_progress (
                surah_num INTEGER PRIMARY KEY,
                status TEXT DEFAULT 'Haaraa',
                murajaah_count INTEGER DEFAULT 0,
                updated_at TEXT
            )
        """)
        for s_num in range(1, 115):
            conn.execute(
                "INSERT OR IGNORE INTO surah_progress (surah_num, status, murajaah_count) VALUES (?, 'Haaraa', 0)",
                (s_num,)
            )
        conn.commit()
    finally:
        conn.close()

ensure_surah_progress_table()


def _build_simple_png(size):
    import zlib, struct
    w = h = size
    raw = bytearray()
    for _ in range(h):
        raw.append(0)
        for _ in range(w):
            raw.extend((22, 163, 74, 255))
    def chunk(tag, data):
        return struct.pack("!I", len(data)) + tag + data + struct.pack("!I", zlib.crc32(tag + data) & 0xffffffff)
    ihdr = struct.pack("!IIBBBBB", w, h, 8, 6, 0, 0, 0)
    idat = zlib.compress(bytes(raw), level=6)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b"")

@app.route("/icon-192.png")
def icon_192():
    return app.response_class(_build_simple_png(192), mimetype="image/png")

@app.route("/icon-512.png")
def icon_512():
    return app.response_class(_build_simple_png(512), mimetype="image/png")


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=True)
