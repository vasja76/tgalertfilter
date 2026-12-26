"""
ТРЕФИ — Telegram-бот: следит за каналами и воздушными тревогами.

======================================================================
ВЕРСИЯ 6.07 (20261223)
======================================================================
В этой версии: /now всегда показывает состояние обоих районов (Киев и Фастовский
р-н), независимо от /2 on|off|weekend.
Код: 2546 строк, 1475 без комментариев.

======================================================================
ЧТО ДЕЛАЕТ БОТ
======================================================================
1. КЛЮЧЕВЫЕ СЛОВА. Читает каналы из TARGET_CHANNELS (через ваш аккаунт,
   библиотека Telethon). Если в новом посте есть ключевое слово, бот
   присылает этот пост в ваш общий чат/канал (MY_TELEGRAM_ID).
   ИСКЛЮЧЕНИЯ (🚫): перед поиском бот вырезает их из копии текста, чтобы
   убрать ложные срабатывания. Например, исключение «київщин» не даёт слову
   «ціль на київ» сработать на «ціль на київщину», а в «ціль на київ і на
   київщину» слово по-прежнему найдётся. Пост приходит в исходном виде.
   ОТКЛЮЧЕНИЕ: слово (или исключение), начинающееся с «#», бот пропускает,
   как закомментированное. Оно остаётся в таблице, пометки сохраняются.
   Отключить/включить: дописать/убрать «#» в панели Supabase и отправить
   боту /reload. В /list такие слова показываются отдельным блоком 💤.
2. ТРЕВОГИ. Раз в N секунд (/alerts N, по умолчанию 15) спрашивает API
   воздушных тревог (alerts.in.ua)
   и присылает сообщения о тревогах (с типом угрозы и временем) и об отбоях
   для Киева и Фастовского р-на. Сообщения написаны по-русски (так их читает
   Siri), например:
       «🔴 Тревога Фастовский р-н / Красная (баллистика) 20:50:07»
       «🟡 Тревога Киев / Жёлтая (дроны) 20:43:12»
       «🟢 Отбой Фастовский р-н»
   Время из ответа сайта, киевское, с секундами; у «Отбой» времени нет. Если
   сайт не прислал угрозу или время, этой части в сообщении просто нет.
   Тревога без цвета (сайт прислал тревогу, а красный или жёлтый не указал)
   не считается отбоем: приходит «❓ Тревога … / Неопределённая», без звука
   в тихом режиме, как жёлтая.
   Посты из каналов по ключевым словам приходят в исходном виде (на языке
   канала).
3. ПУЛЬС. В общем чате висит закреплённое сообщение: два значка
   (Киев, Фастовский р-н) и время. Если что-то сломалось, вместо него
   показывается список проблем, например «БД, Telegram». Если за последние
   10 минут alerts.in.ua отвечал 429 (слишком много запросов с вашего IP: на
   Render исходящие IP общие для всех сервисов региона), после времени
   показывается «429×число», например «🟢 🟢 14:03 429×3».
4. КОМАНДЫ. Вы пишете боту в ЛИЧНОМ чате с ним, бот отвечает туда же.
   Команды принимаются только с вашего аккаунта.
5. ТИХИЕ СООБЩЕНИЯ ПРОЧИТАННЫМИ. С /sound read бот через ваш аккаунт отмечает
   прочитанными сообщения, отправленные без звука (кроме случая, когда в чате
   есть непрочитанное важное). /sound noread выключает.
6. РЕЖИМЫ ПО ВРЕМЕНИ. Режим «без звука» по расписанию (/sound off 23-6,
   /sound weekend off) и второй район по выходным (/2 weekend) включаются и выключаются сами,
   без сообщений в чат.
7. ЖУРНАЛ ОСТАНОВКИ. При остановке бота в журнал Render пишется причина:
   «Получен сигнал остановки (SIGTERM)…» (остановку или перезапуск сделал
   Render или вы), «Telethon отключился, программа завершается» (клиент
   Telegram отключился, программа закончилась сама) или «Telethon err: …»
   (ошибка Telethon). Если перед новым запуском нет ни одной такой строки,
   процесс убили жёстко (например, из-за нехватки памяти).
8. ОТЧЁТ И ЖУРНАЛ КОМАНД. Бот считает каждый запрос к alerts.in.ua (успех, 429,
   таймаут, другая ошибка, время ответа). Отчёт за последние 60 минут
   приходит по команде /report (данные хранятся в памяти и обнуляются при
   перезапуске бота): сколько запросов ушло (и сколько ожидалось при текущей паузе), сколько
   ответов каждого вида, время ответа, самая долгая пауза без успешного ответа,
   время каждого 429 и исходящий IP. Каждая команда и первая строка ответа на
   неё тоже пишутся в журнал.
9. ВЕБХУК ukrainealarm.com. Адрес приёма: /webhook/ukrainealarm (подписка делается
   один раз в swagger api.ukrainealarm.com: POST /api/v3/webhook, поле webHookUrl).
   Подпись каждого пуша проверяется публичным ключом из переменной окружения
   WEBHOOK_PUBLIC_KEY_PEM. Режим /webhook: log (по умолчанию) — пуши только в
   журнал; on — пуш сразу превращается в сообщение (цвет и время события из
   пуша); off — пуши игнорируются. Опрос alerts.in.ua работает как раньше. Бот
   помнит, о каком статусе района уже сообщил, и не повторяет его, даже если
   тот же статус пришёл от второго источника; отстающий источник ложного
   «Отбоя» не даёт (каждый источник сравнивается со своим прошлым ответом).

======================================================================
ГДЕ ЧТО ХРАНИТСЯ
======================================================================
Настройки и ключевые слова лежат в базе Supabase (две таблицы).
Бот читает их при запуске и держит копию в памяти (KEYWORDS, BOT_SETTINGS).
Команды из Telegram меняют и базу, и память. Если вы правили таблицы
вручную в панели Supabase, отправьте боту /reload.

В КОДЕ (раздел 3) задаются: каналы для слежения (TARGET_CHANNELS), районы
тревог (REGIONS) и запасной список слов (DEFAULT_KEYWORDS). Если Supabase
недоступен при запуске, бот работает на запасном списке слов и раз в 5 минут
пробует подключиться к базе заново; в пульсе при этом написано «БД».

SQL для создания таблиц (выполняется один раз в Supabase -> SQL Editor):

    CREATE TABLE bot_settings (
        key   TEXT PRIMARY KEY,
        value TEXT NOT NULL
    );
    CREATE TABLE keywords (
        id    BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
        word  TEXT NOT NULL UNIQUE,
        quiet BOOLEAN NOT NULL DEFAULT false,  -- слово «без звука» (🔕)
        stop  BOOLEAN NOT NULL DEFAULT false   -- исключение (🚫)
    );

Строки в bot_settings:
    alerts = on | off                    — мониторинг тревог
    silent = on | off                    — ручной режим «без звука» (когда нет расписания);
                                           настройки в базе называются silent*, команда — /sound
    silent_window = off | 23:00-06:00    — расписание тихого режима (киевское время)
    silent_weekend = on | off            — в выходные тихо круглосуточно
    silent_read = on | off               — тихие сообщения сразу помечать прочитанными
    silent_override = none | on|2026-11-18T06:00
                                         — ручное on/off при расписании, действует
                                           до указанного времени (служебная строка)
    second = on | off | weekend          — мониторинг второго района (/2)

======================================================================
КОМАНДЫ (пишутся в личном чате с ботом)
======================================================================
    /add слово          добавить ключевое слово (или сделать обычным уже имеющееся)
    /addsilent слово    добавить слово 🔕 (в тихом режиме приходит без звука)
    /addstop слово      добавить исключение 🚫 (вырезается из поста перед поиском)
    /del слово          удалить слово или исключение
    /list               настройки и список слов
    /alerts             состояние мониторинга и пауза между запросами
    /alerts on|off      включить/выключить мониторинг тревог
    /alerts 15          пауза между запросами к alerts.in.ua в секундах (10-120)
    /restart            деплой с очисткой кэша сборки (Clear build cache & deploy)
    /report             отчёт по запросам к alerts.in.ua за последний час
    /webhook            состояние вебхука ukrainealarm.com
    /webhook log|on|off log — пуши только в журнал, on — пуши идут в канал, off — игнорировать
    /sound              состояние звука и подсказка по командам
    /sound on|off       со звуком | без звука (при расписании: до ближайшей границы расписания)
    /sound off 23-6     расписание: без звука в эти часы
    /sound weekend on|off    в выходные без звука круглосуточно (off) | как обычно (on)
    /sound read|noread       тихие сообщения сразу помечать прочитанными (или нет)
    /sound 0            отключить расписание (окно и выходные)
    /2 on|off|weekend   второй район (из REGIONS): всегда / выключен / выключен
                        на выходных (пт 18:00 - пн 07:00, киевское время)
    /now                статус тревог прямо сейчас (внеочередной запрос)
    /reload             перечитать данные из Supabase
    /help               справка

======================================================================
КАРТА ФАЙЛА (разделы идут сверху вниз)
======================================================================
    1. Импорты
    2. Веб-сервер Flask (нужен только хостингу Render)
    3. Переменные окружения и константы
    4. Supabase: чтение и запись данных
    5. Состояние в памяти
    6. Время и расписание тихого режима
    7. Клиент Telegram и отправка сообщений
    8. Мониторинг воздушных тревог
    9. Пульс (закреплённое сообщение)
   10. Проверка здоровья и фоновые циклы
   11. Команды управления
   12. Отслеживание каналов
   13. Запуск
"""

# ============================================================
# 1. ИМПОРТЫ
# ============================================================

import asyncio                              # асинхронная работа: все циклы бота
import logging                              # фильтр строк журнала Flask
import base64                               # подпись вебхука приходит в Base64
import json                                 # разбор тела вебхука
import os                                   # чтение переменных окружения
import re                                   # разбор времени в /sound off 23-6
import signal                                # сигнал остановки от Render (SIGTERM)
import time                                 # time.time() — секунды для таймеров
import threading                            # поток для Flask и блокировка пульса
from collections import deque               # очередь времён запросов к API тревог
from datetime import datetime, timezone, timedelta   # работа со временем

from flask import Flask, request            # веб-сервер для Render (и приём вебхука)
from telethon import TelegramClient, events # клиент Telegram (ваш аккаунт)
from telethon.sessions import StringSession # сохранённый вход без телефона
from telethon.tl.functions.messages import GetPeerDialogsRequest   # сколько прочитано в чате
from telethon.tl.types import InputDialogPeer
import requests                             # запросы к Bot API Telegram
from alerts_in_ua import AsyncClient as AlertsClient   # API воздушных тревог
from supabase import create_client, Client  # база данных Supabase
try:
    # Проверка подписи вебхука. Если библиотеки нет (не добавлена в requirements.txt),
    # бот работает как раньше, а вебхук отвечает ошибкой.
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import padding
    from cryptography.exceptions import InvalidSignature
    CRYPTO_OK = True
except Exception:
    CRYPTO_OK = False


# ============================================================
# 2. ВЕБ-СЕРВЕР FLASK (нужен только для Render)
# ============================================================
# Render требует, чтобы приложение отвечало на HTTP-запросы. Эта страница
# ничего не делает, кроме ответа «я жив». К работе бота отношения не имеет.

app = Flask(__name__)


class _HideWebhookAccessLog(logging.Filter):
    """Flask пишет в журнал каждый входящий запрос; пушей вебхука приходит много
    (по всей стране), поэтому эти строки убираем. Остальные (пинг крона и т.д.) остаются."""
    def filter(self, record):
        return "/webhook/ukrainealarm" not in record.getMessage()


logging.getLogger("werkzeug").addFilter(_HideWebhookAccessLog())


@app.route('/')
def home():
    """Ответ на проверку Render и на пинг cron-job.org. Время последнего GET
    запоминаем для пульса (HEAD-проверки Render не считаем)."""
    global LAST_PING_TS
    if request.method == "GET":
        LAST_PING_TS = time.time()
    return "Bot is running 24/7!", 200


def run_flask():
    """Запускает веб-сервер. Работает в отдельном потоке (см. раздел 13),
    чтобы не мешать Telegram-клиенту."""
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port, use_reloader=False)


# ============================================================
# 3. ПЕРЕМЕННЫЕ ОКРУЖЕНИЯ И КОНСТАНТЫ
# ============================================================
# Версия бота (то же число в шапке файла, в строке «ВЕРСИЯ»).
VERSION = "6.07 (20261223)"

# Переменные окружения задаются на Render (Environment). В коде их менять
# не нужно.

API_ID = int(os.environ.get("API_ID"))              # Telegram API: api_id
API_HASH = os.environ.get("API_HASH")               # Telegram API: api_hash
BOT_TOKEN = os.environ.get("BOT_TOKEN")             # токен бота от @BotFather
MY_TELEGRAM_ID = int(os.environ.get("MY_TELEGRAM_ID"))  # ID общего чата/канала
SESSION_STRING = os.environ.get("SESSION_STRING")   # вход вашего аккаунта
ALERTS_API_TOKEN = os.environ.get("ALERTS_API_TOKEN")   # токен alerts.in.ua
RENDER_API_KEY = os.environ.get("RENDER_API_KEY")       # ключ API Render (для /restart), необязательный
# Публичный ключ ukrainealarm.com для проверки подписи вебхука (файл webhook-public.pem
# целиком, со строками BEGIN и END). Необязательный: без него пуши отклоняются.
WEBHOOK_PUBLIC_KEY_PEM = os.environ.get("WEBHOOK_PUBLIC_KEY_PEM", "")
RENDER_SERVICE_ID = os.environ.get("RENDER_SERVICE_ID", "srv-dbaspku7bikc73ar3kbg")   # номер сервиса в Render

# SUPABASE_KEY — секретный ключ (service_role / secret). Он обходит RLS и
# должен храниться только на сервере.
SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY")

# Числовой ID бота — это начало токена до двоеточия. Он же является
# chat_id личного чата с ботом (по нему мы узнаём, что команда пришла
# именно оттуда).
BOT_USER_ID = int(BOT_TOKEN.split(":")[0])

# Каналы, за которыми следит бот. Это ЧУЖИЕ каналы (по username).
# Ваш собственный канал здесь не указывается: он задан числом MY_TELEGRAM_ID.
TARGET_CHANNELS = [
    "@war_monitor",
    "@kievreal1",
    "@truexanewsua",
    # "@tgalertfilter",   # ОТКЛЮЧЁН (в прежних версиях тоже был закомментирован).
    #                     # Если это ваш собственный канал, включать нельзя: бот
    #                     # читал бы свои же сообщения и мог бы зациклиться.
]

# ЗАПАСНОЙ список ключевых слов. Основной список хранится в Supabase;
# этот используется, только если база недоступна при запуске бота.
# Все слова в нижнем регистре. Пробел или «!» на конце слова важны:
# "на київ!" и "на київ" — разные слова. Слова-комментарии отключены.
DEFAULT_KEYWORDS = [
    "загроза балістики",
    "балістична загроза",
    "київ — спуск балістики",
    "київ - спуск балістики",
    "нивки",
    "нивок",
    "нивка",
    "онікс—м",
    "онікс-м",
    "циркони київ",
    "циркон київ",
    "циркон — київ",
    "на київ циркони",
    "циркони на київ",
    "вихід циркон",
    "київ кр",
    "кр київ",
    "зліт міг",
    "кинджал",
    "на київ!",
    "вектор київ!",
    # Отключённые слова из прежних версий:
    # "на київ ",
    # "далі київ ",
    # "на столицю",
    # "вектор київ ",
    # "у київ ",
    # "до києва",
]

# РАЙОНЫ, за которыми следит бот (обычно два). Чтобы сменить район,
# поправьте эту таблицу и задеплойте код.
# Формат строки:  (номер региона, "название", "запасной поиск")
#   номер региона  — location_uid из API alerts.in.ua (Киев = 31)
#   название       — как район назван в сообщениях о тревогах
#   запасной поиск — НЕобязательно: часть названия из API строчными буквами;
#                    срабатывает, если номер вдруг не совпал.
#                    Пишется по-украински, как в API (в сообщениях не
#                    показывается). Можно не указывать, например: (31, "Киев")
# Порядок важен: первый район — первый значок в пульсе.
REGIONS = [
    (31, "Киев", "м. київ"),
    (77, "Фастовский р-н", "фастів"),
]


def _build_districts(regions):
    """Превращает таблицу REGIONS в список словарей, с которыми работает код.

    key        — внутреннее имя района ("r31"), по нему хранится статус
    name       — название для сообщений
    uid        — номер региона в API
    title_part — запасной поиск по названию ("" — не используется)"""
    districts = []
    for uid, name, *rest in regions:
        districts.append({
            "key": f"r{uid}",
            "name": name,
            "uid": int(uid),
            "title_part": rest[0].lower() if rest else "",
        })
    return districts


# Готовый список районов, который используют остальные разделы кода.
WATCHED_DISTRICTS = _build_districts(REGIONS)

# Настройки по умолчанию (используются, пока в таблице нет своей строки).
#   alerts: on | off — мониторинг тревог
#   silent: on | off — ручной тихий режим (действует, когда расписания нет).
#           В тихом режиме без звука приходят «Отбой», жёлтые тревоги и слова
#           с пометкой 🔕. Красные тревоги всегда со звуком.
#   silent_window: off | «23:00-06:00» — расписание тихого режима
#           (/sound off 23-6; /sound 0 отключает расписание).
#   silent_weekend: on | off — в выходные тихо круглосуточно (/sound weekend
#           off = on в базе). Границы выходных: WEEKEND_START и WEEKEND_END. Работает
#           вместе с расписанием: тихо, если сейчас окно ИЛИ выходные.
#   alerts_interval: число секунд — пауза между запросами к alerts.in.ua
#           (/alerts 15; от 10 до 120). Лимит сайта: 12 запросов в минуту с IP.
#   silent_read: on | off — тихие сообщения (без звука) сразу помечаются
#           прочитанными (/sound read|noread), чтобы непрочитанное значило
#           «важное». Если важное ещё не прочитано, тихие не помечаются.
#   silent_override: none | «on|2026-11-18T06:00» — ручное включение или
#           выключение (/sound off|on) при заданном расписании: действует
#           до ближайшей границы расписания (указана киевским временем),
#           потом снова управляет расписание.
#   webhook: log | on | off — вебхук ukrainealarm.com: log — пуши только пишутся в
#           журнал, on — пуши превращаются в сообщения, off — игнорируются (/webhook).
#   second: on | off | weekend — мониторинг ВТОРОГО района из REGIONS
#           (weekend = на выходных НЕ отслеживается, в остальное время
#           отслеживается; границы выходных: WEEKEND_START и WEEKEND_END).
DEFAULT_SETTINGS = {
    "alerts": "on",
    "silent": "off",
    "silent_window": "off",
    "silent_weekend": "off",
    "silent_read": "off",
    "alerts_interval": "15",
    "silent_override": "none",
    "second": "on",
    "webhook": "log",
}

# Лимит запросов к API тревог в минуту (нужен только команде /now:
# она не даст вместе с обычным опросом превысить этот лимит).
API_LIMIT_PER_MIN = 10

# Максимальная длина сообщения, которую бот отправляет. У Telegram предел
# 4096 символов; берём с запасом, чтобы длинный пост не пропал из-за префикса.
MAX_MESSAGE_LEN = 4000


# ============================================================
# 4. SUPABASE: ЧТЕНИЕ И ЗАПИСЬ ДАННЫХ
# ============================================================
# Правила для всех функций этого раздела:
#   * при ошибке БД бот НЕ падает, а пишет в лог и возвращает None / False;
#   * функции чтения при ошибке возвращают None (а не пустой список), чтобы
#     сбой базы не стёр рабочий список слов в памяти;
#   * функции синхронные, поэтому в async-коде вызываются через
#     asyncio.to_thread (иначе они блокировали бы весь бот).

# Клиент базы. Если ключи не заданы, supabase = None и бот работает без БД
# (со списком слов из памяти, то есть пустым).
supabase: Client = (
    create_client(SUPABASE_URL, SUPABASE_KEY)
    if SUPABASE_URL and SUPABASE_KEY else None
)
if not supabase:
    print("ВНИМАНИЕ: SUPABASE_URL/SUPABASE_KEY не заданы, бот работает на запасном списке слов.", flush=True)

# Результат ПОСЛЕДНЕГО реального обращения к БД (старт, команды, суточный
# запрос). Пульс только читает этот флаг и сам в базу не ходит.
DB_OK = supabase is not None


def _db_ok(flag):
    """Запоминает, удалось ли последнее обращение к БД (True / False)."""
    global DB_OK
    DB_OK = flag


def db_get_settings():
    """Читает таблицу bot_settings.

    Возвращает словарь настроек (значения по умолчанию + строки из таблицы)
    или None при ошибке БД."""
    if not supabase:
        return dict(DEFAULT_SETTINGS)
    try:
        res = supabase.table("bot_settings").select("key, value").execute()
        _db_ok(True)
        settings = dict(DEFAULT_SETTINGS)
        settings.update({row["key"]: row["value"] for row in res.data})
        return settings
    except Exception as e:
        print(f"DB settings err: {e}", flush=True)
        _db_ok(False)
        return None


def db_get_keywords():
    """Читает таблицу keywords.

    Возвращает кортеж (ключевые слова, множество «тихих» слов 🔕, исключения 🚫,
    отключённые слова) или None при ошибке БД. Слова, начинающиеся с «#»,
    считаются отключёнными: в поиске они не участвуют. Если в таблице нет колонок quiet или stop, это тоже
    считается ошибкой (бот перейдёт на запасной список и в пульсе будет «БД»):
    так исключения не превратятся тихо в обычные ключевые слова."""
    if not supabase:
        return [], set(), [], []
    try:
        res = supabase.table("keywords").select("word, quiet, stop").execute()
        _db_ok(True)

        words = []      # ключевые слова
        quiet = set()   # из них помеченные 🔕
        stops = []      # исключения
        disabled = []   # отключённые (начинаются с «#»)
        for row in res.data:
            word = row.get("word") or ""
            # Пустые слова отбрасываем: "" содержится в любой строке,
            # и бот реагировал бы на каждое сообщение.
            if not word.strip():
                continue
            word = word.lower()     # текст постов тоже сравнивается в нижнем регистре
            if word.startswith("#"):
                disabled.append(word)   # как закомментированная строка: пропускаем
                continue
            if row.get("stop"):
                stops.append(word)
                continue
            words.append(word)
            if row.get("quiet"):
                quiet.add(word)
        return words, quiet, stops, disabled
    except Exception as e:
        print(f"DB keywords err: {e}", flush=True)
        _db_ok(False)
        return None


def db_add_keyword(word, kind="normal"):
    """Добавляет слово или меняет его тип (если оно уже есть).

    kind: "normal" — обычное слово, "quiet" — слово 🔕, "stop" — исключение 🚫.
    Оба флага (quiet и stop) пишутся всегда, поэтому смена типа
    полностью заменяет прежний.
    Возвращает True/False (получилось или нет)."""
    if not supabase:
        return False
    try:
        payload = {"word": word, "quiet": kind == "quiet", "stop": kind == "stop"}
        supabase.table("keywords").upsert(payload, on_conflict="word").execute()
        _db_ok(True)
        return True
    except Exception as e:
        print(f"DB add keyword err: {e}", flush=True)
        _db_ok(False)
        return False


def db_del_keyword(word):
    """Удаляет слово. Возвращает число удалённых строк (0 — такого слова
    не было) или None при ошибке БД."""
    if not supabase:
        return None
    try:
        res = supabase.table("keywords").delete().eq("word", word).execute()
        _db_ok(True)
        return len(res.data or [])
    except Exception as e:
        print(f"DB del keyword err: {e}", flush=True)
        _db_ok(False)
        return None


def db_set_setting(key, value):
    """Записывает одну настройку в bot_settings (создаёт или обновляет строку).
    Возвращает True/False."""
    if not supabase:
        return False
    try:
        supabase.table("bot_settings").upsert(
            {"key": key, "value": value}, on_conflict="key"
        ).execute()
        _db_ok(True)
        return True
    except Exception as e:
        print(f"DB set setting err: {e}", flush=True)
        _db_ok(False)
        return False


def db_ping():
    """Лёгкий запрос раз в сутки (см. db_keepalive_loop): бесплатный Supabase
    усыпляет проект после недели без активности. Заодно обновляет флаг DB_OK.
    Возвращает True/False."""
    if not supabase:
        return False
    try:
        supabase.table("bot_settings").select("key").limit(1).execute()
        _db_ok(True)
        return True
    except Exception as e:
        print(f"DB ping err: {e}", flush=True)
        _db_ok(False)
        return False


# ============================================================
# 5. СОСТОЯНИЕ В ПАМЯТИ
# ============================================================
# Здесь все «глобальные переменные» бота. Функции, которые их меняют,
# объявляют их через `global`.

# --- Данные из БД (загружаются один раз при старте файла) ---
_initial_keywords = db_get_keywords()
_initial_settings = db_get_settings()

# USING_FALLBACK = True: БД не ответила при запуске, бот работает на запасном
# списке слов (DEFAULT_KEYWORDS) и настройках по умолчанию. Пока флаг
# поднят, heartbeat_loop раз в 5 минут пробует прочитать БД заново.
USING_FALLBACK = (not supabase) or _initial_keywords is None or _initial_settings is None

# KEYWORDS        — список ключевых слов (нижний регистр)
# QUIET_KEYWORDS  — те из них, что помечены 🔕 (без звука в тихом режиме)
# STOP_WORDS      — исключения 🚫: вырезаются из текста поста перед поиском слов
#                   (запасного списка исключений нет: при отказе БД их нет)
# DISABLED_WORDS  — отключённые слова (в таблице начинаются с «#»): не участвуют
#                   в поиске, только показываются в /list
if (not supabase) or _initial_keywords is None:
    KEYWORDS, QUIET_KEYWORDS, STOP_WORDS, DISABLED_WORDS = list(DEFAULT_KEYWORDS), set(), [], []
else:
    KEYWORDS, QUIET_KEYWORDS, STOP_WORDS, DISABLED_WORDS = _initial_keywords
# BOT_SETTINGS — настройки: {"alerts": "on", "silent": "off", ...}
BOT_SETTINGS = _initial_settings or dict(DEFAULT_SETTINGS)

# --- Тревоги ---
ALERTS_CLIENT = None            # клиент API тревог (создаётся в цикле тревог, им же пользуется /now)
ALERTS_LAST_OK = time.time()    # когда API тревог отвечал в последний раз (для пульса)
ALERTS_EVENTS = deque()         # итоги запросов к alerts.in.ua за 2 часа: (время, вид, секунд, источник)
                                # вид: "ok" | "429" | "timeout" | "err"; источник: "poll" (опрос) | "now" (/now)
START_TIME = time.time()        # когда запущен бот (для отчёта)
LAST_PING_TS = time.time()      # когда последний раз пришёл GET / (пинг cron-job.org); при старте = запуск
API_REQUEST_TIMES = deque()     # времена запросов к API за последнюю минуту (для лимита)
ALERTS_FIRST_POLL_DONE = None   # событие «первый опрос выполнен» (создаётся при запуске)
ANNOUNCED = {d["key"]: None for d in WATCHED_DISTRICTS}   # о каком статусе районов УЖЕ сообщили в канал
                                # (общее для опроса и вебхука: одно и то же дважды не шлём)
POLL_SEEN = {d["key"]: None for d in WATCHED_DISTRICTS}   # что показал прошлый опрос alerts.in.ua
_UNSEEN = object()              # метка в POLL_SEEN: «пусть ближайший опрос заново решит, о чём сообщить»
ALERT_LOCK = None               # asyncio.Lock: опрос и вебхук не решают одновременно (создаётся в цикле тревог)
MAIN_LOOP = None                # главный цикл asyncio: сюда Flask передаёт пуши вебхука
HOOK_EVENTS = deque()           # итоги пушей за 2 часа: (время, вид, задержка с)
                                # вид: "ours" | "other" | "badsig" | "dup" | "bad"
HOOK_SEEN_SIGS = {}             # подписи недавних пушей (защита от повторной доставки)

# --- Пульс ---
HEARTBEAT_MESSAGE_ID = None     # ID закреплённого сообщения (None — ещё не создано)
LAST_PULSE_TEXT = None          # текст, который сейчас показан в пульсе
HEARTBEAT_LOCK = threading.Lock()   # пульс обновляют два цикла: блокировка исключает дубли
PULSE_LEVELS = {}               # статус районов в пульсе: {"r31": None|"yellow"|"red"|"unknown", ...}
LAST_HEALTH_PROBLEMS = []       # список проблем из последней проверки здоровья

# --- Команды ---
ADMIN_CHAT_ID = None            # ID вашего аккаунта; сюда уходят ответы на команды
                                # (личный чат с ботом). Заполняется при запуске.


def setting(key):
    """Значение настройки из памяти ("alerts" или "silent");
    если её нет — значение по умолчанию."""
    return BOT_SETTINGS.get(key, DEFAULT_SETTINGS[key])


def monitoring_enabled():
    """True, если мониторинг тревог должен работать: задан токен
    и не выключен командой /alerts off."""
    return bool(ALERTS_API_TOKEN) and setting("alerts") != "off"


# ============================================================
# 6. ВРЕМЯ И РАСПИСАНИЕ ТИХОГО РЕЖИМА
# ============================================================

def kyiv_from_utc(utc):
    """Переводит время UTC в киевское с учётом летнего/зимнего времени.

    Переход происходит в последнее воскресенье марта и октября в 01:00 UTC.
    Летом киевское время = UTC+3, зимой = UTC+2."""
    def last_sunday(month):
        # Берём 31-е число (в марте и октябре оно есть) и отступаем назад
        # до воскресенья: weekday() у воскресенья = 6.
        d = datetime(utc.year, month, 31, 1, 0, tzinfo=timezone.utc)
        return d - timedelta(days=(d.weekday() + 1) % 7)

    summer = last_sunday(3) <= utc < last_sunday(10)
    return utc + timedelta(hours=3 if summer else 2)


def kyiv_now():
    """Текущее киевское время (для пульса и расписания тихого режима)."""
    return kyiv_from_utc(datetime.now(timezone.utc))


def _parse_clock(part):
    """Разбирает одну границу времени: '23', '6' или '06:30'.
    Возвращает минуты от полуночи или None, если формат неверный.
    Допускается '24' как конец суток."""
    m = re.fullmatch(r"(\d{1,2})(?::(\d{2}))?", part)
    if not m:
        return None
    hours = int(m.group(1))
    minutes = int(m.group(2) or 0)
    total = hours * 60 + minutes
    if minutes > 59 or total > 1440:
        return None
    return total


def parse_silent_window(text):
    """Разбирает окно тихого режима: '23-6', '23:00-06:00', '22:30-7'.

    Возвращает (начало, конец) в минутах от полуночи или None, если формат
    неверный. Длинные тире (– —) тоже принимаются: iPhone иногда
    подменяет ими обычный дефис."""
    t = text.replace("–", "-").replace("—", "-").replace(" ", "")
    parts = t.split("-")
    if len(parts) != 2:
        return None
    start = _parse_clock(parts[0])
    end = _parse_clock(parts[1])
    if start is None or end is None:
        return None
    # Начало не может быть 24:00, а одинаковые границы окна не задают.
    if start >= 1440 or start == end:
        return None
    return start, end


def format_window(window):
    """(1380, 360) -> '23:00-06:00' (так окно хранится в базе)."""
    return "-".join(f"{m // 60:02d}:{m % 60:02d}" for m in window)


def silent_window_value():
    """Расписание тихого режима: строка окна ('23:00-06:00') или 'off'.

    Совместимость со старым форматом: раньше окно хранилось прямо в настройке
    silent. Если расписание не задано, а в silent лежит не on/off, берём его оттуда."""
    window = setting("silent_window")
    if window == "off":
        old = setting("silent")
        if old not in ("on", "off"):
            return old
    return window


def parse_silent_override(value):
    """Разбирает ручное переключение при заданном расписании ('on|2026-11-18T06:00').

    Возвращает (режим 'on'|'off', до какого времени: datetime без часового
    пояса, киевское время) или None, если переключения нет или значение непонятно."""
    try:
        mode, until = value.split("|", 1)
        if mode not in ("on", "off"):
            return None
        return mode, datetime.strptime(until, "%Y-%m-%dT%H:%M")
    except Exception:
        return None


def active_silent_override(now=None):
    """Ручное переключение (режим, до_времени), если оно ещё действует, иначе None."""
    override = parse_silent_override(setting("silent_override"))
    now = now or kyiv_now()
    if override and now.replace(tzinfo=None) < override[1]:
        return override
    return None


def scheduled_silent(now):
    """Тихо ли сейчас ПО РАСПИСАНИЮ (без учёта ручного переключения).

    Возвращает None, если расписания нет (ни окна /sound off 23-6, ни выходных).
    Иначе True, если сейчас окно ИЛИ выходные (/sound weekend off)."""
    window = parse_silent_window(silent_window_value())
    weekend = setting("silent_weekend") == "on"
    if window is None and not weekend:
        return None
    if weekend and in_weekend(now):
        return True
    if window is None:
        return False
    start, end = window
    minutes = now.hour * 60 + now.minute
    if start < end:
        return start <= minutes < end       # обычное окно, например 6-23
    return minutes >= start or minutes < end    # окно через полночь, например 23-6


def next_silent_boundary(now=None):
    """Ближайший момент, когда расписание ПЕРЕКЛЮЧИТ тихий режим (начало или
    конец окна, начало или конец выходных, но только если состояние при этом
    правда меняется). Возвращает datetime без часового пояса (киевское время).
    До этого момента действует ручное /sound off|on."""
    now = (now or kyiv_now()).replace(tzinfo=None)
    midnight = now.replace(hour=0, minute=0, second=0, microsecond=0)

    # Все границы на ближайшие дни: окно по дням, выходные по неделям.
    candidates = []
    window = parse_silent_window(silent_window_value())
    if window:
        for day in range(8):
            for minute in window:
                candidates.append(midnight + timedelta(days=day, minutes=minute))
    if setting("silent_weekend") == "on":
        monday = midnight - timedelta(days=now.weekday())
        for week in (0, 1):
            for weekday, hour in (WEEKEND_START, WEEKEND_END):
                candidates.append(monday + timedelta(weeks=week, days=weekday, hours=hour))

    later = sorted(c for c in candidates if c > now)
    current = scheduled_silent(now)
    for c in later:
        if scheduled_silent(c) != current:
            return c            # первая граница, на которой состояние меняется
    return later[0] if later else now + timedelta(days=1)


def silent_mode(now=None):
    """True, если СЕЙЧАС сообщения должны приходить без звука.

    Порядок: 1) расписания нет: ручная настройка silent (on / off);
    2) расписание есть и действует ручное переключение (/sound off|on):
    оно, до ближайшей границы расписания; 3) иначе: по расписанию
    (окно /sound off 23-6 или выходные /sound weekend off).
    Параметр now нужен только для тестов (по умолчанию берётся текущее время)."""
    now = now or kyiv_now()
    scheduled = scheduled_silent(now)
    if scheduled is None:
        # Расписания нет (или оно непонятно: например, поправили в таблице
        # вручную). Безопаснее, чтобы всё, кроме явного on, шло со звуком.
        return setting("silent") == "on"

    override = active_silent_override(now)
    if override:
        return override[0] == "on"
    return scheduled


def sound_description():
    """Строка о звуке для /list, например: 'со звуком (постоянно)' или
    'без звука 17:20-08:10 + выходные (пт 18:00 - пн 07:00) (сейчас со звуком, вручную до 08:10)'."""
    raw_window = silent_window_value()
    window = parse_silent_window(raw_window)
    weekend = setting("silent_weekend") == "on"
    if window is None and not weekend:
        manual = setting("silent")
        text = "без звука (постоянно)" if manual == "on" else "со звуком (постоянно)"
        if raw_window not in ("off", manual):
            text += f"; расписание непонятно: {raw_window}"
        return text

    now = kyiv_now()
    parts = []
    if window:
        parts.append(format_window(window))
    if weekend:
        parts.append(f"выходные ({weekend_text()})")
    state = "без звука" if silent_mode(now) else "со звуком"
    text = f"без звука {' + '.join(parts)} (сейчас {state}"
    override = active_silent_override(now)
    if override:
        until = override[1]
        until_text = until.strftime("%H:%M") if until.date() == now.date() else until.strftime("%d.%m %H:%M")
        text += f", вручную до {until_text}"
    return text + ")"


# ВЫХОДНЫЕ для режима /2 weekend: в это время второй район НЕ отслеживается
# (на выходных вы не на работе). Время киевское. Формат: (день недели, час),
# день недели как в weekday(): понедельник = 0, ... пятница = 4, воскресенье = 6.
WEEKEND_START = (4, 18)     # начало: пятница 18:00
WEEKEND_END = (0, 7)        # конец: понедельник 07:00

DAY_NAMES = ["пн", "вт", "ср", "чт", "пт", "сб", "вс"]


def in_weekend(now=None):
    """True, если сейчас выходные (от WEEKEND_START до WEEKEND_END по киевскому
    времени). Окно переходит через конец недели (пт 18:00 -> пн 07:00), поэтому
    время считается в минутах от понедельника 00:00."""
    now = now or kyiv_now()
    minute_of_week = now.weekday() * 1440 + now.hour * 60 + now.minute
    start = WEEKEND_START[0] * 1440 + WEEKEND_START[1] * 60
    end = WEEKEND_END[0] * 1440 + WEEKEND_END[1] * 60
    if start < end:
        return start <= minute_of_week < end
    return minute_of_week >= start or minute_of_week < end


def weekend_text():
    """Границы выходных текстом, например 'пт 18:00 - пн 07:00'."""
    return (f"{DAY_NAMES[WEEKEND_START[0]]} {WEEKEND_START[1]:02d}:00 - "
            f"{DAY_NAMES[WEEKEND_END[0]]} {WEEKEND_END[1]:02d}:00")


def second_name():
    """Название второго района (для сообщений и справки)."""
    return WATCHED_DISTRICTS[1]["name"] if len(WATCHED_DISTRICTS) > 1 else "второй район"


def second_active(now=None):
    """True, если второй район СЕЙЧАС отслеживается.

    Учитывает настройку second: on — всегда, off — никогда, weekend — везде,
    кроме выходных (см. in_weekend). Непонятное значение считается как on
    (безопаснее не пропустить тревогу). Параметр now нужен только для тестов."""
    if len(WATCHED_DISTRICTS) < 2:
        return False
    value = setting("second")
    if value == "off":
        return False
    if value == "weekend":
        return not in_weekend(now)
    return True


def active_districts():
    """Районы, которые отслеживаются сейчас: первый всегда, второй — по
    настройке second. Именно этот список используют опрос тревог, пульс и /now."""
    return WATCHED_DISTRICTS[:1] + (WATCHED_DISTRICTS[1:2] if second_active() else [])


def second_description():
    """Текст о втором районе для /list и /2, например 'on' или
    'weekend (сейчас не отслеживается)'."""
    value = setting("second")
    if value in ("on", "off"):
        return value
    if value == "weekend":
        state = "отслеживается" if second_active() else "не отслеживается"
        return f"weekend (сейчас {state})"
    return f"{value} (непонятное значение, считается on)"


# ============================================================
# 7. КЛИЕНТ TELEGRAM И ОТПРАВКА СООБЩЕНИЙ
# ============================================================

# Клиент Telethon работает от имени ВАШЕГО аккаунта: читает каналы
# и видит ваши команды боту. StringSession хранит вход, поэтому телефон
# и код не запрашиваются.
client = TelegramClient(
    StringSession(SESSION_STRING),
    API_ID,
    API_HASH,
    connection_retries=5,   # сколько раз пытаться переподключиться
    retry_delay=3,          # пауза между попытками, секунд
    auto_reconnect=True     # восстанавливать соединение автоматически
)


def safe_error(e):
    """Текст ошибки для журнала без токена бота. Ошибки requests содержат адрес
    запроса, а в нём токен: в журнал Render он попадать не должен."""
    text = str(e)
    for secret, name in ((BOT_TOKEN, "<BOT_TOKEN>"), (RENDER_API_KEY, "<RENDER_API_KEY>")):
        if secret:
            text = text.replace(secret, name)
    return text


def poll_interval():
    """Пауза между запросами к alerts.in.ua в секундах (настройка /alerts 15)."""
    try:
        return max(10, min(120, int(setting("alerts_interval"))))
    except (TypeError, ValueError):
        return 15


def note_request(kind, started, src="poll"):
    """Записывает итог запроса к alerts.in.ua (для пульса, отчёта и /report).
    kind: "ok" | "429" | "timeout" | "err"; started: время начала запроса;
    src: "poll" (цикл опроса) или "now" (команда /now)."""
    now = time.time()
    ALERTS_EVENTS.append((now, kind, now - started, src))
    border = now - 7200
    while ALERTS_EVENTS and ALERTS_EVENTS[0][0] < border:
        ALERTS_EVENTS.popleft()


def error_kind(e):
    """Вид ошибки запроса: "429", "timeout" или "err"."""
    name = type(e).__name__
    if name == "RateLimitError" or "429" in str(e):
        return "429"
    if isinstance(e, asyncio.TimeoutError) or "imeout" in name:
        return "timeout"
    return "err"


def events_since(seconds):
    """Записи о запросах за последние seconds секунд (копия списка)."""
    border = time.time() - seconds
    return [e for e in list(ALERTS_EVENTS) if e[0] >= border]


def recent_429_count(seconds=600):
    """Сколько ответов 429 от alerts.in.ua было за последние seconds секунд
    (для пульса: 10 минут)."""
    return sum(1 for e in events_since(seconds) if e[1] == "429")


def get_outbound_ip():
    """Исходящий IP сервиса (его видит alerts.in.ua) через api.ipify.org.
    Синхронная: в async-коде вызывать через asyncio.to_thread."""
    try:
        return requests.get("https://api.ipify.org", timeout=5).text.strip()
    except Exception:
        return "не определён"


def build_report(window, ip):
    """Текст отчёта по запросам к alerts.in.ua за последние window секунд."""
    now = time.time()
    span = min(window, now - START_TIME)            # бот мог работать меньше окна
    ev = events_since(window)
    polls = [e for e in ev if e[3] == "poll"]
    ok = [e for e in ev if e[1] == "ok"]
    n429 = [e for e in ev if e[1] == "429"]
    n_timeout = sum(1 for e in ev if e[1] == "timeout")
    n_err = sum(1 for e in ev if e[1] == "err")

    # Самая долгая пауза между успешными ответами: во столько раз тревога
    # могла прийти с опозданием. Крайние записи окна тоже считаются.
    ok_times = [e[0] for e in ok]
    if ok_times:
        edges = [now - span] + ok_times + [now]
        max_gap = max(b - a for a, b in zip(edges, edges[1:]))
        gap_text = f"дольше всего {max_gap:.0f} с"
    else:
        gap_text = "успешных ответов не было"

    # Самая длинная серия неудач подряд.
    streak = best = 0
    for e in sorted(ev):
        streak = streak + 1 if e[1] != "ok" else 0
        best = max(best, streak)

    avg = sum(e[2] for e in ok) / len(ok) if ok else 0
    mx = max((e[2] for e in ev), default=0)
    expected = span / poll_interval()

    def clock(ts):
        return kyiv_from_utc(datetime.fromtimestamp(ts, timezone.utc)).strftime("%H:%M:%S")

    times429 = ", ".join(clock(e[0]) for e in n429[:40]) or "нет"
    if len(n429) > 40:
        times429 += f" ... (всего {len(n429)})"

    # Вебхук ukrainealarm.com: сколько пушей пришло и с какой задержкой от времени события.
    hook = [e for e in list(HOOK_EVENTS) if e[0] >= now - window]
    ours = [e for e in hook if e[1] == "ours"]
    delays = [e[2] for e in ours if e[2] is not None]
    hook_delay = f"{sum(delays) / len(delays):.1f}/{max(delays):.1f} с" if delays else "нет данных"
    last_hook = clock(max(e[0] for e in hook)) if hook else "не было"
    hook_line = (
        f"Вебхук ({setting('webhook')}): пушей {len(hook)}, по нашим районам {len(ours)}, "
        f"подпись не прошла {sum(1 for e in hook if e[1] == 'badsig')}, "
        f"повторов {sum(1 for e in hook if e[1] == 'dup')}; "
        f"задержка (ср/макс) {hook_delay}; последний пуш {last_hook}"
    )

    return (
        f"📊 Отчёт за {span / 60:.0f} мин (версия {VERSION})\n"
        f"Опрос раз в {poll_interval()} с. Запросов: {len(ev)} "
        f"(опрос {len(polls)}, ожидалось ≈{expected:.0f}; /now {len(ev) - len(polls)})\n"
        f"Ответы: 200 — {len(ok)}, 429 — {len(n429)}, таймаут — {n_timeout}, другое — {n_err}\n"
        f"Время ответа: среднее {avg:.1f} с, максимум {mx:.1f} с\n"
        f"Без успешного ответа: {gap_text}, неудач подряд {best}\n"
        f"429 в: {times429}\n"
        f"{hook_line}\n"
        f"Исходящий IP: {ip}"
    )


def bot_api(method, payload):
    """Вызов Bot API Telegram (от имени бота).

    method  — имя метода: sendMessage, editMessageText, pinChatMessage...
    payload — параметры запроса (словарь).
    Возвращает ответ Telegram в виде словаря ({"ok": True, ...}).
    При проблемах с сетью выбрасывает исключение: вызывающий код его ловит."""
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/{method}"
    return requests.post(url, json=payload, timeout=10).json()


def send_telegram_alert(text, silent=False, chat_id=None):
    """Отправляет сообщение от имени бота (синхронно).

    silent  — True: без звука (флаг disable_notification).
    chat_id — куда слать; по умолчанию в общий чат MY_TELEGRAM_ID.
    Возвращает номер отправленного сообщения (или None, если отправка не удалась).
    Ошибки только пишутся в лог: сбой отправки не должен останавливать бота.
    Из async-кода вызывайте notify(), а не эту функцию напрямую."""
    payload = {
        "chat_id": chat_id if chat_id is not None else MY_TELEGRAM_ID,
        "text": text[:MAX_MESSAGE_LEN],
    }
    if silent:
        payload["disable_notification"] = True
    try:
        res = bot_api("sendMessage", payload)
        if not res.get("ok"):
            print(f"Send fail: {res}", flush=True)
            return None
        return res["result"]["message_id"]
    except Exception as e:
        print(f"Send err: {safe_error(e)}", flush=True)
        return None


LAST_LOUD_ID = 0    # номер последнего сообщения со звуком («важного») в общем чате


async def mark_read_if_safe(message_id):
    """Отмечает прочитанными сообщения общего чата до message_id (через ваш аккаунт).

    Telegram хранит только «прочитано до такого-то номера», поэтому нельзя
    пометить одно тихое сообщение и оставить непрочитанным более раннее важное.
    Поэтому, если в чате есть непрочитанное важное (со звуком), ничего не
    трогаем. После перезапуска бот не помнит, какие сообщения были важными:
    тогда ничего не помечаем, пока в чате есть любое непрочитанное.
    Любая ошибка только пишется в лог."""
    try:
        try:
            peer = await client.get_input_entity(MY_TELEGRAM_ID)
        except ValueError:
            await client.get_dialogs()      # заполнить кэш чатов и повторить
            peer = await client.get_input_entity(MY_TELEGRAM_ID)

        res = await client(GetPeerDialogsRequest(peers=[InputDialogPeer(peer)]))
        dialog = res.dialogs[0]
        if LAST_LOUD_ID:
            if LAST_LOUD_ID > dialog.read_inbox_max_id:
                return      # важное ещё не прочитано: тихие не помечаем
        elif dialog.unread_count > 0:
            return          # после перезапуска: что именно непрочитано, неизвестно
        await client.send_read_acknowledge(peer, max_id=message_id)
    except Exception as e:
        print(f"mark_read err: {e}", flush=True)


async def notify(text, silent=False, chat_id=None):
    """Асинхронная обёртка над send_telegram_alert.

    Отправка идёт в отдельном потоке: если у Telegram проблемы с сетью,
    ожидание до 10 секунд не замораживает остальной бот. Возвращает True,
    если сообщение ушло (для тревог: иначе статус не запоминается и отправка повторится).
    В общем чате запоминаем номер последнего сообщения со звуком, а тихие при
    /sound read сразу помечаем прочитанными (см. mark_read_if_safe)."""
    global LAST_LOUD_ID
    message_id = await asyncio.to_thread(send_telegram_alert, text, silent, chat_id)
    if message_id and chat_id is None:
        if not silent:
            LAST_LOUD_ID = message_id
        elif setting("silent_read") == "on":
            await mark_read_if_safe(message_id)
    return bool(message_id)         # True — сообщение ушло в Telegram


# ============================================================
# 8. МОНИТОРИНГ ВОЗДУШНЫХ ТРЕВОГ
# ============================================================
# Как это работает:
#   1. Раз в N секунд (/alerts N) ОДИН запрос к API: он возвращает все активные
#      тревоги по стране.
#   2. Из них выбираем наши районы (WATCHED_DISTRICTS) и получаем статус
#      каждого: None (отбой), "yellow", "red" или "unknown" (тревога есть,
#      а цвет не указан).
#   3. Сравниваем с прошлым статусом. Сообщение отправляется только если
#      статус изменился.
#   4. Районы с одинаковым новым статусом (и одинаковыми угрозой и временем)
#      объединяются в одно сообщение, иначе остаются отдельными.
#   5. К сообщению о тревоге добавляются угрозы (поле threats) и время:
#      «🔴 Тревога Киев / Красная (баллистика) 20:50:07». Время из ответа сайта
#      (UTC), переводится в киевское. Новая тревога (была тишина): время начала
#      тревоги (started_at). Смена цвета: время самой ранней угрозы нового
#      цвета, а если угроз нет, без времени. «Отбой»: без времени.

def api_requests_last_minute():
    """Сколько запросов к API тревог сделано за последние 60 секунд
    (старые записи из очереди удаляются)."""
    now = time.time()
    while API_REQUEST_TIMES and now - API_REQUEST_TIMES[0] > 60:
        API_REQUEST_TIMES.popleft()
    return len(API_REQUEST_TIMES)


def register_api_request():
    """Записывает, что сейчас сделан запрос к API тревог (для лимита)."""
    API_REQUEST_TIMES.append(time.time())


# Названия угроз (поле threats) для сообщений. Слева название из API,
# справа текст в сообщении. Если угрозы нет в таблице, выводится как есть.
THREAT_NAMES = {
    "tactic_aircraft_activity": "ближняя авиация",
    "strategic_aircraft_activity": "дальняя авиация",
    "mig31k_departure": "МиГ-31К",
    "ballistic_missiles": "баллистика",
    "cruise_missiles": "крылатые ракеты",
    "unspecified_missiles": "ракеты",
    "drones": "дроны",
    "guided_aerial_bombs": "КАБы",
    "air_defense": "ПВО",
    "unknown": "неизвестно",
}


def match_alerts(active_alerts, districts=None):
    """Находит тревогу каждого нашего района в списке тревог из API.

    Возвращает {ключ района: тревога} только для районов, которые отслеживаются
    сейчас (active_districts; для /now передаются оба района) и есть в списке.
    Района нет в словаре: у него отбой. Если у района несколько записей,
    берётся последняя."""
    districts = districts or active_districts()
    found = {}
    for alert in active_alerts:
        uid = int(alert.location_uid) if alert.location_uid else 0
        title = (alert.location_title or "").lower()
        for d in districts:
            # Район находим по коду, а если не совпал, то по названию
            # (если запасной поиск задан: пустая строка нашла бы любой район).
            if uid == d["uid"] or (d["title_part"] and d["title_part"] in title):
                found[d["key"]] = alert
                break
    return found


def alert_level_of(alert):
    """Цвет тревоги: "red", "yellow" или "unknown" (тревога есть, а цвет не
    указан или непонятен). None здесь не бывает: тревога в списке есть, значит
    это не отбой."""
    level = str(alert.alert_level or "").lower()
    return level if level in ("red", "yellow") else "unknown"


def compute_current_status(found, districts=None):
    """Статус наших районов по результату match_alerts.

    Возвращает словарь {ключ района: None | "yellow" | "red" | "unknown"} только
    для районов, которые отслеживаются сейчас (active_districts; для /now
    передаются оба района). Если района нет в found, значит у него отбой (None)."""
    return {
        d["key"]: (alert_level_of(found[d["key"]]) if d["key"] in found else None)
        for d in (districts or active_districts())
    }


def _field(obj, name):
    """Поле объекта из ответа API: атрибут (объект библиотеки) или ключ
    словаря. Если поля нет, возвращает None."""
    if isinstance(obj, dict):
        return obj.get(name)
    return getattr(obj, name, None)


def _to_utc(value):
    """Время из ответа API (строка вида «2026-11-18T12:24:06.926Z» или datetime)
    в datetime в UTC. Если времени нет или формат непонятен, возвращает None."""
    try:
        if not value:
            return None
        if isinstance(value, str):
            value = value.replace("Z", "+00:00")
            # Доли секунды приводим ровно к 6 знакам: старые версии Python
            # понимают только 3 или 6 («...31.55272Z» у ukrainealarm не прочиталось бы).
            value = re.sub(r"\.(\d+)", lambda m: "." + (m.group(1) + "000000")[:6], value)
            value = datetime.fromisoformat(value)
        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)
        return value.astimezone(timezone.utc)
    except Exception:
        return None


def alert_suffix(alert, level, new_alert):
    """Хвост сообщения о тревоге: угрозы и время, например « (баллистика) 20:50:07».

    alert     — тревога района из API;
    level     — её цвет ("red", "yellow" или "unknown");
    new_alert — True, если до этого была тишина (новая тревога).
    Время: у новой тревоги время начала тревоги (started_at); при смене цвета
    время самой ранней угрозы нового цвета (если угроз нет, времени нет).
    Если сайт не прислал угрозу или время, этой части нет. Ошибка разбора угроз
    или времени не должна останавливать мониторинг: тогда этой части просто нет."""
    names = []      # названия угроз нужного цвета
    starts = []     # время начала этих угроз
    try:
        for t in _field(alert, "threats") or []:
            t_level = str(_field(t, "level") or "").lower()
            if level != "unknown" and t_level and t_level != level:
                continue            # угроза другого цвета (например, жёлтая при красной тревоге)
            kind = _field(t, "threat_type")
            if kind:
                name = THREAT_NAMES.get(str(kind), str(kind))
                if name not in names:
                    names.append(name)
            started = _to_utc(_field(t, "started_at"))
            if started:
                starts.append(started)
    except Exception as e:
        # Угрозы не разобрались: сообщение уйдёт без них (время всё равно попробуем).
        print(f"alert_suffix threats err: {e}", flush=True)

    when = None
    try:
        if new_alert:
            when = _to_utc(_field(alert, "started_at"))
        elif starts:
            when = min(starts)
    except Exception as e:
        print(f"alert_suffix time err: {e}", flush=True)

    text = ""
    if names:
        text += f" ({', '.join(names)})"
    if when:
        text += " " + kyiv_from_utc(when).strftime("%H:%M:%S")
    return text


# Подписи статусов для команды /now.
STATUS_TEXT = {
    "red": "🔴 красная тревога",
    "yellow": "🟡 жёлтая тревога",
    "unknown": "❓ тревога, цвет не указан",
    None: "🟢 тревоги нет",
}


def format_status(current, districts=None):
    """Текст ответа на /now: статус каждого района по строке."""
    lines = ["📡 Статус тревог сейчас:"]
    for d in (districts or active_districts()):
        level = current[d["key"]]
        lines.append(f'{d["name"]}: {STATUS_TEXT.get(level, "❓ " + str(level))}')
    if setting("alerts") == "off":
        lines.append("\n⚠️ Автомониторинг выключен (/alerts on)")
    return "\n".join(lines)


def build_alert_messages(changes, found, last_status):
    """Готовит сообщения о смене статуса.

    changes     — {ключ района: новый статус} только для изменившихся районов;
    found       — тревоги районов из API (результат match_alerts);
    last_status — прошлые статусы (до этого опроса): по ним видно, новая ли это
                  тревога (была тишина) или просто сменился цвет.
    Возвращает список (текст, без_звука). Районы с одинаковым новым статусом,
    угрозами и временем объединяются в одно сообщение («Киев и Фастовский р-н»),
    остальные идут отдельными сообщениями."""
    # Группируем названия районов по (новый статус, угрозы и время).
    # Порядок: как в WATCHED_DISTRICTS.
    groups = {}
    for d in WATCHED_DISTRICTS:
        key = d["key"]
        if key not in changes:
            continue
        level = changes[key]
        suffix = ""
        if level in ("red", "yellow", "unknown") and key in found:
            suffix = alert_suffix(found[key], level, last_status.get(key) is None)
        groups.setdefault((level, suffix), []).append(d["name"])

    messages = []
    for (level, suffix), names in groups.items():
        joined = " и ".join(names)
        if level == "red":
            # Красная тревога всегда со звуком.
            messages.append((f"🔴 Тревога {joined} / Красная{suffix}", False))
        elif level == "yellow":
            # Жёлтая: без звука в тихом режиме.
            messages.append((f"🟡 Тревога {joined} / Жёлтая{suffix}", silent_mode()))
        elif level == "unknown":
            # Цвет не указан: без звука в тихом режиме (как жёлтая).
            messages.append((f"❓ Тревога {joined} / Неопределённая{suffix}", silent_mode()))
        elif level is None:
            # Отбой: без времени, без звука в тихом режиме.
            messages.append((f"🟢 Отбой {joined}", silent_mode()))
    return messages


async def apply_poll_result(current, found):
    """Итог опроса alerts.in.ua: сообщает в канал только то, что изменилось по
    версии ЭТОГО источника (сравнение с его прошлым ответом) и о чём ещё не
    сообщали (сравнение с ANNOUNCED). Так отстающий опрос не даёт ложного «Отбоя»
    после тревоги, о которой уже сообщил вебхук, а второй источник не повторяет
    уже отправленное. Работает под общим замком с обработчиком вебхука."""
    async with ALERT_LOCK:
        own = {k: v for k, v in current.items() if v != POLL_SEEN.get(k)}
        changes = {k: v for k, v in own.items() if v != ANNOUNCED.get(k)}
        for k, v in own.items():
            if k not in changes:
                name = next(d["name"] for d in WATCHED_DISTRICTS if d["key"] == k)
                print(f"Опрос: {name} -> {STATUS_TEXT.get(v, v)}, об этом уже сообщено раньше", flush=True)
        sent_all = True
        for text, silent in build_alert_messages(changes, found, ANNOUNCED):
            if await notify(text, silent=silent):
                print(f"Отправлено (опрос): {text.splitlines()[0][:100]}", flush=True)
            else:
                sent_all = False
        if not sent_all:
            # Не ушло в Telegram: ничего не запоминаем, следующий опрос повторит
            # (если часть сообщений всё же ушла, они повторятся: лучше дубль, чем потеря).
            print("Опрос: отправка в Telegram не удалась, повторим при следующем опросе", flush=True)
            return
        ANNOUNCED.update(changes)
        POLL_SEEN.update(current)
        # Район, который сейчас не отслеживается (/2 off, выходные при /2 weekend),
        # «забываем»: при включении он начнёт с чистого листа. Активная тревога
        # тогда даст сообщение, а устаревшего «Отбой» не будет.
        for key in ANNOUNCED:
            if key not in current:
                ANNOUNCED[key] = None
                POLL_SEEN[key] = None


async def alerts_monitoring_loop():
    """Бесконечный цикл опроса API тревог (запускается при старте бота)."""
    global ALERTS_LAST_OK
    global ALERTS_CLIENT
    global PULSE_LEVELS
    global ALERT_LOCK, MAIN_LOOP

    # Замок и главный цикл нужны и вебхуку (он работает в потоке Flask).
    ALERT_LOCK = asyncio.Lock()
    MAIN_LOOP = asyncio.get_running_loop()

    if not ALERTS_API_TOKEN:
        print("ALERTS_API_TOKEN не задан, мониторинг тревог отключен.", flush=True)
        return

    alerts_client = AlertsClient(token=ALERTS_API_TOKEN)
    ALERTS_CLIENT = alerts_client           # его же использует команда /now

    while True:
        # Настройка берётся из памяти (её меняют /alerts и /reload).
        if setting("alerts") == "off":
            # Пока мониторинг выключен, не считаем молчание API поломкой.
            ALERTS_LAST_OK = time.time()
            if ALERTS_FIRST_POLL_DONE is not None:
                ALERTS_FIRST_POLL_DONE.set()    # пульс при старте не должен ждать
            await asyncio.sleep(10)
            continue

        started = None
        try:
            # Один запрос возвращает все активные тревоги по стране.
            register_api_request()
            started = time.time()
            active_alerts = list(await alerts_client.get_active_alerts(use_cache=False))
            note_request("ok", started)
            started = None                  # запрос учтён, ошибки разбора ответа сюда не пишутся
            ALERTS_LAST_OK = time.time()

            # Пустой список — нормальный ответ: тревог по стране нет, значит
            # в наших районах отбой. Ошибки запроса (сеть, токен) выбрасывают
            # исключение (см. except ниже) и статусы не меняют.
            found = match_alerts(active_alerts)
            current = compute_current_status(found)

            # 1. Сообщения только о том, что изменилось и о чём ещё не сообщали.
            await apply_poll_result(current, found)

            # 2. Пульс показывает статус каждого района отдельным значком (тот,
            #    о котором сообщили, от любого источника), поэтому любое
            #    изменение сразу обновляет пульс.
            shown = {k: ANNOUNCED[k] for k in current}
            if shown != PULSE_LEVELS:
                PULSE_LEVELS = shown
                await asyncio.to_thread(update_heartbeat, LAST_HEALTH_PROBLEMS)

            # Первый опрос выполнен: пульс при запуске может отправляться.
            if ALERTS_FIRST_POLL_DONE is not None:
                ALERTS_FIRST_POLL_DONE.set()
        except Exception as e:
            print(f"Alerts API err: {type(e).__name__}: {e}", flush=True)
            if started is not None:
                note_request(error_kind(e), started)    # для пульса и отчёта

        # use_cache=False: ровно один запрос за опрос (с кэшем библиотека при
        # изменении данных и при ошибке делает второй запрос).
        await asyncio.sleep(poll_interval())     # пауза между опросами (/alerts 15)


# ============================================================
# 8а. ВЕБХУК ukrainealarm.com (быстрые пуши о тревогах и отбоях)
# ============================================================
# ukrainealarm.com сам присылает POST на /webhook/ukrainealarm, когда в любом
# регионе страны меняется тревога. В теле: status (Activate/DEACTIVATE...),
# regionId, alarmType (нужна AIR), createdAt и activeAlertLevels — список ВСЕХ
# активных уровней региона после события (красный/жёлтый). Состояние района
# определяется только по этому списку: есть Red — красная, иначе есть Yellow —
# жёлтая, список пуст — отбой. Пуши по другим регионам игнорируются.
# Режимы (/webhook): log — только запись в журнал, on — сообщения в канал,
# off — игнорировать. Подпись проверяется по WEBHOOK_PUBLIC_KEY_PEM.

def _load_webhook_key():
    """Читает публичный ключ из WEBHOOK_PUBLIC_KEY_PEM. None, если ключа нет или он не читается."""
    pem = WEBHOOK_PUBLIC_KEY_PEM.strip().strip('"').replace("\\n", "\n")
    if not pem:
        print("Webhook: WEBHOOK_PUBLIC_KEY_PEM не задан, пуши будут отклоняться.", flush=True)
        return None
    if not CRYPTO_OK:
        print("Webhook: библиотека cryptography не установлена (добавьте её в requirements.txt).", flush=True)
        return None
    try:
        key = serialization.load_pem_public_key(pem.encode())
        print("Webhook: публичный ключ загружен.", flush=True)
        return key
    except Exception as e:
        print(f"Webhook: ключ не прочитан: {type(e).__name__}: {e}", flush=True)
        return None


WEBHOOK_KEY = _load_webhook_key()


def note_hook(kind, delay):
    """Записывает итог пуша для отчёта: kind — "ours" | "other" | "badsig" | "dup" | "bad";
    delay — секунд от времени события (createdAt) до получения, или None."""
    now = time.time()
    HOOK_EVENTS.append((now, kind, delay))
    border = now - 7200
    while HOOK_EVENTS and HOOK_EVENTS[0][0] < border:
        try:
            HOOK_EVENTS.popleft()
        except IndexError:
            break


def verify_webhook(headers, raw_body):
    """Проверяет подпись пуша: RSA SHA-256 по строке «время.тело» (тело без изменений),
    время не старше 5 минут. Возвращает (True, "") или (False, причина)."""
    if WEBHOOK_KEY is None:
        return False, "нет ключа"
    sig = headers.get("X-Webhook-Signature")
    stamp = headers.get("X-Webhook-Timestamp")
    alg = (headers.get("X-Webhook-Signature-Alg") or "").lower()
    if not sig or not stamp:
        return False, "нет заголовков подписи"
    if alg and alg != "rsa-sha256":
        return False, f"алгоритм {alg}"
    try:
        age = abs(time.time() - int(stamp))
    except ValueError:
        return False, "время в заголовке непонятно"
    if age > 300:
        return False, f"пуш старше 5 минут ({age:.0f} с)"
    try:
        WEBHOOK_KEY.verify(
            base64.b64decode(sig), stamp.encode() + b"." + raw_body,
            padding.PKCS1v15(), hashes.SHA256(),
        )
    except InvalidSignature:
        return False, "подпись не совпала"
    except Exception as e:
        return False, f"ошибка проверки: {type(e).__name__}"
    return True, ""


def hook_state(levels):
    """Статус района по списку activeAlertLevels из пуша: "red", "yellow",
    "unknown" (уровень есть, цвет непонятен) или None (список пуст, отбой)."""
    names = [str(l.get("alertLevel") or "").lower() for l in levels if isinstance(l, dict)]
    if "red" in names:
        return "red"
    if "yellow" in names:
        return "yellow"
    return "unknown" if names else None


async def handle_webhook_event(data):
    """Обрабатывает один подписанный пуш (работает в главном цикле asyncio)."""
    global PULSE_LEVELS
    mode = setting("webhook")
    if mode == "off":
        return
    try:
        region = int(data.get("regionId"))
    except Exception:
        note_hook("bad", None)
        print(f"Webhook: непонятный regionId в пуше: {str(data)[:200]}", flush=True)
        return
    district = next((d for d in WATCHED_DISTRICTS if d["uid"] == region), None)
    if district is None:
        note_hook("other", None)        # чужие регионы приходят постоянно: в журнал не пишем
        return

    levels = data.get("activeAlertLevels") or []
    state = hook_state(levels)
    alarm_type = str(data.get("alarmType") or "").upper()
    created = _to_utc(data.get("createdAt"))
    delay = (time.time() - created.timestamp()) if created else None
    note_hook("ours", delay)
    listed = [str(l.get("alertLevel")) for l in levels if isinstance(l, dict)]
    print(
        f"Webhook {district['name']}: {data.get('status')} {alarm_type} "
        f"{data.get('alertLevel')} -> {STATUS_TEXT.get(state, state)}; "
        f"активных уровней: {listed}; "
        f"задержка {'?' if delay is None else f'{delay:.1f}'} с; режим {mode}",
        flush=True,
    )

    if mode != "on" or alarm_type != "AIR" or setting("alerts") == "off":
        return
    key = district["key"]
    if key not in {d["key"] for d in active_districts()}:
        return                          # район сейчас не отслеживается (/2)

    async with ALERT_LOCK:
        if state == ANNOUNCED.get(key):
            print(f"Webhook {district['name']}: этот статус уже сообщён раньше", flush=True)
            return                      # об этом статусе уже сообщили (от любого источника)
        # Время события берём из пуша (для новой тревоги); угроз пуш не даёт.
        found = {key: {"started_at": created}} if state is not None else {}
        sent_all = True
        for text, silent in build_alert_messages({key: state}, found, ANNOUNCED):
            if await notify(text, silent=silent):
                print(f"Отправлено (вебхук): {text.splitlines()[0][:100]}", flush=True)
            else:
                sent_all = False
        if not sent_all:
            # Не ушло в Telegram: статус не запоминаем; ближайший опрос заново решит
            # (метка _UNSEEN), а ошибка 500 позволяет ukrainealarm повторить пуш.
            POLL_SEEN[key] = _UNSEEN
            raise RuntimeError("сообщение не ушло в Telegram")
        ANNOUNCED[key] = state
    shown = {d["key"]: ANNOUNCED[d["key"]] for d in active_districts()}
    if shown != PULSE_LEVELS:
        PULSE_LEVELS = shown
        await asyncio.to_thread(update_heartbeat, LAST_HEALTH_PROBLEMS)


@app.route("/webhook/ukrainealarm", methods=["POST"])
def webhook_ukrainealarm():
    """Приём пушей ukrainealarm.com. Выполняется в потоке Flask: само решение
    передаётся в главный цикл asyncio. 200 — принято, 401 — подпись не прошла,
    5xx — не смогли обработать."""
    raw = request.get_data()            # тело как пришло: подпись считается именно по нему
    ok, why = verify_webhook(request.headers, raw)
    if not ok:
        note_hook("badsig", None)
        print(f"Webhook: пуш отклонён ({why})", flush=True)
        return "bad signature", 401
    sig = request.headers.get("X-Webhook-Signature")
    now = time.time()
    for old in [k for k, t in list(HOOK_SEEN_SIGS.items()) if now - t > 600]:
        HOOK_SEEN_SIGS.pop(old, None)
    if sig in HOOK_SEEN_SIGS:
        note_hook("dup", None)          # повторная доставка того же пуша
        return "OK", 200
    if MAIN_LOOP is None or ALERT_LOCK is None:
        return "starting", 503          # бот ещё запускается
    try:
        data = json.loads(raw)
        for event in (data if isinstance(data, list) else [data]):
            asyncio.run_coroutine_threadsafe(handle_webhook_event(event), MAIN_LOOP).result(timeout=20)
    except Exception as e:
        print(f"Webhook: ошибка обработки: {type(e).__name__}: {e}", flush=True)
        return "error", 500
    HOOK_SEEN_SIGS[sig] = time.time()
    return "OK", 200


# ============================================================
# 9. ПУЛЬС (ЗАКРЕПЛЁННОЕ СООБЩЕНИЕ)
# ============================================================
# Формат пульса:
#   всё в порядке:   «🟢 🔴 14:03»  (значок Киева, значок района, время)
#   были ответы 429: «🟢 🔴 14:03 429×3»  (сколько за последние 10 минут)
#   мониторинг off:  «⚪ ⚪ 14:03»
#   есть проблемы:   «БД, Telegram»  (только список, без значков и времени)
# Сообщение создаётся один раз, закрепляется и дальше только редактируется.

PULSE_EMOJI = {None: "🟢", "yellow": "🟡", "red": "🔴", "unknown": "❓"}


def update_heartbeat(problems=None):
    """Обновляет пульс. problems — список проблем из check_health()
    (пустой/None — всё в порядке).

    Вызывается из двух мест (цикл проверки и цикл тревог), поэтому работает
    под блокировкой: иначе оба могли бы одновременно создать сообщение."""
    with HEARTBEAT_LOCK:
        _update_heartbeat(problems)


def _update_heartbeat(problems=None):
    """Внутренняя часть update_heartbeat (всегда вызывается под блокировкой)."""
    global HEARTBEAT_MESSAGE_ID
    global LAST_PULSE_TEXT

    # --- 1. Собираем текст пульса ---
    if problems:
        # Есть проблемы: показываем только их список. Значки не показываем,
        # потому что они могли бы быть устаревшими.
        text = ", ".join(problems)
    else:
        if not monitoring_enabled():
            # Мониторинг выключен или не настроен: серые кружки.
            emojis = " ".join("⚪" for _ in active_districts())
        else:
            # По одному значку на отслеживаемый район, в порядке REGIONS.
            emojis = " ".join(
                PULSE_EMOJI.get(PULSE_LEVELS.get(d["key"]), "🟢")
                for d in active_districts()
            )
        text = f"{emojis} {kyiv_now().strftime('%H:%M')}"
        n429 = recent_429_count()
        if n429 and monitoring_enabled():
            text += f" 429×{n429}"      # alerts.in.ua отвечал «слишком много запросов»

    # --- 2. Если текст не изменился, ничего не отправляем ---
    # (Telegram ответил бы «message is not modified».)
    if HEARTBEAT_MESSAGE_ID is not None and text == LAST_PULSE_TEXT:
        return

    # --- 3a. Сообщения ещё нет: создаём и закрепляем ---
    if HEARTBEAT_MESSAGE_ID is None:
        try:
            res = bot_api("sendMessage", {
                "chat_id": MY_TELEGRAM_ID,
                "text": text,
                "disable_notification": True,   # пульс всегда без звука
            })
            if res.get("ok"):
                HEARTBEAT_MESSAGE_ID = res["result"]["message_id"]
                LAST_PULSE_TEXT = text
                try:
                    # Снимаем прежние закрепы, чтобы закреплён был только пульс.
                    bot_api("unpinAllChatMessages", {"chat_id": MY_TELEGRAM_ID})
                except Exception:
                    pass    # не удалось снять старый закреп, это не критично
                bot_api("pinChatMessage", {
                    "chat_id": MY_TELEGRAM_ID,
                    "message_id": HEARTBEAT_MESSAGE_ID,
                    "disable_notification": True,
                })
        except Exception as e:
            print(f"Pulse err: {safe_error(e)}", flush=True)

    # --- 3b. Сообщение есть: редактируем текст ---
    else:
        try:
            res = bot_api("editMessageText", {
                "chat_id": MY_TELEGRAM_ID,
                "message_id": HEARTBEAT_MESSAGE_ID,
                "text": text,
            })
            if res.get("ok") or "not modified" in str(res.get("description", "")):
                LAST_PULSE_TEXT = text
            else:
                # Сообщение недоступно (например, удалено): при следующем
                # обновлении создадим новое.
                HEARTBEAT_MESSAGE_ID = None
        except Exception as e:
            print(f"Pulse err: {safe_error(e)}", flush=True)


# ============================================================
# 10. ПРОВЕРКА ЗДОРОВЬЯ И ФОНОВЫЕ ЦИКЛЫ
# ============================================================

async def check_health():
    """Проверяет, всё ли работает. Возвращает список проблем
    (пустой список — всё в порядке). Названия проблем попадают в пульс."""
    problems = []

    # 1. Telegram: реальный запрос к серверам, а не просто флаг подключения.
    try:
        if not client.is_connected():
            problems.append("Telegram")
        else:
            await asyncio.wait_for(client.get_me(), timeout=20)
    except Exception as e:
        print(f"Health: Telegram err: {e}", flush=True)
        problems.append("Telegram")

    # 2. База данных: смотрим итог ПОСЛЕДНЕГО реального обращения
    #    (старт, команды, суточный запрос). Сами в базу не ходим.
    #    Работа на запасном списке слов (USING_FALLBACK) тоже считается
    #    проблемой БД, даже если часть запросов проходит (например, в таблице
    #    не хватает колонки).
    if not DB_OK or USING_FALLBACK:
        problems.append("БД")

    # 3. Список слов не пуст (иначе уведомления не придут никогда).
    if not KEYWORDS:
        problems.append("нет слов")

    # 4. API тревог отвечает (проверяем, только если мониторинг включён).
    if monitoring_enabled() and time.time() - ALERTS_LAST_OK > 180:
        problems.append("тревоги")

    # 5. Пинг cron-job.org (GET /) идёт раз в 5 минут; нет его больше 12 минут —
    #    в пульсе «cron-job.org» (после запуска первые 12 минут не проверяется).
    if time.time() - LAST_PING_TS > 720:
        problems.append("cron-job.org")

    return problems


async def try_recover_from_db():
    """Пока бот работает на запасных данных (USING_FALLBACK), пробует прочитать
    слова и настройки из БД. Когда получилось, переходит на данные из БД."""
    global KEYWORDS
    global QUIET_KEYWORDS
    global STOP_WORDS
    global DISABLED_WORDS
    global BOT_SETTINGS
    global USING_FALLBACK

    keywords = await asyncio.to_thread(db_get_keywords)
    settings = await asyncio.to_thread(db_get_settings)
    if keywords is None or settings is None:
        return      # БД всё ещё недоступна, попробуем при следующей проверке

    KEYWORDS, QUIET_KEYWORDS, STOP_WORDS, DISABLED_WORDS = keywords
    BOT_SETTINGS = settings
    USING_FALLBACK = False
    print(f"БД снова доступна: загружено слов {len(KEYWORDS)}", flush=True)


async def heartbeat_loop():
    """Цикл пульса: проверка состояния раз в 5 минут, обновление
    сообщения при смене проблем и в любом случае раз в 10 минут (чтобы время
    менялось и было видно, что бот жив).
    Смена статуса тревог обновляет пульс отдельно (в alerts_monitoring_loop)."""
    global LAST_HEALTH_PROBLEMS

    # При запуске ждём первый опрос тревог (не дольше 30 секунд), чтобы
    # первое закреплённое сообщение сразу показало правильные значки.
    if monitoring_enabled():
        try:
            await asyncio.wait_for(ALERTS_FIRST_POLL_DONE.wait(), timeout=30)
        except asyncio.TimeoutError:
            pass

    last_problems = None        # какой список проблем показан сейчас
    last_429 = 0                # сколько 429 показано в пульсе сейчас
    checks_since_update = 0     # сколько проверок прошло с последнего обновления

    while True:
        # Если бот стартовал без БД, пробуем подключиться к ней заново.
        if USING_FALLBACK and supabase:
            await try_recover_from_db()

        problems = await check_health()
        LAST_HEALTH_PROBLEMS = problems     # запоминаем для цикла тревог и команд

        # Обновляем при смене проблем или числа 429 либо каждую вторую
        # проверку (= 10 минут).
        n429 = recent_429_count()
        if problems != last_problems or n429 != last_429 or checks_since_update >= 2:
            # Отправка идёт через requests: выносим из цикла событий.
            await asyncio.to_thread(update_heartbeat, problems)
            last_problems = problems
            last_429 = n429
            checks_since_update = 0

        checks_since_update += 1
        await asyncio.sleep(300)


async def db_keepalive_loop():
    """Раз в сутки делает лёгкий запрос к Supabase, чтобы бесплатный проект
    не «заснул» из-за недели без активности."""
    # Первый запрос не нужен: при старте база уже читалась.
    while True:
        await asyncio.sleep(86400)
        await asyncio.to_thread(db_ping)


# ============================================================
# 11. КОМАНДЫ УПРАВЛЕНИЯ
# ============================================================
# Команды вы пишете в личном чате с ботом. Принимаются только сообщения
# с вашего аккаунта (outgoing=True): для вашей Telethon-сессии чужие
# сообщения боту и ответы самого бота входящие и сюда не попадают.
# Ответы бот отправляет через Bot API в тот же личный чат (ADMIN_CHAT_ID),
# в общую группу они не попадают никогда.

async def reply(text):
    """Отправляет ответ на команду в личный чат с ботом."""
    if ADMIN_CHAT_ID is None:
        print("reply: ADMIN_CHAT_ID не определён, ответ не отправлен", flush=True)
        return
    print(f"Ответ: {text.splitlines()[0][:150] if text else ''}", flush=True)   # первая строка в журнал
    await notify(text, chat_id=ADMIN_CHAT_ID)


# Все виды кавычек, которые может поставить клавиатура (iPhone по умолчанию
# ставит «ёлочки» или “curly”). Открывающей и закрывающей может быть любая
# из них: «слово», „слово“, “слово”, "слово", 'слово'.
QUOTE_CHARS = "\"'«»“”„‟‘’‚"


def parse_word(arg):
    """Готовит слово из текста команды.

    Слово можно взять в кавычки (любые, см. QUOTE_CHARS), чтобы сохранить
    пробелы по краям:
        /add «на київ »
    Telegram сам обрезает пробелы в конце сообщения, поэтому без кавычек
    пробел в конце слова не сохранится.
    Результат всегда в нижнем регистре (текст постов тоже сравнивается так)."""
    if len(arg) >= 2 and arg[0] in QUOTE_CHARS and arg[-1] in QUOTE_CHARS:
        word = arg[1:-1]
    else:
        word = arg.strip()
    return word.lower()


async def refresh_keywords():
    """Перечитывает слова, пометки 🔕 и исключения 🚫 из БД в память.
    Возвращает False, если БД недоступна (тогда остаётся прежний список)."""
    global KEYWORDS
    global QUIET_KEYWORDS
    global STOP_WORDS
    global DISABLED_WORDS
    data = await asyncio.to_thread(db_get_keywords)
    if data is None:
        return False
    KEYWORDS, QUIET_KEYWORDS, STOP_WORDS, DISABLED_WORDS = data
    return True


# Текст справки /help.
HELP_TEXT = (
    f"📖 Команды (версия {VERSION}):\n\n"
    "/add слово — добавить ключевое слово\n"
    "(в кавычках, если нужны пробелы по краям: /add «на київ »; кавычки любые)\n\n"
    "/addsilent слово — добавить слово 🔕: в тихом режиме приходит без звука\n\n"
    "/addstop слово — добавить исключение 🚫: оно вырезается из поста перед поиском "
    "слов (например, «київщин» против ложных срабатываний)\n"
    "(если слово уже есть, /add, /addsilent и /addstop меняют его тип)\n\n"
    "/del слово — удалить слово или исключение\n"
    "(слово с # в начале отключено: правка в таблице + /reload)\n\n"
    "/list — настройки и список слов\n\n"
    "/alerts — состояние мониторинга и пауза между запросами\n"
    "/alerts on | off — мониторинг воздушных тревог\n"
    "/alerts 15 — пауза между запросами к alerts.in.ua в секундах (от 10 до 120)\n"
    "/restart — деплой с очисткой кэша сборки (бот перезапустится сам)\n"
    "/report — отчёт по запросам к alerts.in.ua за последний час\n"
    "/webhook — состояние вебхука ukrainealarm.com; /webhook log | on | off\n\n"
    "/sound — состояние звука и подсказка по командам\n"
    "/sound on | off — со звуком | без звука: отбои, жёлтые тревоги и слова с пометкой 🔕 приходят без звука\n"
    "(при заданном расписании действует до ближайшей границы расписания)\n"
    "/sound off 23-6 — расписание: без звука в эти часы (киевское время)\n"
    "/sound weekend off — в выходные без звука круглосуточно (границы как у /2 weekend); /sound weekend on — как обычно\n"
    "/sound read | noread — тихие сообщения сразу помечать прочитанными (или нет)\n"
    "/sound 0 — отключить расписание (окно и выходные)\n\n"
    f"/2 on | off | weekend — второй район ({second_name()}): всегда / выключен / выключен на выходных ({weekend_text()})\n\n"
    "/now — статус тревог прямо сейчас (внеочередной запрос)\n\n"
    "/reload — перечитать данные из Supabase (после ручной правки таблиц)\n\n"
    "/help — эта справка"
)


# Команды добавления: начало текста -> тип слова.
# Порядок важен: длинные команды проверяются раньше короткой "/add ".
ADD_COMMANDS = [
    ("/addsilent ", "quiet"),
    ("/addstop ", "stop"),
    ("/add ", "normal"),
]

# Тексты ответов по типам слова.
KIND_NAME = {"normal": "со звуком", "quiet": "без звука 🔕", "stop": "исключение 🚫"}
NEW_REPLY = {
    "normal": "✅ Добавлено",
    "quiet": "🔕 Добавлено без звука",
    "stop": "🚫 Добавлено исключение",
}
CHANGED_REPLY = {
    "normal": "🔔 Теперь со звуком",
    "quiet": "🔕 Теперь без звука",
    "stop": "🚫 Теперь исключение",
}


def word_kind(word):
    """Текущий тип слова в памяти: "stop", "quiet", "normal" или None (нет такого)."""
    if word in STOP_WORDS:
        return "stop"
    if word in QUIET_KEYWORDS:
        return "quiet"
    if word in KEYWORDS:
        return "normal"
    return None


async def cmd_add(arg, kind):
    """/add, /addsilent, /addstop — добавить слово или сменить его тип.

    arg  — текст после команды (само слово, возможно в кавычках);
    kind — нужный тип: "normal", "quiet" или "stop"."""
    word = parse_word(arg)
    if not word.strip():
        await reply("❌ Пустое слово")
        return

    current = word_kind(word)

    # Слово уже есть и такого же типа: менять нечего, в БД не ходим.
    if current == kind:
        await reply(f'ℹ️ Уже есть ({KIND_NAME[kind]}), без изменений: "{word}"')
        return

    if await asyncio.to_thread(db_add_keyword, word, kind):
        await refresh_keywords()
        # Новое слово или смена типа у существующего: тексты разные.
        table = NEW_REPLY if current is None else CHANGED_REPLY
        await reply(f'{table[kind]}: "{word}"')
    else:
        await reply("❌ Ошибка записи в БД")


async def cmd_del(text):
    """/del слово — удалить слово или исключение."""
    word = parse_word(text[5:])
    was_stop = word in STOP_WORDS       # запоминаем до удаления: нужно для ответа
    deleted = await asyncio.to_thread(db_del_keyword, word)
    if deleted is None:
        await reply("❌ Ошибка удаления из БД")
    elif deleted == 0:
        await reply(f'⚠️ Не найдено: "{word}"')
    else:
        await refresh_keywords()
        what = "исключение" if was_stop else "слово"
        await reply(f'🗑 Удалено {what}: "{word}"')


async def cmd_list():
    """/list — настройки и список слов (длинный список режется на части)."""
    header = (
        f"⚙️ Настройки:\nalerts = {setting('alerts')} (опрос раз в {poll_interval()} с)\n"
        f"звук = {sound_description()}\n"
        f"тихие прочитанными = {'да' if setting('silent_read') == 'on' else 'нет'}\n"
        f"2 ({second_name()}) = {second_description()}\n\n"
        f"🔑 Ключевые слова ({len(KEYWORDS)}):\n"
    )
    if QUIET_KEYWORDS:
        header += "(🔕 — без звука в тихом режиме)\n"

    # Слова показываем в кавычках, чтобы были видны пробелы по краям.
    lines = [f'• "{kw}"' + (" 🔕" if kw in QUIET_KEYWORDS else "") for kw in KEYWORDS]

    # Исключения показываем отдельным блоком.
    if STOP_WORDS:
        lines.append("")
        lines.append(f"🚫 Исключения ({len(STOP_WORDS)}):")
        lines += [f'• "{w}"' for w in STOP_WORDS]

    # Отключённые слова (начинаются с «#») тоже показываем, чтобы про них не забыть.
    if DISABLED_WORDS:
        lines.append("")
        lines.append(f"💤 Отключённые ({len(DISABLED_WORDS)}):")
        lines += [f'• "{w}"' for w in DISABLED_WORDS]

    # Лимит Telegram — 4096 символов на сообщение, поэтому режем на части.
    chunks = []
    current = header
    for line in lines:
        if len(current) + len(line) + 1 > 3800:
            chunks.append(current)
            current = ""
        current += line + "\n"
    chunks.append(current)

    for chunk in chunks:
        await reply(chunk)


async def cmd_alerts(text):
    """/alerts on|off — включить или выключить мониторинг тревог.
    /alerts 15 — пауза между запросами к alerts.in.ua в секундах (от 10 до 120)."""
    global BOT_SETTINGS
    val = text[8:].strip().lower()

    if val == "":
        # Без параметра: показываем состояние.
        await reply(
            f"ℹ️ alerts: {setting('alerts')}, запросы к alerts.in.ua раз в {poll_interval()} с "
            f"({60 / poll_interval():.1f} в минуту, лимит сайта 12)"
        )
        return

    if val.isdigit():
        seconds = int(val)
        if not 10 <= seconds <= 120:
            await reply("❌ Пауза между запросами: от 10 до 120 секунд (например, /alerts 15)")
            return
        if await asyncio.to_thread(db_set_setting, "alerts_interval", str(seconds)):
            BOT_SETTINGS = {**BOT_SETTINGS, "alerts_interval": str(seconds)}
            await reply(
                f"⏱ Запросы к alerts.in.ua раз в {seconds} с "
                f"({60 / seconds:.1f} в минуту, лимит сайта 12). Действует со следующего опроса."
            )
        else:
            await reply("❌ Ошибка записи в БД")
        return

    if val not in ("on", "off"):
        await reply("❌ Используйте /alerts on, /alerts off или /alerts 15 (секунд между запросами)")
        return
    if await asyncio.to_thread(db_set_setting, "alerts", val):
        BOT_SETTINGS = {**BOT_SETTINGS, "alerts": val}
        # Пульс меняется сразу: ⚪ при off, статус тревог при on.
        await asyncio.to_thread(update_heartbeat, LAST_HEALTH_PROBLEMS)
        await reply(f"✅ alerts: {val}, запросы раз в {poll_interval()} с")
    else:
        await reply("❌ Ошибка записи в БД")


def render_api_post(path, body=None):
    """Запрос к Render API для нашего сервиса (синхронный: вызывать через
    asyncio.to_thread). Возвращает (код ответа, начало текста ответа)."""
    resp = requests.post(
        f"https://api.render.com/v1/services/{RENDER_SERVICE_ID}/{path}",
        headers={"Authorization": f"Bearer {RENDER_API_KEY}", "Accept": "application/json"},
        json=body,
        timeout=15,
    )
    return resp.status_code, resp.text[:200]


async def cmd_restart(text):
    """/restart — Clear build cache & deploy: деплой с очисткой кэша сборки
    (занимает несколько минут, бот перезапустится сам). «clear» после команды
    допускается, но ничего не меняет. Нужна переменная окружения RENDER_API_KEY."""
    arg = text[8:].strip().lower()
    if arg not in ("", "clear"):
        await reply("❌ Используйте /restart")
        return
    if not RENDER_API_KEY:
        await reply(
            "❌ Нет ключа Render. Создайте ключ API в Render (Account Settings, API Keys) "
            "и добавьте его в переменные окружения сервиса как RENDER_API_KEY."
        )
        return

    path, body = "deploys", {"clearCache": "clear"}
    started = "🔄 Запускаю деплой с очисткой кэша сборки. Это несколько минут, бот перезапустится сам."
    # Сообщение уходит ДО запроса: после него Render выключит бота.
    await reply(started)
    try:
        code, answer = await asyncio.to_thread(render_api_post, path, body)
        if not 200 <= code < 300:
            await reply(f"❌ Render ответил {code}: {answer}")
    except Exception as e:
        await reply(f"❌ Не удалось связаться с Render: {safe_error(e)}")


# Подсказка в ответе на /sound (подробности в /help).
SOUND_COMMANDS = (
    "/sound on | off | 0\n"
    "/sound off 23-6\n"
    "/sound weekend on|off\n"
    "/sound read | noread"
)


def sound_status_text():
    """Состояние звука списком для /sound, например:
    Сейчас со звуком.
    Без звука:
    17:20-08:10
    пт 18:00 - пн 07:00"""
    now = kyiv_now()
    lines = [f"Сейчас {'без звука' if silent_mode(now) else 'со звуком'}."]
    window = parse_silent_window(silent_window_value())
    weekend = setting("silent_weekend") == "on"
    override = active_silent_override(now) if (window or weekend) else None
    if override:
        until = override[1]
        until_text = until.strftime("%H:%M") if until.date() == now.date() else until.strftime("%d.%m %H:%M")
        lines.append(f"Вручную до {until_text}, дальше по расписанию.")
    if window is None and not weekend:
        lines.append("Расписания нет.")
    else:
        lines.append("Без звука:")
        if window:
            lines.append(format_window(window))
        if weekend:
            lines.append(weekend_text())
    return "\n".join(lines)


async def cmd_sound(text):
    """/sound — звук сообщений. В базе настройки называются silent* (silent = on
    значит «без звука»), поэтому /sound on пишет silent = off и наоборот.

    /sound                состояние и подсказка
    /sound on | off       со звуком | без звука; при расписании — до ближайшей
                          границы расписания, потом снова расписание
    /sound off 23-6       расписание: без звука в эти часы
    /sound weekend off    в выходные без звука круглосуточно (работает вместе с окном)
    /sound weekend on     снять правило выходных
    /sound 0              отключить расписание целиком (окно и выходные),
                          режим остаётся как сейчас
    /sound read | noread  тихие сообщения сразу помечать прочитанными (или нет)"""
    global BOT_SETTINGS
    words = text[6:].strip().lower().split()
    kind = arg = window = None
    if words in (["on"], ["off"]):
        kind, arg = "manual", ("off" if words[0] == "on" else "on")        # arg: значение silent
    elif words == ["0"]:
        kind = "zero"
    elif words in (["read"], ["noread"]):
        kind = words[0]
    elif len(words) == 2 and words[0] == "weekend" and words[1] in ("on", "off"):
        kind, arg = "weekend", ("off" if words[1] == "on" else "on")       # arg: значение silent_weekend
    elif len(words) == 2 and words[0] == "off" and parse_silent_window(words[1]) is not None:
        kind, window = "window", parse_silent_window(words[1])

    # Без аргументов или непонятный ввод: состояние и подсказка.
    if kind is None:
        head = f"❌ Не понял: {' '.join(words)}\n\n" if words else ""
        await reply(f"{head}{sound_status_text()}\n\n{SOUND_COMMANDS}")
        return

    current_window = parse_silent_window(silent_window_value())
    has_schedule = current_window is not None or setting("silent_weekend") == "on"
    until = next_silent_boundary() if (kind == "manual" and has_schedule) else None

    # Что записать в БД (порядок важен: пишется сверху вниз).
    if kind in ("read", "noread"):
        updates = {"silent_read": "on" if kind == "read" else "off"}
    elif kind == "weekend":
        if arg == "on":
            # Изменение расписания сбрасывает ручное переключение.
            updates = {"silent_override": "none", "silent_weekend": "on"}
        elif current_window is None:
            # Расписания не останется: возвращаем обычный режим со звуком.
            updates = {"silent": "off", "silent_weekend": "off"}
        else:
            updates = {"silent_override": "none", "silent_weekend": "off"}
    elif kind == "zero":
        if not has_schedule:
            await reply(f"Расписание не задано.\n{sound_status_text()}")
            return
        # Расписание снимаем, текущий режим остаётся постоянным.
        updates = {
            "silent": "on" if silent_mode() else "off",
            "silent_window": "off",
            "silent_weekend": "off",
            "silent_override": "none",
        }
    elif kind == "manual":
        if not has_schedule:
            updates = {"silent": arg}
        else:
            updates = {"silent_override": f"{arg}|{until.strftime('%Y-%m-%dT%H:%M')}"}
    else:
        # Новое окно сбрасывает ручное переключение.
        updates = {"silent_override": "none", "silent_window": format_window(window)}

    for key, value in updates.items():
        if not await asyncio.to_thread(db_set_setting, key, value):
            await reply("❌ Ошибка записи в БД")
            return
        BOT_SETTINGS = {**BOT_SETTINGS, key: value}

    state = "без звука" if silent_mode() else "со звуком"
    if kind == "read":
        await reply(
            "👁 Тихие сообщения будут сразу помечаться прочитанными.\n"
            "Непрочитанное в чате значит «важное» (со звуком)."
        )
    elif kind == "noread":
        await reply("👁 Тихие сообщения остаются непрочитанными, как обычные.")
    elif kind == "weekend":
        if arg == "on":
            await reply(
                f"📅 Выходные: без звука круглосуточно ({weekend_text()}, киевское время).\n"
                f"Сейчас приходит {state}."
            )
        else:
            await reply(f"📅 В выходные звук как обычно.\nСейчас приходит {state}.")
    elif kind == "zero":
        await reply(
            "⏹ Расписание отключено (окно и выходные).\n"
            f"Сейчас приходит {state} и остаётся так до /sound on|off."
        )
    elif kind == "manual":
        quiet = arg == "on"
        if not has_schedule:
            if quiet:
                await reply(
                    "🔕 Звук выключен.\n"
                    "Без звука: отбои, жёлтые тревоги и слова с пометкой 🔕."
                )
            else:
                await reply("🔔 Звук включён. Всё приходит со звуком.")
        else:
            until_text = until.strftime("%H:%M") if until.date() == kyiv_now().date() else until.strftime("%d.%m %H:%M")
            await reply(
                f"{'🔕' if quiet else '🔔'} Звук {'выключен' if quiet else 'включён'} вручную "
                f"до {until_text}, дальше снова по расписанию."
            )
    else:
        await reply(
            f"🕐 Без звука по расписанию: {format_window(window)} (киевское время).\n"
            f"Сейчас приходит {state}."
        )


async def cmd_second(text):
    """/2 on | off | weekend — мониторинг второго района (второй в REGIONS).

    on — тревоги и отбои приходят всегда; off — не приходят вообще;
    weekend — не приходят на выходных (WEEKEND_START - WEEKEND_END, киевское
    время), в остальное время приходят.
    Пока второй район не отслеживается, в пульсе один значок."""
    global BOT_SETTINGS
    val = text[2:].strip().lower()
    if val not in ("on", "off", "weekend"):
        await reply(
            f"Второй район ({second_name()}): {second_description()}\n"
            "Используйте /2 on, /2 off или /2 weekend"
        )
        return
    if not await asyncio.to_thread(db_set_setting, "second", val):
        await reply("❌ Ошибка записи в БД")
        return

    BOT_SETTINGS = {**BOT_SETTINGS, "second": val}
    # Пульс меняется сразу: один или два значка.
    await asyncio.to_thread(update_heartbeat, LAST_HEALTH_PROBLEMS)
    if val == "on":
        await reply(f"✅ {second_name()}: отслеживается всегда.")
    elif val == "off":
        await reply(f"⛔ {second_name()}: не отслеживается (тревоги и отбои не приходят).")
    else:
        state = "Сейчас отслеживается." if second_active() else "Сейчас не отслеживается."
        await reply(
            f"📅 {second_name()}: не отслеживается на выходных "
            f"({weekend_text()}, киевское время).\n{state}"
        )


async def cmd_now():
    """/now — внеочередной запрос статуса тревог.

    Работает независимо от цикла опроса (ждать следующего опроса не нужно) и только
    показывает статус обоих районов, даже если второй сейчас не отслеживается (/2):
    цикл опроса продолжает работать по обычным правилам и сам отправит сообщение
    в группу, если статус изменился."""
    global ALERTS_LAST_OK
    if ALERTS_CLIENT is None:
        await reply("❌ ALERTS_API_TOKEN не задан, запрос невозможен")
        return
    # Запас в 1 запрос до лимита API (обычный опрос тоже считается).
    if api_requests_last_minute() >= API_LIMIT_PER_MIN - 1:
        await reply("⏳ Лимит запросов к API исчерпан, повторите через 10–15 секунд")
        return
    started = None
    try:
        register_api_request()
        started = time.time()
        active = list(await ALERTS_CLIENT.get_active_alerts(use_cache=False))
        note_request("ok", started, "now")
        started = None
        ALERTS_LAST_OK = time.time()
        both = WATCHED_DISTRICTS        # /now показывает оба района независимо от /2
        await reply(format_status(compute_current_status(match_alerts(active, both), both), both))
    except Exception as e:
        print(f"/now err: {type(e).__name__}: {e}", flush=True)
        if started is not None:
            note_request(error_kind(e), started, "now")
        await reply(f"❌ Не удалось получить статус: {e}")


async def cmd_webhook(text):
    """/webhook — состояние вебхука ukrainealarm.com.
    /webhook log|on|off — log: пуши только в журнал; on: пуши идут в канал; off: игнорировать."""
    global BOT_SETTINGS
    val = text[8:].strip().lower()
    if val == "":
        hook = [e for e in list(HOOK_EVENTS) if e[0] >= time.time() - 3600]
        await reply(
            f"ℹ️ webhook: {setting('webhook')}, ключ подписи "
            f"{'загружен' if WEBHOOK_KEY else 'НЕ загружен'}; за час пушей {len(hook)}, "
            f"по нашим районам {sum(1 for e in hook if e[1] == 'ours')}"
        )
        return
    if val not in ("log", "on", "off"):
        await reply("❌ Используйте /webhook log, /webhook on или /webhook off")
        return
    if await asyncio.to_thread(db_set_setting, "webhook", val):
        BOT_SETTINGS = {**BOT_SETTINGS, "webhook": val}
        meaning = {"log": "пуши только пишутся в журнал", "on": "пуши идут в канал", "off": "пуши игнорируются"}
        await reply(f"✅ webhook: {val} ({meaning[val]})")
    else:
        await reply("❌ Ошибка записи в БД")


async def cmd_report():
    """/report — отчёт по запросам к alerts.in.ua за последний час."""
    ip = await asyncio.to_thread(get_outbound_ip)
    await reply(build_report(3600, ip))


async def cmd_reload():
    """/reload — перечитать слова и настройки из Supabase
    (на случай, если вы правили таблицы вручную)."""
    global KEYWORDS
    global QUIET_KEYWORDS
    global STOP_WORDS
    global DISABLED_WORDS
    global BOT_SETTINGS
    global USING_FALLBACK
    new_keywords = await asyncio.to_thread(db_get_keywords)
    new_settings = await asyncio.to_thread(db_get_settings)
    if new_keywords is None or new_settings is None:
        await reply("❌ Не удалось прочитать данные из БД")
        return
    KEYWORDS, QUIET_KEYWORDS, STOP_WORDS, DISABLED_WORDS = new_keywords
    BOT_SETTINGS = new_settings
    USING_FALLBACK = False      # данные теперь из БД, а не запасные
    # Настройка alerts могла измениться: обновляем пульс.
    await asyncio.to_thread(update_heartbeat, LAST_HEALTH_PROBLEMS)
    await reply(
        f"🔄 Перечитано из БД: слов {len(KEYWORDS)}, исключений {len(STOP_WORDS)}, "
        f"alerts = {setting('alerts')}"
    )


@client.on(events.NewMessage(outgoing=True))
async def handle_my_commands(event):
    """Диспетчер команд: определяет команду по началу текста и вызывает
    нужную функцию cmd_*.

    outgoing=True — только сообщения, отправленные С ВАШЕГО аккаунта."""
    # Команды принимаются только в личном чате с ботом.
    if event.chat_id != BOT_USER_ID:
        return

    text = event.raw_text or ""

    # Все команды (и опечатки в них) пишем в журнал.
    if text.startswith("/"):
        print(f"Команда: {text[:200]}", flush=True)

    # /add, /addsilent, /addstop: определяем тип по началу текста.
    for prefix, kind in ADD_COMMANDS:
        if text.startswith(prefix):
            await cmd_add(text[len(prefix):], kind)
            return

    if text.startswith("/del "):
        await cmd_del(text)
    elif text == "/list":
        await cmd_list()
    elif text == "/alerts" or text.startswith("/alerts "):
        await cmd_alerts(text)
    elif text == "/restart" or text.startswith("/restart "):
        await cmd_restart(text)
    elif text == "/sound" or text.startswith("/sound "):
        await cmd_sound(text)
    elif text == "/2" or text.startswith("/2 "):
        await cmd_second(text)
    elif text == "/now":
        await cmd_now()
    elif text == "/report":
        await cmd_report()
    elif text == "/webhook" or text.startswith("/webhook "):
        await cmd_webhook(text)
    elif text == "/help":
        await reply(HELP_TEXT)
    elif text == "/reload":
        await cmd_reload()
    elif text.startswith("/"):
        # Команда не распознана (опечатка, лишний символ, нет параметра).
        await reply(f"❌ Не понял команду: {text[:60]}\nСписок команд: /help")


# ============================================================
# 12. ОТСЛЕЖИВАНИЕ КАНАЛОВ
# ============================================================

def strip_stop_words(text_lower):
    """Вырезает исключения (STOP_WORDS) из текста (он уже в нижнем регистре).

    Исключения заменяются пробелом, чтобы остатки по краям не склеились
    в новое слово. Длинные исключения вырезаются первыми. Исходный пост
    не меняется: это только копия для поиска ключевых слов."""
    for stop in sorted(STOP_WORDS, key=len, reverse=True):
        text_lower = text_lower.replace(stop, " ")
    return text_lower


@client.on(events.NewMessage(chats=TARGET_CHANNELS))
async def handle_new_message(event):
    """Срабатывает на каждый новый пост в каналах из TARGET_CHANNELS.
    Если в посте есть ключевое слово, присылает его в общий чат."""
    message_text = event.raw_text
    text_lower = message_text.lower()   # поиск не зависит от регистра

    # Все ключевые слова, найденные в посте ПОСЛЕ вырезания исключений.
    # В канал уходит исходный текст поста, а не вырезанная копия.
    searchable = strip_stop_words(text_lower)
    matched = [kw for kw in KEYWORDS if kw in searchable]
    if not matched:
        return

    # Определяем, как подписать канал: @username или название.
    chat = await client.get_entity(event.chat_id)
    username = (
        chat.username
        or (chat.usernames[0].username if getattr(chat, 'usernames', None) else None)
    )
    channel_id = f"@{username}" if username else getattr(chat, 'title', 'Канал')
    alert_msg = f"▶ {channel_id}\n{message_text}"

    # В тихом режиме без звука приходят только сообщения, где ВСЕ найденные
    # слова помечены 🔕. Если есть хотя бы одно обычное слово, сообщение
    # приходит со звуком.
    silent = silent_mode() and all(kw in QUIET_KEYWORDS for kw in matched)
    await notify(alert_msg, silent=silent)


# ============================================================
# 13. ЗАПУСК
# ============================================================

async def log_outbound_ip():
    """Пишет в журнал исходящий IP сервиса (его видит alerts.in.ua; лимит запросов
    считается по нему). Узнаём его через api.ipify.org. Ошибки только в журнал."""
    ip = await asyncio.to_thread(get_outbound_ip)
    print(f"Исходящий IP: {ip}", flush=True)


async def start_telethon():
    """Главная асинхронная функция: подключается к Telegram, запускает
    фоновые циклы и держит соединение."""
    global ADMIN_CHAT_ID
    global ALERTS_FIRST_POLL_DONE

    print(f"Запуск Telethon... Версия {VERSION}", flush=True)
    try:
        await client.start()                # вход по SESSION_STRING
        me = await client.get_me()
        ADMIN_CHAT_ID = me.id               # сюда будут уходить ответы на команды
        print(f"Вошли как: {me.first_name} (id={me.id})", flush=True)
        print(
            f"Настройки: {BOT_SETTINGS} | Ключевые слова из БД ({len(KEYWORDS)} шт.)",
            flush=True
        )
        asyncio.create_task(log_outbound_ip())      # какой IP видит alerts.in.ua
        if USING_FALLBACK:
            print("ВНИМАНИЕ: БД недоступна при запуске, работаем на запасном списке слов "
                  "(DEFAULT_KEYWORDS). Раз в 5 минут пробуем подключиться снова.", flush=True)
        if not KEYWORDS:
            print("ВНИМАНИЕ: список ключевых слов пуст — уведомления приходить не будут.", flush=True)

        # Событие должно быть создано до запуска циклов: пульс ждёт его.
        ALERTS_FIRST_POLL_DONE = asyncio.Event()

        # Фоновые циклы работают параллельно с обработчиками Telegram.
        asyncio.create_task(heartbeat_loop())       # пульс и проверка здоровья
        asyncio.create_task(alerts_monitoring_loop())   # опрос тревог
        asyncio.create_task(db_keepalive_loop())    # суточный запрос к БД

        # Остаёмся подключёнными, пока клиент не отключится.
        await client.run_until_disconnected()
        # Сюда попадаем, только если клиент Telegram отключился: дальше
        # программа закончится сама, а Render запустит её заново.
        print("Telethon отключился, программа завершается.", flush=True)
    except Exception as e:
        print(f"Telethon err: {e}", flush=True)


def on_stop_signal(signum, frame):
    """Render перед остановкой или перезапуском шлёт сигнал SIGTERM. Пишем это
    в журнал и завершаемся как обычно: возвращаем сигналу стандартное
    поведение и отправляем его себе ещё раз."""
    try:
        print(f"Получен сигнал остановки ({signal.Signals(signum).name}): "
              "бот выключен снаружи (перезапуск или остановка от Render).", flush=True)
    except Exception:
        pass    # запись в журнал не должна мешать выключению
    signal.signal(signum, signal.SIG_DFL)
    os.kill(os.getpid(), signum)


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, on_stop_signal)   # причина остановки в журнал
    # Flask в отдельном потоке (daemon: закроется вместе с программой),
    # чтобы веб-сервер и Telegram-клиент работали одновременно.
    threading.Thread(target=run_flask, daemon=True).start()
    asyncio.run(start_telethon())
