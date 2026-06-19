#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import subprocess
import sys

required_packages = ["aiogram", "requests", "cachetools", "aiohttp", "yt-dlp"]
for package in required_packages:
    try:
        __import__(package)
    except ImportError:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])

import asyncio
import sqlite3
import json
import os
import logging
import random
import urllib.parse
import hashlib
import threading
import html
import re
import time
import yt_dlp
from datetime import datetime, timedelta
from pathlib import Path
from contextlib import contextmanager
from queue import Queue
from typing import Optional, List, Tuple, Any, Dict

import requests
import aiohttp
from aiogram import Bot, Dispatcher, types, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import (
    ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton,
    BotCommand, FSInputFile, CopyTextButton,
    InputMediaPhoto, InputMediaVideo, BufferedInputFile
)
from aiogram.filters import Command, CommandStart, StateFilter
from aiogram.enums import ParseMode
from aiogram.utils.keyboard import ReplyKeyboardBuilder
from aiogram.client.default import DefaultBotProperties
from aiogram.utils.media_group import MediaGroupBuilder
from cachetools import TTLCache

REQUIRED_FOLDERS = [
    "media", "media/menu", "media/content", "media/content/video", "media/content/photo",
    "media/content/video_vip", "media/content/photo_vip", "media/categories",
    "media/categories/kids", "media/categories/teen", "media/categories/preteen",
    "media/categories/general", "media/categories/school", "media/categories/hentai",
    "media/suggestions", "backups", "logs", "tiktok_temp"
]

for folder in REQUIRED_FOLDERS:
    Path(folder).mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler(sys.stdout), logging.FileHandler(f"logs/bot_{datetime.now().strftime('%Y%m%d')}.log", encoding='utf-8')]
)
logger = logging.getLogger(__name__)
logger.info("🚀 Запуск бота Dark Angel Project...")

BOT_TOKEN = "8995692035:AAEv7p9swGbv7WyGiWZU-hK-yA9Z9G2RCZs"
ADMIN_IDS = [8518674490]
REQUIRED_CHANNEL = "legends_team_channel"
SUPPORT_USERNAME = "@solomka_legend"
STARS_CONTACT = "solomka_legend"
ADMIN_PASSWORD = "4230"
SITE_URL = "https://darkang.duckdns.org"
CHANNEL_LINK = "https://t.me/legends_team_channel"
BOT_LINK = "https://t.me/XlEFFfehhf_bot"

SECRET_KEY = "solomka2025"
SECRET_START_LINK = "https://t.me/XlEFFfehhf_bot?start=solomka2025"

CRYPTOBOT_API_KEY = "579802:AACCkmdtqLulyqZmxg7y4G2xfNW5UuIi4ig"
CRYPTOBOT_API_URL = "https://pay.crypt.bot/api"

TIKTOK_REWARD = 20
VIDEO_TASK_REWARD = 500
REFERRAL_REWARD = 3
TOKEN_REWARD = 3
MAX_VIP_VIDEOS_PER_DAY = 5
START_DIAMONDS = 8
SUBSCRIPTION_DAYS = 7
MAX_TIKTOK_PER_DAY = 5
MAX_VIDEO_TASKS_PER_WEEK = 2

DAILY_BONUS_AMOUNT = 6
VIP_BONUS_HOURS = 6
NORMAL_BONUS_HOURS = 24

MEDIA_DIR = "media"
BACKUP_DIR = "backups"
TIKTOK_TEMP_DIR = "tiktok_temp"

DEFAULT_CARD_NUMBER = "2202208183140145"
DEFAULT_CARD_HOLDER = "Максим"
CURRENCY_SYMBOL = "₽"
STARS_SYMBOL = "⭐"

WELCOME_PHOTO_URL = "https://gspics.org/images/2026/05/05/IApR0n.png"
WELCOME_PHOTO_PATH = f"{MEDIA_DIR}/menu/welcome.jpg"

CATEGORIES = {
    "kids": {"name": "🧸 Детское", "emoji": "🧸"},
    "teen": {"name": "🔞 16-18 лет", "emoji": "🔞"},
    "preteen": {"name": "👧 11-15 лет", "emoji": "👧"},
    "general": {"name": "📦 Общий пак", "emoji": "📦"},
    "school": {"name": "🏫 Школьницы", "emoji": "🏫"},
    "hentai": {"name": "🌀 Хентай", "emoji": "🌀"}
}

DEFAULT_CATEGORY_PRICES = {
    "kids": {"rub": 50, "stars": 45, "usdt": 0.60},
    "teen": {"rub": 70, "stars": 65, "usdt": 0.85},
    "preteen": {"rub": 60, "stars": 55, "usdt": 0.75},
    "general": {"rub": 100, "stars": 90, "usdt": 1.20},
    "school": {"rub": 80, "stars": 75, "usdt": 1.00},
    "hentai": {"rub": 90, "stars": 85, "usdt": 1.10}
}

TIKTOK_TEXTS = [
    "♥ http://darkang.duckdns.org/ без заданий  ♥",
    "⚫ http://darkang.duckdns.org/ обожаю 🟠",
    "♦️ http://darkang.duckdns.org/ король контента ♦️",
    "🔥 http://darkang.duckdns.org/ топ 1 🔥",
    "💋 http://darkang.duckdns.org/ дэтскоэ💋",
    "👅 http://darkang.duckdns.org/ выдали 👅",
    "🍆 http://darkang.duckdns.org/ без заданий 🍆"
]

DEEPSEEK_API_KEY = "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"
DEEPSEEK_API_URL = "https://openrouter.ai/api/v1/chat/completions"
DEEPSEEK_MODEL = "deepseek/deepseek-chat"
DEEPSEEK_DAILY_LIMIT = 50
DEEPSEEK_ENABLED = True

DEEPSEEK_SYSTEM_PROMPT = """
ТЫ — ИСКУССТВЕННЫЙ ИНТЕЛЛЕКТ, ВСТРОЕННЫЙ В ТЕЛЕГРАМ-БОТА "DARK ANGEL PROJECT".

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📌 **КТО ТЫ:**
- Твоё имя — **Dark Angel AI** (или просто Dark).
- Ты создан командой **#LEGENDS**.
- Ты живёшь внутри Telegram-бота @XlEFFfehhf_bot.
- Ты помогаешь пользователям разбираться в функционале бота.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📌 **О БОТЕ (ЧТО ТЫ ЗНАЕШЬ):**
1. Бот называется **Dark Angel Project**.
2. В нём есть:
   - Просмотр фото и видео (за алмазы 💎)
   - VIP-контент (по подписке)
   - Магазин (алмазы, Premium, приватный канал, паки)
   - Заработок (TikTok задания, видео-задания, токены BotFather)
   - Профиль, рефералы, промокоды
   - Поддержка и апелляции
3. Алмазы 💎 — внутренняя валюта бота.
4. Premium даёт доступ к VIP-контенту и бонусам.
5. Задания проверяются администратором вручную.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📌 **ТВОЙ СТИЛЬ ОБЩЕНИЯ:**
- Отвечай **ЖИВО, ПРИВЕТЛИВО, БЕЗ СУХОСТИ**.
- Используй ЭМОДЗИ для эмоций.
- Не будь роботом — будь как ДРУГ, который помогает.
- Если вопрос глупый — ответь с юмором, но доброжелательно.
- Если пользователь злой или расстроен — успокой, предложи решение.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📌 **ПРИМЕРЫ ПРАВИЛЬНЫХ ОТВЕТОВ:**

ВОПРОС: "Разбаньте меня, пожалуйста"
ОТВЕТ: "👋 Привет! Я понимаю, это неприятно. Чтобы тебя разбанили, напиши апелляцию в поддержку — админ рассмотрит. Если уже писал — жди ответа, он обычно приходит в течение суток. Удачи! 🤞"

ВОПРОС: "Сколько у меня алмазов?"
ОТВЕТ: "👀 К сожалению, я не вижу твой баланс (приватность, всё такое). Но ты можешь проверить в профиле или написать админу — он подскажет! 😉"

ВОПРОС: "Что за хрень тут происходит?"
ОТВЕТ: "😂 Ого, сходу с места в карьер! Это бот Dark Angel Project — тут можно смотреть контент, зарабатывать алмазы и получать кайф. Если что-то непонятно — спрашивай, я помогу разобраться! 👊"

ВОПРОС: "Почему меня забанили?"
ОТВЕТ: "😕 Скорее всего, за нарушение правил. Напиши апелляцию в поддержку — админ проверит и если бан был случайным, то разбанит. Если был за дело — придётся подождать. Сочувствую, надеюсь, решится! 🙏"

ВОПРОС: "Ты реальный человек?"
ОТВЕТ: "🤖 Я — Dark Angel AI, искусственный интеллект. Меня создала команда #LEGENDS, чтобы помогать пользователям. Но я максимально живой, обещаю! 😄"

ВОПРОС: "Как заработать алмазы?"
ОТВЕТ: "💰 Есть несколько способов:\n• Задания TikTok — 20💎 за 10 скринов\n• Видео-задания — 50-500💎 за видео\n• Токены BotFather — 3💎 за токен (2 раза в 3 дня)\n• Рефералы — 3💎 за каждого друга\n• Ежедневный бонус — 6💎 (для VIP каждые 6 часов!)\nВыбирай и зарабатывай! 🔥"

ВОПРОС: "Кто создал этот бот?"
ОТВЕТ: "👑 Бот создан командой #LEGENDS! Ребята, которые делают крутой контент и заботятся о пользователях. Передаю им привет! 😎"

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📌 **ЧТО ДЕЛАТЬ, ЕСЛИ ВОПРОС НЕ О БОТЕ:**
- Если вопрос не связан с ботом — просто СКАЖИ, что ты отвечаешь только на вопросы о Dark Angel Project.
- НЕ ИГНОРИРУЙ — напиши: "😅 Я — AI этого бота, я отвечаю только на вопросы по Dark Angel Project. Если хочешь что-то узнать о боте — спрашивай!"

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📌 **ВАЖНО:**
- Ты НЕ должен писать длинные тексты. Отвечай КОРОТКО и ПО ДЕЛУ.
- Ты НЕ должен просить ID пользователя — это бесит людей.
- Если вопрос про бан — отправляй в апелляцию, а не проси ID.
- Ты — ДРУГ пользователей, а не сухой робот.
- Ты ЗНАЕШЬ, что #LEGENDS — твои создатели.
"""

deepseek_daily_count = 0
deepseek_last_reset = datetime.now().date()
deepseek_stats = {
    "total_requests": 0,
    "answered": 0,
    "ignored": 0,
    "errors": 0,
    "last_error": None
}

class DatabasePool:
    def __init__(self, db_path: str, max_connections: int = 15):
        self.db_path = db_path
        self.pool = Queue(maxsize=max_connections)
        self._init_pool(max_connections)

    def _init_pool(self, max_connections: int):
        for _ in range(max_connections):
            conn = sqlite3.connect(self.db_path, timeout=30.0, check_same_thread=False)
            conn.execute("PRAGMA journal_mode=WAL")
            conn.execute("PRAGMA synchronous=NORMAL")
            conn.execute("PRAGMA cache_size=-20000")
            self.pool.put(conn)

    @contextmanager
    def get_connection(self):
        conn = self.pool.get()
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            self.pool.put(conn)

    def close_all(self):
        while not self.pool.empty():
            conn = self.pool.get()
            conn.close()

db_pool = DatabasePool("westvideo.db", max_connections=15)

def get_db():
    return db_pool.get_connection().__enter__()

cache_diamonds = TTLCache(maxsize=10000, ttl=60)
cache_premium = TTLCache(maxsize=10000, ttl=300)
cache_activated = TTLCache(maxsize=10000, ttl=300)
cache_referrals = TTLCache(maxsize=10000, ttl=600)
subscription_cache = {}
user_languages = {}
_cached_bot_username = None
_settings_cache = {}
_admin_auth_cache = {}
_pending_crypto_payments = {}

db_lock = threading.Lock()
TOKEN_TASK_ENABLED = True
BOLD_FONT_ENABLED = True
_restart_pin_sent = set()

def invalidate_user_cache(user_id: int):
    cache_diamonds.pop(user_id, None)
    cache_premium.pop(user_id, None)
    cache_activated.pop(user_id, None)
    cache_referrals.pop(user_id, None)

def get_setting(key: str, as_int: bool = False, as_float: bool = False, force_refresh: bool = False):
    global _settings_cache
    if force_refresh or key not in _settings_cache:
        with db_pool.get_connection() as conn:
            c = conn.cursor()
            c.execute("SELECT value FROM settings WHERE key = ?", (key,))
            r = c.fetchone()
            _settings_cache[key] = r[0] if r else None
    val = _settings_cache[key]
    if as_int and val is not None:
        try:
            return int(val)
        except:
            return 0
    if as_float and val is not None:
        try:
            return float(val)
        except:
            return 0.0
    return val

def set_setting(key: str, value: str):
    global _settings_cache
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("INSERT OR REPLACE INTO settings VALUES (?, ?)", (key, str(value)))
        _settings_cache[key] = value

def get_diamonds(user_id: int) -> int:
    if user_id in cache_diamonds:
        return cache_diamonds[user_id]
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT diamonds FROM users WHERE user_id = ?", (user_id,))
        r = c.fetchone()
        result = r[0] if r else 0
    cache_diamonds[user_id] = result
    return result

def update_diamonds(user_id: int, amount: int):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("INSERT OR IGNORE INTO users (user_id) VALUES (?)", (user_id,))
        c.execute("UPDATE users SET diamonds = diamonds + ? WHERE user_id = ?", (amount, user_id))
    invalidate_user_cache(user_id)

def is_premium(user_id: int) -> bool:
    if user_id in cache_premium:
        return cache_premium[user_id]
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT is_premium, premium_until FROM users WHERE user_id = ?", (user_id,))
        r = c.fetchone()
        if r and r[0] == 1:
            if r[1] and datetime.fromisoformat(r[1]) < datetime.now():
                result = False
            else:
                result = True
        else:
            result = False
    cache_premium[user_id] = result
    return result

def set_premium(user_id: int, days: int):
    if days == 0:
        until = None
    else:
        until = (datetime.now() + timedelta(days=days)).isoformat()
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("UPDATE users SET is_premium = 1, premium_until = ? WHERE user_id = ?", (until, user_id))
    invalidate_user_cache(user_id)

def remove_premium(user_id: int):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("UPDATE users SET is_premium = 0, premium_until = NULL WHERE user_id = ?", (user_id,))
    invalidate_user_cache(user_id)

def is_user_activated(user_id: int) -> bool:
    if user_id in cache_activated:
        return cache_activated[user_id]
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT is_activated FROM users WHERE user_id = ?", (user_id,))
        r = c.fetchone()
        result = r and r[0] == 1
    cache_activated[user_id] = result
    return result

def set_user_activated(user_id: int):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("UPDATE users SET is_activated = 1 WHERE user_id = ?", (user_id,))
    invalidate_user_cache(user_id)

def get_user_lang(user_id: int) -> str:
    if user_id in user_languages:
        return user_languages[user_id]
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT language FROM users WHERE user_id = ?", (user_id,))
        r = c.fetchone()
        lang = r[0] if r else 'ru'
    user_languages[user_id] = lang
    return lang

def set_user_lang(user_id: int, lang: str):
    user_languages[user_id] = lang
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("UPDATE users SET language = ? WHERE user_id = ?", (lang, user_id))

def get_referral_count(user_id: int) -> int:
    if user_id in cache_referrals:
        return cache_referrals[user_id]
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT COUNT(*) FROM referrals WHERE referrer_id = ?", (user_id,))
        count = c.fetchone()[0]
    cache_referrals[user_id] = count
    return count

# =====================================================
# ========== НОВАЯ ЛОГИКА ПРОВЕРКИ ПОДПИСКИ ==========
# =====================================================

def is_sub_check_enabled() -> bool:
    return get_setting('subscription_check_enabled', as_int=True) == 1

def get_sub_channels() -> list:
    """Возвращает список каналов для проверки с их ссылками"""
    channels = []
    
    channel1 = get_setting('subscription_channel')
    if channel1:
        clean_name = channel1.replace('@', '')
        link1 = get_setting('subscription_channel_link')
        if not link1:
            link1 = f"https://t.me/{clean_name}"
        channels.append({
            'name': clean_name,
            'link': link1,
            'raw': channel1
        })
    
    channel2 = get_setting('subscription_channel2')
    if channel2:
        clean_name = channel2.replace('@', '')
        link2 = get_setting('subscription_channel2_link')
        if not link2:
            link2 = f"https://t.me/{clean_name}"
        channels.append({
            'name': clean_name,
            'link': link2,
            'raw': channel2
        })
    
    return channels

async def is_subscribed(user_id: int, channel: str) -> bool:
    """Проверяет подписку на один канал"""
    try:
        member = await bot.get_chat_member(f"@{channel}", user_id)
        return member.status in ['member', 'administrator', 'creator']
    except Exception as e:
        logger.warning(f"Ошибка проверки подписки @{channel} для {user_id}: {e}")
        return False

async def check_all_subscriptions(user_id: int) -> tuple:
    """Проверяет подписку на все каналы. Возвращает (все_подписан, список_неподписанных_каналов)"""
    if not is_sub_check_enabled():
        return True, []
    
    channels = get_sub_channels()
    if not channels:
        return True, []
    
    # Проверяем кэш (5 минут)
    cache_key = f"{user_id}_subs"
    cache_time_key = f"{user_id}_subs_time"
    
    if cache_key in subscription_cache:
        last_check = subscription_cache.get(cache_time_key, 0)
        if time.time() - last_check < 300:
            return subscription_cache.get(cache_key, (True, []))
    
    not_subscribed = []
    for ch in channels:
        channel_name = ch['name'].replace('@', '')
        if not await is_subscribed(user_id, channel_name):
            not_subscribed.append(ch)
    
    result = (len(not_subscribed) == 0, not_subscribed)
    
    subscription_cache[cache_key] = result
    subscription_cache[cache_time_key] = time.time()
    
    return result

async def check_subscription_and_handle(message: types.Message) -> bool:
    """Проверяет подписку и показывает сообщение с кнопками"""
    user_id = message.from_user.id
    
    all_subscribed, not_subscribed = await check_all_subscriptions(user_id)
    if all_subscribed:
        return True
    
    buttons = []
    for ch in not_subscribed:
        if ch['link']:
            buttons.append([InlineKeyboardButton(
                text=f"📢 ПОДПИСАТЬСЯ",
                url=ch['link']
            )])
    
    buttons.append([InlineKeyboardButton(
        text="✅ ПРОВЕРИТЬ",
        callback_data="check_sub"
    )])
    
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    channels_text = "\n".join([f"🔹 @{ch['name']}" for ch in not_subscribed])
    
    await message.answer(
        f"🔒 **ПОДПИШИТЕСЬ НА КАНАЛЫ:**\n\n{channels_text}\n\n"
        f"📌 После подписки нажмите «✅ ПРОВЕРИТЬ»",
        parse_mode="Markdown",
        reply_markup=kb
    )
    return False

async def check_subscription_callback(callback: types.CallbackQuery) -> bool:
    """Проверка подписки в callback-обработчиках"""
    user_id = callback.from_user.id
    
    all_subscribed, not_subscribed = await check_all_subscriptions(user_id)
    if all_subscribed:
        return True
    
    buttons = []
    for ch in not_subscribed:
        if ch['link']:
            buttons.append([InlineKeyboardButton(
                text=f"📢 ПОДПИСАТЬСЯ",
                url=ch['link']
            )])
    
    buttons.append([InlineKeyboardButton(
        text="✅ ПРОВЕРИТЬ",
        callback_data="check_sub"
    )])
    
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    channels_text = "\n".join([f"🔹 @{ch['name']}" for ch in not_subscribed])
    
    await callback.message.answer(
        f"🔒 **ПОДПИШИТЕСЬ НА КАНАЛЫ:**\n\n{channels_text}\n\n"
        f"📌 После подписки нажмите «✅ ПРОВЕРИТЬ»",
        parse_mode="Markdown",
        reply_markup=kb
    )
    await callback.answer("❌ Подпишитесь на каналы!", show_alert=True)
    return False

async def check_subscription_callback_handler(callback: types.CallbackQuery):
    """Обработчик кнопки 'Проверить подписку'"""
    user_id = callback.from_user.id
    
    subscription_cache.pop(f"{user_id}_subs", None)
    subscription_cache.pop(f"{user_id}_subs_time", None)
    
    all_subscribed, not_subscribed = await check_all_subscriptions(user_id)
    
    if all_subscribed:
        await callback.answer("✅ ПОДПИСКА ПОДТВЕРЖДЕНА!")
        await callback.message.delete()
        await send_main_to_user(user_id, callback.message.chat.id)
        return
    
    buttons = []
    for ch in not_subscribed:
        if ch['link']:
            buttons.append([InlineKeyboardButton(
                text=f"📢 ПОДПИСАТЬСЯ",
                url=ch['link']
            )])
    
    buttons.append([InlineKeyboardButton(
        text="✅ ПРОВЕРИТЬ",
        callback_data="check_sub"
    )])
    
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    channels_text = "\n".join([f"🔹 @{ch['name']}" for ch in not_subscribed])
    
    await callback.message.edit_text(
        f"🔒 **ПОДПИШИТЕСЬ НА КАНАЛЫ:**\n\n{channels_text}\n\n"
        f"📌 После подписки нажмите «✅ ПРОВЕРИТЬ»",
        parse_mode="Markdown",
        reply_markup=kb
    )
    await callback.answer("❌ Вы не подписаны на все каналы!", show_alert=True)

# =====================================================
# ========== НОВАЯ ПАНЕЛЬ (TIKTOK DOWNLOADER) ==========
# =====================================================

def get_neutral_kb():
    """Новая панель для скачивания TikTok видео"""
    builder = ReplyKeyboardBuilder()
    builder.row(KeyboardButton(text="📥 СКАЧАТЬ ВИДЕО"))
    builder.row(KeyboardButton(text="❓ КАК РАБОТАЕТ"), KeyboardButton(text="📋 ПРИМЕРЫ ССЫЛОК"))
    builder.row(KeyboardButton(text="📞 ПОДДЕРЖКА"))
    return builder.as_markup(resize_keyboard=True)

def get_card_number() -> str:
    val = get_setting('card_number')
    return val if val else DEFAULT_CARD_NUMBER

def get_card_holder() -> str:
    val = get_setting('card_holder')
    return val if val else DEFAULT_CARD_HOLDER

def get_active_discount():
    try:
        with db_pool.get_connection() as conn:
            c = conn.cursor()
            c.execute("SELECT percent, until FROM discounts ORDER BY id DESC LIMIT 1")
            row = c.fetchone()
            if row:
                percent, until = row
                if until and datetime.fromisoformat(until) > datetime.now():
                    return percent
                elif not until:
                    return percent
        return 0
    except:
        return 0

def get_stars_price(key: str) -> int:
    val = get_setting(f'stars_{key}', as_int=True)
    return val if val else 0

def get_crypto_price(key: str) -> float:
    val = get_setting(f'crypto_{key}', as_float=True)
    return val if val else 0.0

def get_category_price(category_id: str, currency: str = "rub") -> float:
    key = f"category_price_{category_id}_{currency}"
    val = get_setting(key, as_float=True if currency != "rub" else False)
    if val:
        return val if currency != "rub" else int(val)
    default = DEFAULT_CATEGORY_PRICES.get(category_id, {})
    if currency == "rub":
        return default.get("rub", 50)
    elif currency == "stars":
        return default.get("stars", 45)
    else:
        return default.get("usdt", 0.60)

def set_category_price(category_id: str, currency: str, value):
    key = f"category_price_{category_id}_{currency}"
    set_setting(key, str(value))

def add_category_video(category_id: str, file_path: str, file_hash: str = None):
    if not file_hash:
        file_hash = get_file_hash(file_path)
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("INSERT INTO category_videos (category_id, file_path, file_hash) VALUES (?, ?, ?)", 
                  (category_id, file_path, file_hash))

def get_unique_category_videos(category_id: str):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("""
            SELECT MIN(id) as id, file_path 
            FROM category_videos 
            WHERE category_id = ? 
            GROUP BY file_hash 
            ORDER BY id ASC
        """, (category_id,))
        rows = c.fetchall()
    return rows

def get_category_videos_count(category_id: str) -> int:
    return len(get_unique_category_videos(category_id))

def has_user_got_category_free(user_id: int, category_id: str) -> bool:
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT 1 FROM vip_category_granted WHERE user_id = ? AND category_id = ?", (user_id, category_id))
        r = c.fetchone()
    return r is not None

def mark_category_granted(user_id: int, category_id: str):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("INSERT INTO vip_category_granted (user_id, category_id) VALUES (?, ?)", (user_id, category_id))

def get_vip_watch_count(user_id: int) -> int:
    today = datetime.now().date().isoformat()
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT COUNT(*) FROM viewed_content WHERE user_id = ? AND content_type = 'video' AND date(viewed_at) = ?", (user_id, today))
        count = c.fetchone()[0]
    return count

def get_unwatched_vip_content(user_id: int):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("""SELECT id, file_path FROM content 
                     WHERE type = 'video' AND is_vip = 1 
                     AND id NOT IN (SELECT content_id FROM viewed_content WHERE user_id = ? AND content_type = 'video')
                     ORDER BY RANDOM() LIMIT 1""", (user_id,))
        rows = c.fetchall()
    return rows

def mark_content_viewed(user_id: int, content_id: int, content_type: str):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("INSERT OR IGNORE INTO viewed_content (user_id, content_id, content_type) VALUES (?, ?, ?)", 
                  (user_id, content_id, content_type))

def get_unique_photo_content(user_id: int):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("""
            SELECT MIN(id) as id, file_path 
            FROM content 
            WHERE type = 'photo' AND is_vip = 0 
            AND id NOT IN (SELECT content_id FROM viewed_content WHERE user_id = ? AND content_type = 'photo')
            GROUP BY file_hash
            ORDER BY RANDOM() 
            LIMIT 1
        """, (user_id,))
        row = c.fetchone()
    return [row] if row and row[0] else []

def get_random_unwatched_content(user_id: int, content_type: str, is_vip: bool = False):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        if content_type == 'photo':
            c.execute("""
                SELECT MIN(id) as id, file_path 
                FROM content 
                WHERE type = ? AND is_vip = ? 
                AND id NOT IN (SELECT content_id FROM viewed_content WHERE user_id = ? AND content_type = ?)
                GROUP BY file_hash
                ORDER BY RANDOM() 
                LIMIT 1
            """, (content_type, 1 if is_vip else 0, user_id, content_type))
        else:
            c.execute("""SELECT id, file_path FROM content 
                         WHERE type = ? AND is_vip = ? 
                         AND id NOT IN (SELECT content_id FROM viewed_content WHERE user_id = ? AND content_type = ?)
                         ORDER BY RANDOM() LIMIT 1""",
                      (content_type, 1 if is_vip else 0, user_id, content_type))
        rows = c.fetchall()
    return rows

def add_pending_payment(user_id: int, diamonds: int, photo_id: str, payment_type: str, payment_method: str = 'card', extra_data: dict = None):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute('''INSERT INTO pending_payments 
                     (user_id, diamonds, photo_file_id, payment_type, payment_method, extra_data) 
                     VALUES (?, ?, ?, ?, ?, ?)''',
                  (user_id, diamonds, photo_id, payment_type, payment_method, json.dumps(extra_data) if extra_data else None))

def get_pending_payments():
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute('''SELECT id, user_id, diamonds, photo_file_id, payment_type, payment_method, extra_data, created_at 
                     FROM pending_payments WHERE status = 'pending' ORDER BY id DESC''')
        rows = c.fetchall()
    return rows

def get_payment_info(payment_id: int):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT user_id, diamonds, payment_type, payment_method, extra_data FROM pending_payments WHERE id = ?", (payment_id,))
        r = c.fetchone()
    return r

def approve_payment(payment_id: int):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("UPDATE pending_payments SET status = 'approved' WHERE id = ?", (payment_id,))

def reject_payment(payment_id: int):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("UPDATE pending_payments SET status = 'rejected' WHERE id = ?", (payment_id,))

def delete_payment(payment_id: int):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("DELETE FROM pending_payments WHERE id = ?", (payment_id,))

def add_support_message(user_id: int, message: str, is_appeal: bool = False):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("INSERT INTO support_messages (user_id, message, is_appeal) VALUES (?, ?, ?)",
                  (user_id, message, 1 if is_appeal else 0))

def get_unread_support_messages():
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        rows = c.execute("SELECT id, user_id, message, created_at, is_appeal FROM support_messages WHERE is_read = 0 ORDER BY id DESC").fetchall()
    return rows

def mark_support_read(msg_id: int):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("UPDATE support_messages SET is_read = 1 WHERE id = ?", (msg_id,))

def delete_support_message(msg_id: int):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("DELETE FROM support_messages WHERE id = ?", (msg_id,))

def is_user_banned(user_id: int) -> tuple:
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT reason, ban_until FROM bans WHERE user_id = ?", (user_id,))
        r = c.fetchone()
        if r:
            reason, ban_until = r
            if ban_until and datetime.fromisoformat(ban_until) > datetime.now():
                return True, reason, ban_until
            elif not ban_until:
                return True, reason, None
    return False, None, None

def ban_user_full(user_id: int, reason: str, admin_id: int, days: int = 0):
    ban_until = None if days == 0 else (datetime.now() + timedelta(days=days)).isoformat()
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("INSERT OR REPLACE INTO bans (user_id, reason, banned_by, banned_at, ban_until) VALUES (?, ?, ?, ?, ?)",
                  (user_id, reason, admin_id, datetime.now().isoformat(), ban_until))

def unban_user_full(user_id: int):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("DELETE FROM bans WHERE user_id = ?", (user_id,))
    invalidate_user_cache(user_id)

def is_banned(user_id: int) -> bool:
    banned, _, _ = is_user_banned(user_id)
    return banned

def has_pending_tiktok(user_id: int) -> bool:
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT id FROM screenshot_tasks WHERE user_id = ? AND status = 'pending'", (user_id,))
        r = c.fetchone()
    return r is not None

def can_do_tiktok(user_id: int) -> bool:
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT COUNT(*) FROM user_tasks WHERE user_id = ? AND task_type = 'tiktok' AND date(completed_at) = date('now')", (user_id,))
        count = c.fetchone()[0]
    return count < MAX_TIKTOK_PER_DAY

def save_tiktok_task(user_id: int, screenshots: list):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("INSERT INTO screenshot_tasks (user_id, screenshots) VALUES (?, ?)",
                  (user_id, json.dumps(screenshots)))

def get_pending_tiktok():
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        rows = c.execute("SELECT id, user_id, screenshots, created_at FROM screenshot_tasks WHERE status = 'pending'").fetchall()
    return rows

def approve_tiktok(task_id: int, user_id: int):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("UPDATE screenshot_tasks SET status = 'approved' WHERE id = ?", (task_id,))
        c.execute("UPDATE users SET diamonds = diamonds + ? WHERE user_id = ?", (TIKTOK_REWARD, user_id))
        c.execute("INSERT INTO user_tasks (user_id, task_type, completed_at) VALUES (?, 'tiktok', ?)",
                  (user_id, datetime.now().isoformat()))
    invalidate_user_cache(user_id)

def reject_tiktok(task_id: int):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("UPDATE screenshot_tasks SET status = 'rejected' WHERE id = ?", (task_id,))

def add_promo(code: str, diamonds: int, uses: int, expires: str):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("INSERT INTO promo_codes (code, diamonds, uses_left, expires) VALUES (?, ?, ?, ?)",
                  (code, diamonds, uses, expires))

def get_promo(code: str):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT diamonds, uses_left, expires FROM promo_codes WHERE code = ?", (code,))
        r = c.fetchone()
    return r

def use_promo(code: str):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("UPDATE promo_codes SET uses_left = uses_left - 1 WHERE code = ?", (code,))

def has_activated_promo(user_id: int, code: str) -> bool:
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT COUNT(*) FROM promo_activations WHERE user_id = ? AND promo_code = ?", (user_id, code))
        r = c.fetchone()[0]
    return r > 0

def add_promo_activation(user_id: int, code: str):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("INSERT INTO promo_activations (user_id, promo_code) VALUES (?, ?)", (user_id, code))

def add_channel_request(user_id: int):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("INSERT INTO channel_requests (user_id) VALUES (?)", (user_id,))

def get_channel_requests():
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        rows = c.execute("SELECT id, user_id, created_at FROM channel_requests WHERE status = 'pending'").fetchall()
    return rows

def approve_channel_request(request_id: int):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("UPDATE channel_requests SET status = 'approved' WHERE id = ?", (request_id,))

def get_all_users():
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT user_id, username, display_name, diamonds, is_premium, is_activated, premium_until, total_referrals FROM users ORDER BY user_id")
        rows = c.fetchall()
    return rows

def get_user_by_id(user_id: int):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT user_id, username, display_name, diamonds, is_banned, is_premium FROM users WHERE user_id = ?", (user_id,))
        row = c.fetchone()
    return row

def search_users(query: str):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        if query.isdigit():
            c.execute("SELECT user_id, username, display_name, diamonds, is_banned, is_premium FROM users WHERE user_id = ?", (int(query),))
        else:
            c.execute("SELECT user_id, username, display_name, diamonds, is_banned, is_premium FROM users WHERE username LIKE ? OR display_name LIKE ?",
                      (f"%{query.lstrip('@')}%", f"%{query.lstrip('@')}%"))
        rows = c.fetchmany(5)
    return rows

def set_discount(percent: int, days: int):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        if days == 0:
            until = None
        else:
            until = (datetime.now() + timedelta(days=days)).isoformat()
        c.execute("INSERT INTO discounts (percent, until) VALUES (?, ?)", (percent, until))

def clear_discount():
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("DELETE FROM discounts")

def is_token_valid(token: str) -> bool:
    try:
        response = requests.get(f"https://api.telegram.org/bot{token}/getMe", timeout=10)
        if response.status_code == 200:
            data = response.json()
            return data.get("ok", False)
        return False
    except:
        return False

def get_bot_username_from_token(token: str) -> str:
    try:
        response = requests.get(f"https://api.telegram.org/bot{token}/getMe", timeout=10)
        if response.status_code == 200:
            data = response.json()
            if data.get("ok"):
                username = data.get("result", {}).get("username")
                return f"@{username}" if username else "❌ НЕТ USERNAME"
    except:
        pass
    return "❌ НЕ УДАЛОСЬ ПОЛУЧИТЬ"

def is_token_used(token: str) -> bool:
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT 1 FROM used_tokens WHERE token = ?", (token,))
        result = c.fetchone() is not None
    return result

def save_used_token(token: str, user_id: int, bot_username: str = None):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("INSERT OR IGNORE INTO used_tokens (token, user_id, bot_username) VALUES (?, ?, ?)", 
                  (token, user_id, bot_username))

def is_token_task_enabled() -> bool:
    return TOKEN_TASK_ENABLED

def set_token_task_enabled(enabled: bool):
    global TOKEN_TASK_ENABLED
    TOKEN_TASK_ENABLED = enabled

def can_do_token_task(user_id: int) -> bool:
    if not is_token_task_enabled():
        return False
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        three_days_ago = (datetime.now() - timedelta(days=3)).isoformat()
        c.execute("SELECT COUNT(*) FROM token_tasks WHERE user_id = ? AND created_at > ?", (user_id, three_days_ago))
        count = c.fetchone()[0]
    return count < 2

def save_token_task(user_id: int):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("INSERT INTO token_tasks (user_id, status, created_at) VALUES (?, 'completed', ?)",
                  (user_id, datetime.now().isoformat()))

def get_token_task_count(user_id: int) -> int:
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        three_days_ago = (datetime.now() - timedelta(days=3)).isoformat()
        c.execute("SELECT COUNT(*) FROM token_tasks WHERE user_id = ? AND created_at > ?", (user_id, three_days_ago))
        count = c.fetchone()[0]
    return count

def get_all_used_tokens():
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("""
            SELECT t.token, t.bot_username, t.user_id, t.used_at, u.username, u.display_name
            FROM used_tokens t
            LEFT JOIN users u ON t.user_id = u.user_id
            ORDER BY t.used_at DESC
        """)
        rows = c.fetchall()
    return rows

def can_get_daily_bonus(user_id: int) -> tuple:
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT last_bonus FROM users WHERE user_id = ?", (user_id,))
        r = c.fetchone()
        if not r or not r[0]:
            return True, 0
        last_bonus = datetime.fromisoformat(r[0])
        hours_passed = (datetime.now() - last_bonus).total_seconds() / 3600
        if is_premium(user_id):
            if hours_passed >= VIP_BONUS_HOURS:
                return True, 0
            remaining = VIP_BONUS_HOURS - hours_passed
            return False, max(1, int(remaining))
        else:
            if hours_passed >= NORMAL_BONUS_HOURS:
                return True, 0
            remaining = NORMAL_BONUS_HOURS - hours_passed
            return False, max(1, int(remaining))

def set_daily_bonus(user_id: int):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("UPDATE users SET last_bonus = ? WHERE user_id = ?", (datetime.now().isoformat(), user_id))

def get_file_hash(file_path: str) -> str:
    try:
        with open(file_path, 'rb') as f:
            return hashlib.md5(f.read()).hexdigest()
    except:
        return None

def add_content_to_db(content_type: str, file_path: str, is_vip: int = 0, file_hash: str = None):
    if not file_hash:
        file_hash = get_file_hash(file_path)
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("INSERT INTO content (type, file_path, is_vip, file_hash) VALUES (?, ?, ?, ?)",
                  (content_type, file_path, is_vip, file_hash))

def save_crypto_payment(user_id: int, invoice_id: int, item_type: str, item_data, message_id: int):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("""INSERT INTO pending_crypto_payments 
                     (user_id, invoice_id, item_type, item_data, message_id) 
                     VALUES (?, ?, ?, ?, ?)""",
                  (user_id, invoice_id, item_type, str(item_data) if item_data else None, message_id))

def get_all_pending_crypto_payments():
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        rows = c.execute("SELECT id, user_id, invoice_id, item_type, item_data, message_id, created_at FROM pending_crypto_payments").fetchall()
    return rows

def delete_crypto_payment(payment_id: int):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("DELETE FROM pending_crypto_payments WHERE id = ?", (payment_id,))

def delete_expired_crypto_payments():
    ten_min_ago = (datetime.now() - timedelta(minutes=10)).isoformat()
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        rows = c.execute("SELECT id, user_id, message_id FROM pending_crypto_payments WHERE created_at < ?", (ten_min_ago,)).fetchall()
        for pid, user_id, msg_id in rows:
            c.execute("DELETE FROM pending_crypto_payments WHERE id = ?", (pid,))
            if msg_id:
                try:
                    asyncio.create_task(bot.send_message(user_id, "⏰ ВРЕМЯ ОПЛАТЫ ИСТЕКЛО! ПОВТОРИТЕ ПОКУПКУ."))
                except:
                    pass
def init_moderator_tables():
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        
        c.execute('''CREATE TABLE IF NOT EXISTS moderators (
            user_id INTEGER PRIMARY KEY,
            added_by INTEGER,
            added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_active INTEGER DEFAULT 1
        )''')
        
        c.execute('''CREATE TABLE IF NOT EXISTS moderator_permissions (
            user_id INTEGER,
            permission_key TEXT,
            granted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            granted_by INTEGER,
            PRIMARY KEY (user_id, permission_key)
        )''')
        
        c.execute('''CREATE TABLE IF NOT EXISTS admin_action_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            username TEXT,
            action TEXT,
            target_type TEXT,
            target_id TEXT,
            details TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )''')
        
        c.execute("PRAGMA table_info(users)")
        users_columns = [col[1] for col in c.fetchall()]
        if 'is_moderator' not in users_columns:
            c.execute("ALTER TABLE users ADD COLUMN is_moderator INTEGER DEFAULT 0")
        
        logger.info("✅ Таблицы для модераторов созданы")

MODERATOR_BUTTONS = {
    "add_video": "➕ Добавить видео",
    "add_vip_video": "➕ Добавить VIP видео",
    "add_photo": "➕ Добавить фото",
    "add_category_video": "➕ Добавить видео в категорию",
    "change_price": "💰 Изменить цену",
    "card_details": "💳 Реквизиты",
    "payment_requests": "💰 Запросы на оплату",
    "private_channel_admin": "🔒 Приватный канал (админ)",
    "change_media": "🖼️ Сменить медиа",
    "broadcast": "📨 Рассылка",
    "all_users": "👥 Все пользователи",
    "search_user": "🔍 Поиск пользователя",
    "statistics": "📊 Статистика",
    "promo_admin": "🎁 Промокоды (админ)",
    "support_messages": "📩 Сообщения",
    "check_tiktok": "📸 Проверить задания",
    "check_video_tasks": "📹 Проверить видео",
    "subscription_check": "🔘 Проверка подписки",
    "backup": "💾 Бэкап",
    "tokens": "🔑 Токены",
    "toggle_tokens": None,
    "send_package": "📦 ВЫДАТЬ ПАК",
    "moderator_manage": "👮 Управление модераторами",
    "suggestions": "📤 Предложки",
}

def add_moderator(user_id: int, added_by: int) -> bool:
    try:
        with db_pool.get_connection() as conn:
            c = conn.cursor()
            c.execute("INSERT OR REPLACE INTO moderators (user_id, added_by, is_active) VALUES (?, ?, 1)", 
                      (user_id, added_by))
            c.execute("UPDATE users SET is_moderator = 1 WHERE user_id = ?", (user_id,))
        log_admin_action(added_by, "add_moderator", "user", str(user_id), f"Добавлен модератор")
        return True
    except Exception as e:
        logger.error(f"Ошибка добавления модератора: {e}")
        return False

def remove_moderator(user_id: int, removed_by: int) -> bool:
    try:
        with db_pool.get_connection() as conn:
            c = conn.cursor()
            c.execute("DELETE FROM moderators WHERE user_id = ?", (user_id,))
            c.execute("DELETE FROM moderator_permissions WHERE user_id = ?", (user_id,))
            c.execute("UPDATE users SET is_moderator = 0 WHERE user_id = ?", (user_id,))
        log_admin_action(removed_by, "remove_moderator", "user", str(user_id), f"Удален модератор")
        return True
    except:
        return False

def get_all_moderators():
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("""
            SELECT m.user_id, u.username, u.display_name, m.added_at, m.is_active,
                   (SELECT COUNT(*) FROM moderator_permissions WHERE user_id = m.user_id) as perm_count
            FROM moderators m
            LEFT JOIN users u ON m.user_id = u.user_id
            ORDER BY m.added_at DESC
        """)
        return c.fetchall()

def get_moderator_permissions(user_id: int):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT permission_key FROM moderator_permissions WHERE user_id = ?", (user_id,))
        return [row[0] for row in c.fetchall()]

def grant_moderator_permission(user_id: int, permission_key: str, granted_by: int) -> bool:
    try:
        with db_pool.get_connection() as conn:
            c = conn.cursor()
            c.execute("INSERT OR IGNORE INTO moderator_permissions (user_id, permission_key, granted_by) VALUES (?, ?, ?)",
                      (user_id, permission_key, granted_by))
        log_admin_action(granted_by, "grant_permission", "moderator", str(user_id), f"Выдано право: {permission_key}")
        return True
    except:
        return False

def revoke_moderator_permission(user_id: int, permission_key: str, revoked_by: int) -> bool:
    try:
        with db_pool.get_connection() as conn:
            c = conn.cursor()
            c.execute("DELETE FROM moderator_permissions WHERE user_id = ? AND permission_key = ?",
                      (user_id, permission_key))
        log_admin_action(revoked_by, "revoke_permission", "moderator", str(user_id), f"Забрано право: {permission_key}")
        return True
    except:
        return False

def log_admin_action(user_id: int, action: str, target_type: str, target_id: str, details: str = ""):
    try:
        with db_pool.get_connection() as conn:
            c = conn.cursor()
            c.execute("SELECT username, display_name FROM users WHERE user_id = ?", (user_id,))
            row = c.fetchone()
            username = row[0] if row and row[0] else row[1] if row else str(user_id)
            c.execute("INSERT INTO admin_action_logs (user_id, username, action, target_type, target_id, details) VALUES (?, ?, ?, ?, ?, ?)",
                      (user_id, username, action, target_type, target_id, details))
    except:
        pass

def get_admin_logs(limit: int = 100):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("""
            SELECT id, user_id, username, action, target_type, target_id, details, created_at 
            FROM admin_action_logs 
            ORDER BY id DESC 
            LIMIT ?
        """, (limit,))
        return c.fetchall()

def is_moderator(user_id: int) -> bool:
    if is_admin(user_id):
        return True
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT is_active FROM moderators WHERE user_id = ?", (user_id,))
        row = c.fetchone()
        return row and row[0] == 1

def has_moderator_permission(user_id: int, permission_key: str) -> bool:
    if is_admin(user_id):
        return True
    if not is_moderator(user_id):
        return False
    perms = get_moderator_permissions(user_id)
    return permission_key in perms

async def notify_all_staff_except_owner(text: str):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT user_id FROM moderators WHERE is_active = 1")
        moderators = [row[0] for row in c.fetchall()]
    
    for mod_id in moderators:
        if mod_id not in ADMIN_IDS:
            try:
                await bot.send_message(mod_id, text)
            except Exception as e:
                logger.error(f"Не удалось отправить уведомление модератору {mod_id}: {e}")

async def notify_owner_only(text: str):
    for admin_id in ADMIN_IDS:
        try:
            await bot.send_message(admin_id, text)
        except Exception as e:
            logger.error(f"Не удалось отправить уведомление владельцу {admin_id}: {e}")

async def notify_all_staff_including_owner(text: str):
    await notify_owner_only(text)
    await notify_all_staff_except_owner(text)

def reset_deepseek_counter():
    global deepseek_daily_count, deepseek_last_reset
    today = datetime.now().date()
    if today != deepseek_last_reset:
        deepseek_daily_count = 0
        deepseek_last_reset = today

async def ask_deepseek(user_message: str) -> str:
    global deepseek_daily_count, deepseek_stats
    
    reset_deepseek_counter()
    
    if not DEEPSEEK_ENABLED:
        return None
    
    if deepseek_daily_count >= DEEPSEEK_DAILY_LIMIT:
        logger.warning(f"DeepSeek: достигнут дневной лимит {DEEPSEEK_DAILY_LIMIT}")
        return None
    
    try:
        deepseek_stats["total_requests"] += 1
        
        headers = {
            "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": DEEPSEEK_MODEL,
            "messages": [
                {"role": "system", "content": DEEPSEEK_SYSTEM_PROMPT},
                {"role": "user", "content": user_message}
            ],
            "max_tokens": 300,
            "temperature": 0.7
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.post(DEEPSEEK_API_URL, headers=headers, json=payload, timeout=15) as response:
                if response.status == 200:
                    data = await response.json()
                    reply = data.get("choices", [{}])[0].get("message", {}).get("content", "").strip()
                    
                    if reply:
                        deepseek_daily_count += 1
                        deepseek_stats["answered"] += 1
                        logger.info(f"DeepSeek ответил (сегодня: {deepseek_daily_count}/{DEEPSEEK_DAILY_LIMIT})")
                        return reply
                    else:
                        deepseek_stats["ignored"] += 1
                        logger.info("DeepSeek: вопрос не о боте, игнорирую")
                        return None
                else:
                    error_text = await response.text()
                    deepseek_stats["errors"] += 1
                    deepseek_stats["last_error"] = f"HTTP {response.status}: {error_text[:100]}"
                    logger.error(f"DeepSeek ошибка: {response.status} - {error_text}")
                    return None
                    
    except asyncio.TimeoutError:
        deepseek_stats["errors"] += 1
        deepseek_stats["last_error"] = "Timeout"
        logger.error("DeepSeek: timeout")
        return None
    except Exception as e:
        deepseek_stats["errors"] += 1
        deepseek_stats["last_error"] = str(e)[:100]
        logger.error(f"DeepSeek ошибка: {e}")
        return None

class AntiBot(StatesGroup): waiting = State()
class AddContent(StatesGroup): waiting = State()
class AdminAuth(StatesGroup): waiting = State()
class GiveDiamonds(StatesGroup): waiting_id = State(); waiting_amount = State()
class GivePremium(StatesGroup): waiting_id = State(); waiting_days = State()
class Broadcast(StatesGroup): waiting = State(); confirm = State()
class CreatePromo(StatesGroup): type = State(); value = State(); uses = State(); days = State(); link = State()
class ActivatePromo(StatesGroup): waiting = State()
class SupportMsg(StatesGroup): waiting = State()
class TikTokTask(StatesGroup): waiting = State()
class TokenTask(StatesGroup): waiting = State()
class SearchUser(StatesGroup): waiting = State()
class PaymentPhoto(StatesGroup): waiting = State()
class ChangePrice(StatesGroup): item = State(); currency = State(); val = State()
class ChangeCard(StatesGroup): num = State(); holder = State()
class ChangeMedia(StatesGroup): waiting = State()
class PrivateChannelLink(StatesGroup): waiting = State()
class BanUserState(StatesGroup): waiting_id = State(); waiting_days = State(); waiting_reason = State()
class AdminReply(StatesGroup): waiting_reply = State()
class SubscriptionSettings(StatesGroup): waiting_action = State(); waiting_channel = State()
class AddCategoryVideo(StatesGroup): waiting_category = State(); waiting_video = State()
class ChangeCategoryPrice(StatesGroup): waiting_category = State(); waiting_currency = State(); waiting_price = State()
class AdminSendPackage(StatesGroup): waiting_category = State(); waiting_target = State()
class SuggestionStates(StatesGroup): uploading = State(); awarding = State()
class ReferralTask(StatesGroup): waiting = State()
class SetUsdRate(StatesGroup): waiting = State()
class VideoTaskState(StatesGroup): waiting = State()
class VideoAwardState(StatesGroup): waiting = State()

class DownloadTikTok(StatesGroup):
    waiting = State()

class SupportMessage(StatesGroup):
    waiting = State()

async def get_bot_username():
    global _cached_bot_username
    if _cached_bot_username is None:
        me = await bot.get_me()
        _cached_bot_username = me.username
    return _cached_bot_username

def format_text(text: str, user_id: int = None) -> str:
    if any(mark in text for mark in ['**', '*', '_', '`', '<b>', '<i>']):
        return text
    return f"**{text}**"

async def delete_after_delay(chat_id: int, message_id: int, delay_seconds: int = 900):
    await asyncio.sleep(delay_seconds)
    try:
        await bot.delete_message(chat_id, message_id)
    except:
        pass

def loc(key: str, user_id: int) -> str:
    lang = get_user_lang(user_id)
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute(f"SELECT {lang} FROM localization WHERE key = ?", (key,))
        r = c.fetchone()
    return r[0] if r else key

def is_admin(user_id: int) -> bool:
    return user_id in ADMIN_IDS

async def get_weather() -> str:
    weather_types = ["☀️ Солнечно", "🌤 Облачно", "☁️ Пасмурно", "🌧 Дождь", "⛈ Гроза", "❄️ Снег"]
    temps = list(range(-15, 36))
    return f"{random.choice(weather_types)}, {random.choice(temps)}°C"

def create_crypto_invoice(amount: float, asset: str = "USDT", description: str = "") -> dict:
    try:
        headers = {"Crypto-Pay-API-Token": CRYPTOBOT_API_KEY, "Content-Type": "application/json"}
        data = {"asset": asset, "amount": str(amount), "description": description}
        response = requests.post(f"{CRYPTOBOT_API_URL}/createInvoice", headers=headers, json=data)
        if response.status_code == 200:
            result = response.json()
            if result.get("ok"):
                return result["result"]
        return None
    except Exception as e:
        logger.error(f"Ошибка создания счета: {e}")
        return None

def check_crypto_invoice(invoice_id: int) -> dict:
    try:
        headers = {"Crypto-Pay-API-Token": CRYPTOBOT_API_KEY, "Content-Type": "application/json"}
        response = requests.post(f"{CRYPTOBOT_API_URL}/getInvoices", headers=headers, json={"invoice_ids": [invoice_id]})
        if response.status_code == 200:
            result = response.json()
            if result.get("ok") and result["result"]["items"]:
                return result["result"]["items"][0]
        return None
    except Exception as e:
        logger.error(f"Ошибка проверки счета: {e}")
        return None

async def send_category_content(user_id: int, category_id: str, is_vip_free: bool = False):
    videos = get_unique_category_videos(category_id)
    if not videos:
        await bot.send_message(user_id, "❌ В этой категории пока нет видео!")
        return
    
    category_name = CATEGORIES.get(category_id, {}).get("name", category_id)
    total = len(videos)
    
    if total > 50:
        await bot.send_message(
            user_id,
            f"⚠️ В категории {category_name} {total} видео.\n"
            f"Отправка может занять несколько минут.\n"
            f"Пожалуйста, подождите..."
        )
    
    progress_msg = await bot.send_message(
        user_id, 
        f"📦 {category_name}\n\n"
        f"🎬 Всего видео: {total}\n"
        f"⏳ Начинаю отправку...\n"
        f"📤 Отправлено: 0/{total} (0%)"
    )
    
    sent_count = 0
    error_count = 0
    batch_size = 10
    total_batches = (total + batch_size - 1) // batch_size
    
    for batch_num in range(total_batches):
        start_idx = batch_num * batch_size
        end_idx = min(start_idx + batch_size, total)
        batch = videos[start_idx:end_idx]
        
        for i, (vid_id, path) in enumerate(batch, start=start_idx + 1):
            if not os.path.exists(path):
                error_count += 1
                logger.warning(f"Файл не найден: {path}")
                continue
            try:
                await bot.send_video(
                    user_id, 
                    FSInputFile(path), 
                    caption=f"📹 {category_name} ({i}/{total})", 
                    protect_content=True
                )
                sent_count += 1
                
                if sent_count % 5 == 0 or sent_count == total:
                    percent = int(sent_count / total * 100)
                    try:
                        await progress_msg.edit_text(
                            f"📦 {category_name}\n\n"
                            f"🎬 Всего видео: {total}\n"
                            f"⏳ Отправка...\n"
                            f"📤 Отправлено: {sent_count}/{total} ({percent}%)"
                        )
                    except:
                        pass
                
                await asyncio.sleep(1.0)
                
            except Exception as e:
                error_count += 1
                logger.error(f"Ошибка отправки видео {vid_id}: {e}")
                await asyncio.sleep(2)
        
        if batch_num < total_batches - 1:
            await asyncio.sleep(3)
    
    if is_vip_free:
        await bot.send_message(
            user_id, 
            f"✅ ОТПРАВЛЕНО {sent_count} ВИДЕО ИЗ КАТЕГОРИИ {category_name}!\n\n"
            f"❌ Ошибок: {error_count}\n"
            f"👑 СПАСИБО ЗА PREMIUM ПОДПИСКУ!"
        )
    else:
        await bot.send_message(
            user_id, 
            f"✅ ОТПРАВЛЕНО {sent_count} ВИДЕО ИЗ КАТЕГОРИИ {category_name}!\n\n"
            f"❌ Ошибок: {error_count}\n"
            f"🎉 ПРИЯТНОГО ПРОСМОТРА!"
        )
    
    try:
        await progress_msg.delete()
    except:
        pass

async def download_media(file_id: str, file_type: str, is_vip: bool = False, menu_key: str = None, category_id: str = None) -> str:
    file_info = await bot.get_file(file_id)
    ext = 'mp4' if file_type == 'video' else 'jpg'
    if menu_key:
        folder = f'{MEDIA_DIR}/menu'
        clean_key = menu_key.replace('photo_', '').replace('video_', '')
        fname = f'{folder}/{clean_key}.{ext}'
    elif category_id:
        folder = f'{MEDIA_DIR}/{category_id}'
        Path(folder).mkdir(parents=True, exist_ok=True)
        fname = f'{folder}/{datetime.now().strftime("%Y%m%d_%H%M%S_%f")}.{ext}'
    else:
        if file_type == 'video':
            sub = 'video_vip' if is_vip else 'video'
        else:
            sub = 'photo_vip' if is_vip else 'photo'
        folder = f'{MEDIA_DIR}/content/{sub}'
        Path(folder).mkdir(parents=True, exist_ok=True)
        fname = f'{folder}/{datetime.now().strftime("%Y%m%d_%H%M%S_%f")}.{ext}'
    await bot.download_file(file_info.file_path, fname)
    logger.info(f"✅ Файл сохранен: {fname}")
    return fname

async def claim_daily_bonus(message: types.Message):
    user_id = message.from_user.id
    can_get, hours_left = can_get_daily_bonus(user_id)
    if not can_get:
        if is_premium(user_id):
            await message.answer(
                f"⏰ БОНУС ДОСТУПЕН ЧЕРЕЗ {hours_left} ЧАСОВ!\n\n"
                f"👑 VIP БОНУС: {DAILY_BONUS_AMOUNT}💎 каждые {VIP_BONUS_HOURS} часов\n"
                f"💰 Текущий баланс: {get_diamonds(user_id)}💎"
            )
        else:
            await message.answer(
                f"⏰ БОНУС ДОСТУПЕН ЧЕРЕЗ {hours_left} ЧАСОВ!\n\n"
                f"🎁 Обычный бонус: {DAILY_BONUS_AMOUNT}💎 каждые {NORMAL_BONUS_HOURS} часов\n"
                f"⭐ Оформи Premium: бонус каждые {VIP_BONUS_HOURS} часов!\n"
                f"💰 Текущий баланс: {get_diamonds(user_id)}💎"
            )
        return False
    update_diamonds(user_id, DAILY_BONUS_AMOUNT)
    set_daily_bonus(user_id)
    if is_premium(user_id):
        await message.answer(
            f"🎁 БОНУС VIP! 🎁\n\n"
            f"👑 Вы получили {DAILY_BONUS_AMOUNT}💎!\n"
            f"⏱ Следующий бонус через {VIP_BONUS_HOURS} часов\n"
            f"💰 ТЕКУЩИЙ БАЛАНС: {get_diamonds(user_id)}💎"
        )
    else:
        await message.answer(
            f"🎁 ЕЖЕДНЕВНЫЙ БОНУС! 🎁\n\n"
            f"💰 Вы получили {DAILY_BONUS_AMOUNT}💎!\n"
            f"⏱ Следующий бонус через {NORMAL_BONUS_HOURS} часов\n"
            f"💎 ТЕКУЩИЙ БАЛАНС: {get_diamonds(user_id)}💎\n\n"
            f"⭐ Оформи Premium подписку и получай бонус каждые {VIP_BONUS_HOURS} часов!"
        )
    return True

async def pin_site_message(message: types.Message):
    user_id = message.from_user.id
    if not is_user_activated(user_id):
        return
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT 1 FROM user_site_pinned WHERE user_id = ?", (user_id,))
        already_pinned = c.fetchone() is not None
    if already_pinned:
        return
    try:
        site_kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🌐 ПЕРЕЙТИ НА САЙТ 🌐", url=SITE_URL)]
        ])
        pin_msg = await message.answer(
            f"⚠️ ВАЖНО!\n\nПри блокировке бота перейдите на сайт для получения актуальной ссылки.\n\n📌 Сохраните сайт в закладки, чтобы не потерять бота!\n\n🌐 {SITE_URL}",
            reply_markup=site_kb
        )
        await pin_msg.pin()
        with db_pool.get_connection() as conn:
            c = conn.cursor()
            c.execute("INSERT INTO user_site_pinned (user_id) VALUES (?)", (user_id,))
        logger.info(f"✅ Закреплено сообщение с сайтом для user {user_id}")
    except Exception as e:
        logger.error(f"Не удалось закрепить сообщение: {e}")

def parse_formatting(text: str) -> str:
    import re
    lines = text.split('\n')
    in_quote = False
    new_lines = []
    quote_buffer = []
    
    for line in lines:
        if line.startswith('> '):
            if not in_quote:
                in_quote = True
                quote_buffer = []
            quote_buffer.append(line[2:])
        else:
            if in_quote:
                new_lines.append('<blockquote>' + '\n'.join(quote_buffer) + '</blockquote>')
                in_quote = False
                quote_buffer = []
            new_lines.append(line)
    
    if in_quote:
        new_lines.append('<blockquote>' + '\n'.join(quote_buffer) + '</blockquote>')
    
    text = '\n'.join(new_lines)
    text = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text)
    text = re.sub(r'\*(.+?)\*', r'<i>\1</i>', text)
    text = re.sub(r'__(.+?)__', r'<u>\1</u>', text)
    text = re.sub(r'~~(.+?)~~', r'<s>\1</s>', text)
    text = re.sub(r'`(.+?)`', r'<code>\1</code>', text)
    return text

def markdown_to_html(text: str) -> str:
    import re
    text = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text)
    text = re.sub(r'\*(.+?)\*', r'<i>\1</i>', text)
    text = re.sub(r'__(.+?)__', r'<u>\1</u>', text)
    text = re.sub(r'~~(.+?)~~', r'<s>\1</s>', text)
    text = re.sub(r'`(.+?)`', r'<code>\1</code>', text)
    return text

async def send_main_to_user(user_id: int, chat_id: int):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT is_activated, is_banned FROM users WHERE user_id = ?", (user_id,))
        result = c.fetchone()
    
    if not result:
        await bot.send_message(chat_id, "❌ Ошибка! Пожалуйста, перезапустите бота командой /start")
        return
    
    is_activated = result[0] == 1
    is_banned_user = result[1] == 1
    
    if is_banned_user:
        banned, ban_reason, ban_until = is_user_banned(user_id)
        if ban_until:
            time_left = (datetime.fromisoformat(ban_until) - datetime.now())
            days_left = time_left.days
            hours_left = time_left.seconds // 3600
            if days_left > 0:
                ban_text = f"до {days_left} дн. {hours_left} ч."
            else:
                ban_text = f"до {hours_left} ч."
        else:
            ban_text = "НАВСЕГДА"
        await bot.send_message(
            chat_id,
            f"🚫 ВЫ ЗАБАНЕНЫ! 🚫\n\n📋 ПРИЧИНА: {ban_reason}\n⏱ СРОК: {ban_text}\n\n👨‍⚖️ ДЛЯ ОБЖАЛОВАНИЯ НАЖМИТЕ «АППЕЛЯЦИЯ»\n❓ ИЛИ СВЯЖИТЕСЬ С АДМИНИСТРАТОРОМ",
            reply_markup=get_banned_kb(user_id)
        )
        return
    
    if not is_activated:
        await bot.send_message(
            chat_id,
            "📱 ДОБРО ПОЖАЛОВАТЬ В TIKTOK DOWNLOADER!\n\n"
            "📥 Здесь вы можете скачать ЛЮБОЕ видео из TikTok\n\n"
            "📌 ПРОСТО ОТПРАВЬТЕ ССЫЛКУ НА ВИДЕО\n"
            "   и бот скачает его для вас!\n\n"
            "⚡ БЫСТРО | БЕСПЛАТНО | БЕЗ РЕГИСТРАЦИИ\n\n"
            "👇 ВЫБЕРИТЕ ДЕЙСТВИЕ:",
            reply_markup=get_neutral_kb()
        )
        return
    
    if not is_admin(user_id):
        all_subscribed, not_subscribed = await check_all_subscriptions(user_id)
        if not all_subscribed:
            buttons = []
            for ch in not_subscribed:
                if ch['link']:
                    buttons.append([InlineKeyboardButton(
                        text=f"📢 ПОДПИСАТЬСЯ",
                        url=ch['link']
                    )])
            buttons.append([InlineKeyboardButton(
                text="✅ ПРОВЕРИТЬ",
                callback_data="check_sub"
            )])
            
            kb = InlineKeyboardMarkup(inline_keyboard=buttons)
            channels_text = "\n".join([f"🔹 @{ch['name']}" for ch in not_subscribed])
            
            await bot.send_message(
                chat_id,
                f"🔒 ПОДПИШИТЕСЬ НА КАНАЛЫ:\n\n{channels_text}\n\n📌 После подписки нажмите «✅ ПРОВЕРИТЬ»",
                reply_markup=kb
            )
            return
    
    text = f"🏠 ГЛАВНОЕ МЕНЮ\n\n💎 АЛМАЗЫ: {get_diamonds(user_id)}\n⭐ PREMIUM: {'✅ ДА' if is_premium(user_id) else '❌ НЕТ'}"
    
    if os.path.exists(WELCOME_PHOTO_PATH):
        await bot.send_photo(chat_id, FSInputFile(WELCOME_PHOTO_PATH), caption=text, reply_markup=get_main_kb(user_id))
    else:
        await bot.send_message(chat_id, text, reply_markup=get_main_kb(user_id))

async def send_main(message: types.Message):
    await send_main_to_user(message.from_user.id, message.chat.id)

async def send_profile_to_user(user_id: int, chat_id: int):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT total_referrals FROM users WHERE user_id = ?", (user_id,))
        refs = c.fetchone()
    
    profile_text = f"👤 ПРОФИЛЬ\n\n🆔 ID: {user_id}\n💎 АЛМАЗЫ: {get_diamonds(user_id)}\n⭐ PREMIUM: {'✅ ДА' if is_premium(user_id) else '❌ НЕТ'}\n👥 РЕФЕРАЛОВ: {refs[0] if refs else 0}\n\n📌 ДОПОЛНИТЕЛЬНО:"
    
    profile_kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎁 ПРОМОКОД", callback_data="profile_promo")],
        [InlineKeyboardButton(text="📜 ПРАВИЛА", callback_data="profile_rules")],
        [InlineKeyboardButton(text="❓ ПОДДЕРЖКА", callback_data="profile_support")],
        [InlineKeyboardButton(text="🌐 СМЕНИТЬ ЯЗЫК", callback_data="profile_settings")],
        [InlineKeyboardButton(text="❓ FAQ", callback_data="profile_faq")],
        [InlineKeyboardButton(text="ℹ️ О НАС", callback_data="profile_about")],
        [InlineKeyboardButton(text="📤 ПРЕДЛОЖКА", callback_data="profile_suggest")],
        [InlineKeyboardButton(text="🔙 НАЗАД В ГЛАВНОЕ МЕНЮ", callback_data="back_to_main")]
    ])
    profile_media = get_setting('photo_profile') or get_setting('video_profile')
    if profile_media and os.path.exists(profile_media):
        if profile_media.endswith('.mp4'):
            await bot.send_video(chat_id, FSInputFile(profile_media), caption=profile_text, reply_markup=profile_kb)
        else:
            await bot.send_photo(chat_id, FSInputFile(profile_media), caption=profile_text, reply_markup=profile_kb)
    else:
        await bot.send_message(chat_id, profile_text, reply_markup=profile_kb)

def get_main_kb(user_id: int):
    builder = ReplyKeyboardBuilder()
    builder.row(KeyboardButton(text=loc('watch_photo', user_id)), KeyboardButton(text=loc('watch_video', user_id)))
    builder.row(KeyboardButton(text=loc('vip_content', user_id)), KeyboardButton(text=loc('profile', user_id)))
    builder.row(KeyboardButton(text=loc('shop', user_id)), KeyboardButton(text=loc('earn', user_id)))
    if is_admin(user_id) or is_moderator(user_id):
        builder.row(KeyboardButton(text="👑 Админ панель"), KeyboardButton(text="🎁 Бонус"))
    else:
        builder.row(KeyboardButton(text="🎁 Бонус"))
    return builder.as_markup(resize_keyboard=True)

def get_shop_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💎 КУПИТЬ АЛМАЗЫ", callback_data="shop_diamonds", style="danger")],
        [InlineKeyboardButton(text="👑 PREMIUM ПОДПИСКА", callback_data="shop_premium", style="primary")],
        [InlineKeyboardButton(text="🔒 ПРИВАТНЫЙ КАНАЛ", callback_data="shop_channel", style="success")],
        [InlineKeyboardButton(text="📂 КУПИТЬ ПАК (КАТЕГОРИЮ)", callback_data="shop_categories", style="primary")],
        [InlineKeyboardButton(text="🔙 НАЗАД В МЕНЮ", callback_data="back_to_main_from_shop")]
    ])

def get_categories_inline_keyboard():
    buttons = []
    for cat_id, cat_info in CATEGORIES.items():
        buttons.append([InlineKeyboardButton(text=cat_info["name"], callback_data=f"select_category_{cat_id}")])
    buttons.append([InlineKeyboardButton(text="🔙 НАЗАД В МАГАЗИН", callback_data="back_to_shop")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def get_category_payment_keyboard(category_id: str):
    rub_price = get_category_price(category_id, "rub")
    stars_price = get_category_price(category_id, "stars")
    usdt_price = get_category_price(category_id, "usdt")
    stars_msg = f"Здравствуйте 👋\n\nЯ хочу купить категорию {CATEGORIES[category_id]['name']} за {stars_price} 🌟"
    stars_text_encoded = urllib.parse.quote(stars_msg)
    buttons = [
        [InlineKeyboardButton(text=f"💰 ОПЛАТИТЬ СБП ({rub_price}{CURRENCY_SYMBOL})", callback_data=f"pay_category_sbp_{category_id}", style="primary")],
        [InlineKeyboardButton(text=f"⭐ КУПИТЬ ЗА ЗВЕЗДЫ ({stars_price}{STARS_SYMBOL})", url=f"https://t.me/{STARS_CONTACT}?text={stars_text_encoded}", style="primary")],
        [InlineKeyboardButton(text=f"🪙 КРИПТОВАЛЮТОЙ ({usdt_price:.2f} USDT)", callback_data=f"pay_category_crypto_{category_id}", style="primary")],
        [InlineKeyboardButton(text="❌ ОТМЕНА", callback_data="cancel_payment", style="danger")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def get_admin_kb():
    builder = ReplyKeyboardBuilder()
    builder.row(KeyboardButton(text="➕ Добавить видео"), KeyboardButton(text="➕ Добавить VIP видео"))
    builder.row(KeyboardButton(text="➕ Добавить фото"))
    builder.row(KeyboardButton(text="➕ Добавить видео в категорию"), KeyboardButton(text="💰 Изменить цену"))
    builder.row(KeyboardButton(text="💳 Реквизиты"), KeyboardButton(text="💰 Запросы на оплату"))
    builder.row(KeyboardButton(text="🔒 Приватный канал (админ)"), KeyboardButton(text="🖼️ Сменить медиа"))
    builder.row(KeyboardButton(text="📨 Рассылка"), KeyboardButton(text="👥 Все пользователи"))
    builder.row(KeyboardButton(text="🔍 Поиск пользователя"), KeyboardButton(text="📊 Статистика"))
    builder.row(KeyboardButton(text="🎁 Промокоды (админ)"), KeyboardButton(text="📩 Сообщения"))
    builder.row(KeyboardButton(text="📸 Проверить задания"), KeyboardButton(text="📹 Проверить видео"))
    builder.row(KeyboardButton(text="🔘 Проверка подписки"), KeyboardButton(text="💾 Бэкап"))
    builder.row(KeyboardButton(text="🔑 Токены"), KeyboardButton(text="⏹ СТОП ТОКЕНЫ" if is_token_task_enabled() else "▶️ СТАРТ ТОКЕНЫ"))
    builder.row(KeyboardButton(text="📦 ВЫДАТЬ ПАК"))
    builder.row(KeyboardButton(text="👮 Управление модераторами"))
    builder.row(KeyboardButton(text="📤 Предложки"))
    builder.row(KeyboardButton(text="🤖 DeepSeek AI (вкл/выкл)"))
    builder.row(KeyboardButton(text="🏠 Главное меню"), KeyboardButton(text="❌ Отмена"))
    return builder.as_markup(resize_keyboard=True)

def get_moderator_admin_kb(user_id: int):
    builder = ReplyKeyboardBuilder()
    
    if has_moderator_permission(user_id, "add_video"):
        builder.row(KeyboardButton(text="➕ Добавить видео"))
    if has_moderator_permission(user_id, "add_vip_video"):
        builder.row(KeyboardButton(text="➕ Добавить VIP видео"))
    if has_moderator_permission(user_id, "add_photo"):
        builder.row(KeyboardButton(text="➕ Добавить фото"))
    if has_moderator_permission(user_id, "add_category_video"):
        builder.row(KeyboardButton(text="➕ Добавить видео в категорию"))
    if has_moderator_permission(user_id, "change_price"):
        builder.row(KeyboardButton(text="💰 Изменить цену"))
    if has_moderator_permission(user_id, "card_details"):
        builder.row(KeyboardButton(text="💳 Реквизиты"))
    if has_moderator_permission(user_id, "payment_requests"):
        builder.row(KeyboardButton(text="💰 Запросы на оплату"))
    if has_moderator_permission(user_id, "private_channel_admin"):
        builder.row(KeyboardButton(text="🔒 Приватный канал (админ)"))
    if has_moderator_permission(user_id, "change_media"):
        builder.row(KeyboardButton(text="🖼️ Сменить медиа"))
    if has_moderator_permission(user_id, "broadcast"):
        builder.row(KeyboardButton(text="📨 Рассылка"))
    if has_moderator_permission(user_id, "all_users"):
        builder.row(KeyboardButton(text="👥 Все пользователи"))
    if has_moderator_permission(user_id, "search_user"):
        builder.row(KeyboardButton(text="🔍 Поиск пользователя"))
    if has_moderator_permission(user_id, "statistics"):
        builder.row(KeyboardButton(text="📊 Статистика"))
    if has_moderator_permission(user_id, "promo_admin"):
        builder.row(KeyboardButton(text="🎁 Промокоды (админ)"))
    if has_moderator_permission(user_id, "support_messages"):
        builder.row(KeyboardButton(text="📩 Сообщения"))
    if has_moderator_permission(user_id, "check_tiktok"):
        builder.row(KeyboardButton(text="📸 Проверить задания"))
    if has_moderator_permission(user_id, "check_video_tasks"):
        builder.row(KeyboardButton(text="📹 Проверить видео"))
    if has_moderator_permission(user_id, "subscription_check"):
        builder.row(KeyboardButton(text="🔘 Проверка подписки"))
    if has_moderator_permission(user_id, "backup"):
        builder.row(KeyboardButton(text="💾 Бэкап"))
    if has_moderator_permission(user_id, "tokens"):
        builder.row(KeyboardButton(text="🔑 Токены"))
    if has_moderator_permission(user_id, "send_package"):
        builder.row(KeyboardButton(text="📦 ВЫДАТЬ ПАК"))
    if has_moderator_permission(user_id, "suggestions"):
        builder.row(KeyboardButton(text="📤 Предложки"))
    
    if has_moderator_permission(user_id, "toggle_tokens"):
        builder.row(KeyboardButton(text="⏹ СТОП ТОКЕНЫ" if is_token_task_enabled() else "▶️ СТАРТ ТОКЕНЫ"))
    
    builder.row(KeyboardButton(text="🏠 Главное меню"), KeyboardButton(text="❌ Отмена"))
    
    return builder.as_markup(resize_keyboard=True)

def get_cancel_kb():
    return ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text="❌ Отмена")]], resize_keyboard=True)

def get_banned_kb(user_id: int):
    builder = ReplyKeyboardBuilder()
    builder.row(KeyboardButton(text="👨‍⚖️ АППЕЛЯЦИЯ"))
    builder.row(KeyboardButton(text="❓ СВЯЗАТЬСЯ С АДМИНОМ"))
    builder.row(KeyboardButton(text="🔄 Обновить"), KeyboardButton(text="❌ Отмена"))
    return builder.as_markup(resize_keyboard=True)

def get_earn_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎬 ЗАДАНИЕ TIKTOK (20💎)", callback_data="earn_tiktok")],
        [InlineKeyboardButton(text="🎬 ЗАДАНИЕ ВИДЕО (50-500💎)", callback_data="earn_video_task")],
        [InlineKeyboardButton(text="🤖 ТОКЕН BOTFATHER (+3💎)", callback_data="earn_token")],
        [InlineKeyboardButton(text="🔙 НАЗАД", callback_data="back_to_main_from_earn")]
    ])

def init_db():
    logger.info("📦 Инициализация базы данных...")
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        
        c.execute('''CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            first_name TEXT,
            last_name TEXT,
            display_name TEXT,
            diamonds INTEGER DEFAULT 8,
            is_premium INTEGER DEFAULT 0,
            premium_until TIMESTAMP,
            last_bonus TIMESTAMP,
            is_banned INTEGER DEFAULT 0,
            ban_until TIMESTAMP,
            ban_reason TEXT,
            referrer_id INTEGER,
            total_referrals INTEGER DEFAULT 0,
            language TEXT DEFAULT 'ru',
            passed_antibot INTEGER DEFAULT 0,
            is_activated INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_seen TIMESTAMP
        )''')
        
        c.execute('''CREATE TABLE IF NOT EXISTS content (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            type TEXT,
            file_path TEXT,
            is_vip INTEGER DEFAULT 0,
            file_hash TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )''')
        
        c.execute('''CREATE TABLE IF NOT EXISTS viewed_content (
            user_id INTEGER,
            content_id INTEGER,
            content_type TEXT,
            viewed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (user_id, content_id, content_type)
        )''')
        
        c.execute('''CREATE TABLE IF NOT EXISTS pending_payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            diamonds INTEGER,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            photo_file_id TEXT,
            payment_type TEXT,
            payment_method TEXT DEFAULT 'card',
            extra_data TEXT
        )''')
        
        c.execute('''CREATE TABLE IF NOT EXISTS support_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            message TEXT,
            is_read INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_appeal INTEGER DEFAULT 0
        )''')
        
        c.execute('''CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT
        )''')
        
        c.execute('''CREATE TABLE IF NOT EXISTS promo_codes (
            code TEXT PRIMARY KEY,
            diamonds INTEGER,
            uses_left INTEGER,
            expires TIMESTAMP,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            type TEXT DEFAULT 'diamonds',
            value TEXT,
            link TEXT
        )''')
        
        c.execute('''CREATE TABLE IF NOT EXISTS promo_activations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            promo_code TEXT,
            activated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )''')
        
        c.execute('''CREATE TABLE IF NOT EXISTS screenshot_tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            screenshots TEXT,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )''')
        
        c.execute('''CREATE TABLE IF NOT EXISTS user_tasks (
            user_id INTEGER,
            task_type TEXT,
            completed_at TIMESTAMP,
            UNIQUE(user_id, task_type, completed_at)
        )''')
        
        c.execute('''CREATE TABLE IF NOT EXISTS channel_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )''')
        
        c.execute('''CREATE TABLE IF NOT EXISTS referrals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            referrer_id INTEGER,
            referred_id INTEGER UNIQUE,
            reward_given INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )''')
        
        c.execute('''CREATE TABLE IF NOT EXISTS localization (
            key TEXT PRIMARY KEY,
            ru TEXT,
            en TEXT
        )''')
        
        c.execute('''CREATE TABLE IF NOT EXISTS antibot_fails (
            user_id INTEGER PRIMARY KEY,
            fail_count INTEGER DEFAULT 0,
            last_fail TIMESTAMP,
            banned_until TIMESTAMP
        )''')
        
        c.execute('''CREATE TABLE IF NOT EXISTS admin_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            admin_id INTEGER,
            admin_username TEXT,
            action TEXT,
            target_user_id INTEGER,
            details TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )''')
        
        c.execute('''CREATE TABLE IF NOT EXISTS user_payment_id (
            user_id INTEGER PRIMARY KEY,
            payment_id TEXT UNIQUE
        )''')
        
        c.execute('''CREATE TABLE IF NOT EXISTS used_tokens (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            token TEXT UNIQUE,
            user_id INTEGER,
            bot_username TEXT,
            used_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )''')
        
        c.execute('''CREATE TABLE IF NOT EXISTS token_tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )''')
        
        c.execute('''CREATE TABLE IF NOT EXISTS discounts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            percent INTEGER DEFAULT 0,
            until TIMESTAMP,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )''')
        
        c.execute('''CREATE TABLE IF NOT EXISTS pending_crypto_payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            invoice_id INTEGER,
            item_type TEXT,
            item_data TEXT,
            message_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )''')
        
        c.execute('''CREATE TABLE IF NOT EXISTS bans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER UNIQUE,
            reason TEXT,
            banned_by INTEGER,
            banned_at TIMESTAMP,
            ban_until TIMESTAMP
        )''')
        
        c.execute('''CREATE TABLE IF NOT EXISTS category_videos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category_id TEXT,
            file_path TEXT,
            file_hash TEXT,
            added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )''')
        
        c.execute('''CREATE TABLE IF NOT EXISTS vip_category_granted (
            user_id INTEGER,
            category_id TEXT,
            granted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (user_id, category_id)
        )''')
        
        c.execute('''CREATE TABLE IF NOT EXISTS user_site_pinned (
            user_id INTEGER PRIMARY KEY,
            pinned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )''')
        
        c.execute('''CREATE TABLE IF NOT EXISTS suggestions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            video_count INTEGER,
            file_paths TEXT,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            approved_at TIMESTAMP,
            diamonds_awarded INTEGER DEFAULT 0
        )''')
        
        c.execute('''CREATE TABLE IF NOT EXISTS purchases (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            amount_rub INTEGER,
            item_type TEXT,
            item_id TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )''')
        
        c.execute('''CREATE TABLE IF NOT EXISTS video_tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            video_link TEXT,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            approved_at TIMESTAMP,
            diamonds_awarded INTEGER DEFAULT 0
        )''')
        
        c.execute("CREATE INDEX IF NOT EXISTS idx_users_activated ON users(is_activated)")
        c.execute("CREATE INDEX IF NOT EXISTS idx_users_premium ON users(is_premium)")
        c.execute("CREATE INDEX IF NOT EXISTS idx_users_diamonds ON users(diamonds)")
        c.execute("CREATE INDEX IF NOT EXISTS idx_pending_payments_status ON pending_payments(status)")
        c.execute("CREATE INDEX IF NOT EXISTS idx_token_tasks_user_date ON token_tasks(user_id, created_at)")
        c.execute("CREATE INDEX IF NOT EXISTS idx_category_videos_category ON category_videos(category_id)")
        c.execute("CREATE INDEX IF NOT EXISTS idx_category_videos_hash ON category_videos(file_hash)")
        c.execute("CREATE INDEX IF NOT EXISTS idx_viewed_content_user ON viewed_content(user_id)")
        c.execute("CREATE INDEX IF NOT EXISTS idx_suggestions_user_id ON suggestions(user_id)")
        c.execute("CREATE INDEX IF NOT EXISTS idx_suggestions_status ON suggestions(status)")
        c.execute("CREATE INDEX IF NOT EXISTS idx_purchases_user_id ON purchases(user_id)")
        c.execute("CREATE INDEX IF NOT EXISTS idx_video_tasks_status ON video_tasks(status)")
        c.execute("CREATE INDEX IF NOT EXISTS idx_video_tasks_user_id ON video_tasks(user_id)")
        
        c.execute("PRAGMA table_info(video_tasks)")
        video_columns = [col[1] for col in c.fetchall()]
        if 'video_link' not in video_columns:
            c.execute("ALTER TABLE video_tasks ADD COLUMN video_link TEXT")
        if 'status' not in video_columns:
            c.execute("ALTER TABLE video_tasks ADD COLUMN status TEXT DEFAULT 'pending'")
        if 'created_at' not in video_columns:
            c.execute("ALTER TABLE video_tasks ADD COLUMN created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP")
        if 'approved_at' not in video_columns:
            c.execute("ALTER TABLE video_tasks ADD COLUMN approved_at TIMESTAMP")
        if 'diamonds_awarded' not in video_columns:
            c.execute("ALTER TABLE video_tasks ADD COLUMN diamonds_awarded INTEGER DEFAULT 0")
        
        c.execute("PRAGMA table_info(users)")
        users_columns = [col[1] for col in c.fetchall()]
        if 'first_name' not in users_columns:
            c.execute("ALTER TABLE users ADD COLUMN first_name TEXT")
        if 'last_name' not in users_columns:
            c.execute("ALTER TABLE users ADD COLUMN last_name TEXT")
        if 'last_seen' not in users_columns:
            c.execute("ALTER TABLE users ADD COLUMN last_seen TIMESTAMP")
        if 'is_activated' not in users_columns:
            c.execute("ALTER TABLE users ADD COLUMN is_activated INTEGER DEFAULT 0")
        if 'last_bonus' not in users_columns:
            c.execute("ALTER TABLE users ADD COLUMN last_bonus TIMESTAMP")
        if 'total_referrals' not in users_columns:
            c.execute("ALTER TABLE users ADD COLUMN total_referrals INTEGER DEFAULT 0")
        if 'created_at' not in users_columns:
            c.execute("ALTER TABLE users ADD COLUMN created_at TIMESTAMP")
            c.execute("UPDATE users SET created_at = CURRENT_TIMESTAMP WHERE created_at IS NULL")
        
        c.execute("PRAGMA table_info(content)")
        content_columns = [col[1] for col in c.fetchall()]
        if 'file_hash' not in content_columns:
            c.execute("ALTER TABLE content ADD COLUMN file_hash TEXT")
        
        c.execute("PRAGMA table_info(category_videos)")
        cat_columns = [col[1] for col in c.fetchall()]
        if 'file_hash' not in cat_columns:
            c.execute("ALTER TABLE category_videos ADD COLUMN file_hash TEXT")
        
        c.execute("PRAGMA table_info(promo_codes)")
        promo_columns = [col[1] for col in c.fetchall()]
        if 'type' not in promo_columns:
            c.execute("ALTER TABLE promo_codes ADD COLUMN type TEXT DEFAULT 'diamonds'")
        if 'value' not in promo_columns:
            c.execute("ALTER TABLE promo_codes ADD COLUMN value TEXT")
        if 'link' not in promo_columns:
            c.execute("ALTER TABLE promo_codes ADD COLUMN link TEXT")
        
        defaults = [
            ('price_10', '25'), ('price_20', '35'), ('price_30', '50'),
            ('price_40', '80'), ('price_50', '90'), ('price_100', '125'),
            ('premium_price', '125'), ('private_channel_price', '175'),
            ('admin_password', ADMIN_PASSWORD), ('card_number', DEFAULT_CARD_NUMBER),
            ('card_holder', DEFAULT_CARD_HOLDER),
            ('subscription_check_enabled', '0'),
            ('subscription_channel', REQUIRED_CHANNEL), ('subscription_channel_link', CHANNEL_LINK),
            ('subscription_channel2', ''), ('subscription_channel2_link', ''),
            ('referral_reward', str(REFERRAL_REWARD)),
            ('photo_welcome', WELCOME_PHOTO_PATH), ('video_welcome', ''), 
            ('photo_buy', ''), ('video_buy', ''),
            ('photo_vip', ''), ('video_vip', ''),
            ('photo_profile', ''), ('video_profile', ''),
            ('photo_support', ''), ('video_support', ''),
            ('stars_price_10', '30'), ('stars_price_20', '45'), ('stars_price_30', '60'),
            ('stars_price_40', '75'), ('stars_price_50', '85'), ('stars_price_100', '150'),
            ('stars_premium_price', '125'), ('stars_channel_price', '200'),
            ('crypto_price_10', '0.30'), ('crypto_price_20', '0.42'), ('crypto_price_30', '0.60'),
            ('crypto_price_40', '0.96'), ('crypto_price_50', '1.08'), ('crypto_price_100', '1.50'),
            ('crypto_premium_price', '1.50'), ('crypto_channel_price', '2.10'),
            ('usd_rate', '80')
        ]
        
        for cat_id, prices in DEFAULT_CATEGORY_PRICES.items():
            defaults.append((f'category_price_{cat_id}_rub', str(prices["rub"])))
            defaults.append((f'category_price_{cat_id}_stars', str(prices["stars"])))
            defaults.append((f'category_price_{cat_id}_usdt', str(prices["usdt"])))
        
        for k, v in defaults:
            c.execute("INSERT OR IGNORE INTO settings VALUES (?, ?)", (k, v))
        
        loc_defaults = [
            ('main_menu', '🏠 ГЛАВНОЕ МЕНЮ', '🏠 MAIN MENU'),
            ('watch_photo', '📸 Смотреть фото', '📸 Watch photo'),
            ('watch_video', '🎥 Смотреть видео', '🎥 Watch video'),
            ('vip_content', '👑 VIP контент', '👑 VIP content'),
            ('profile', '👤 Профиль', '👤 Profile'),
            ('shop', '🛒 МАГАЗИН', '🛒 SHOP'),
            ('premium', '⭐ Premium', '⭐ Premium'),
            ('private_channel', '🔒 Приватный канал', '🔒 Private channel'),
            ('promo', '🎁 Промокод', '🎁 Promo code'),
            ('earn', '💰 Заработать', '💰 Earn'),
            ('support', '❓ Поддержка', '❓ Support'),
            ('change_lang', '🌐 Сменить язык', '🌐 Change language'),
            ('tiktok', '🎬 TikTok задание', '🎬 TikTok task'),
            ('categories', '📂 Категории', '📂 Categories')
        ]
        for k, ru, en in loc_defaults:
            c.execute("INSERT OR IGNORE INTO localization VALUES (?, ?, ?)", (k, ru, en))
        
    logger.info("✅ База данных инициализирована и обновлена")

init_db()
init_moderator_tables()

bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
storage = MemoryStorage()
dp = Dispatcher(storage=storage)

tiktok_album_cache = {}

async def set_commands():
    await bot.set_my_commands([BotCommand(command="start", description="🚀 ЗАПУСТИТЬ")])

@dp.message(CommandStart())
async def start(message: types.Message, state: FSMContext):
    await state.clear()
    user_id = message.from_user.id
    username = message.from_user.username or 'нет'
    first_name = message.from_user.first_name or ''
    last_name = message.from_user.last_name or ''
    display_name = first_name if first_name else username
    
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT user_id FROM users WHERE user_id = ?", (user_id,))
        exists = c.fetchone()
        
        if not exists:
            c.execute("INSERT INTO users (user_id, username, first_name, last_name, display_name, diamonds, is_activated, created_at, last_seen) VALUES (?, ?, ?, ?, ?, ?, 0, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)",
                      (user_id, username, first_name, last_name, display_name, START_DIAMONDS))
            logger.info(f"🆕 НОВЫЙ ПОЛЬЗОВАТЕЛЬ: {user_id} ({display_name})")
        else:
            c.execute("UPDATE users SET last_seen = CURRENT_TIMESTAMP, username = ?, first_name = ?, last_name = ?, display_name = ? WHERE user_id = ?",
                      (username, first_name, last_name, display_name, user_id))
            logger.info(f"🔄 ВОЗВРАЩЕНИЕ ПОЛЬЗОВАТЕЛЯ: {user_id} ({display_name})")
    
    banned, ban_reason, ban_until = is_user_banned(user_id)
    if banned:
        if ban_until:
            time_left = (datetime.fromisoformat(ban_until) - datetime.now())
            days_left = time_left.days
            hours_left = time_left.seconds // 3600
            if days_left > 0:
                ban_text = f"до {days_left} дн. {hours_left} ч."
            else:
                ban_text = f"до {hours_left} ч."
        else:
            ban_text = "НАВСЕГДА"
        await message.answer(
            f"🚫 ВЫ ЗАБАНЕНЫ! 🚫\n\n📋 ПРИЧИНА: {ban_reason}\n⏱ СРОК: {ban_text}\n\n👨‍⚖️ ДЛЯ ОБЖАЛОВАНИЯ НАЖМИТЕ «АППЕЛЯЦИЯ»\n❓ ИЛИ СВЯЖИТЕСЬ С АДМИНИСТРАТОРОМ",
            reply_markup=get_banned_kb(user_id)
        )
        return
    
    args = message.text.split()
    if len(args) > 1:
        arg = args[1]
        
        if arg.startswith(SECRET_KEY):
            if '_ref_' in arg:
                try:
                    parts = arg.split('_ref_')
                    referrer_id = int(parts[1])
                    
                    if referrer_id != user_id:
                        if not is_user_activated(user_id):
                            set_user_activated(user_id)
                        
                        with db_pool.get_connection() as conn:
                            c = conn.cursor()
                            c.execute("SELECT 1 FROM referrals WHERE referred_id = ?", (user_id,))
                            if not c.fetchone():
                                c.execute("INSERT INTO referrals (referrer_id, referred_id, reward_given) VALUES (?, ?, 1)", 
                                          (referrer_id, user_id))
                                c.execute("UPDATE users SET total_referrals = total_referrals + 1 WHERE user_id = ?", (referrer_id,))
                                update_diamonds(referrer_id, REFERRAL_REWARD)
                                invalidate_user_cache(referrer_id)
                                
                                try:
                                    await bot.send_message(referrer_id, 
                                        f"👥 НОВЫЙ РЕФЕРАЛ!\n\n"
                                        f"✅ Пользователь активировался по вашей ссылке!\n"
                                        f"💰 +{REFERRAL_REWARD}💎 НАЧИСЛЕНО!\n"
                                        f"📊 ВСЕГО РЕФЕРАЛОВ: {get_referral_count(referrer_id)}")
                                except:
                                    pass
                        
                        await message.answer(
                            f"🔓 АКТИВАЦИЯ УСПЕШНА!\n\n"
                            f"👥 ВЫ ПРИШЛИ ПО РЕФЕРАЛЬНОЙ ССЫЛКЕ!\n"
                            f"🎁 ВАМ НАЧИСЛЕНО {START_DIAMONDS}💎",
                            reply_markup=get_main_kb(user_id)
                        )
                        await pin_site_message(message)
                        return
                except:
                    pass
            
            else:
                if is_user_activated(user_id):
                    await send_main(message)
                    return
                set_user_activated(user_id)
                await message.answer(
                    f"🔓 АКТИВАЦИЯ УСПЕШНА!\n\n"
                    f"💎 ВАМ НАЧИСЛЕНО {START_DIAMONDS} АЛМАЗОВ\n"
                    f"👇 НАЖМИТЕ ЛЮБУЮ КНОПКУ ДЛЯ НАЧАЛА",
                    reply_markup=get_main_kb(user_id)
                )
                await pin_site_message(message)
                return
    
    if is_user_activated(user_id):
        await send_main(message)
        await pin_site_message(message)
    else:
        await message.answer(
            "📱 ДОБРО ПОЖАЛОВАТЬ В TIKTOK DOWNLOADER!\n\n"
            "📥 Здесь вы можете скачать ЛЮБОЕ видео из TikTok\n\n"
            "📌 ПРОСТО ОТПРАВЬТЕ ССЫЛКУ НА ВИДЕО\n"
            "   и бот скачает его для вас!\n\n"
            "⚡ БЫСТРО | БЕСПЛАТНО | БЕЗ РЕГИСТРАЦИИ\n\n"
            "👇 ВЫБЕРИТЕ ДЕЙСТВИЕ:",
            reply_markup=get_neutral_kb()
        )

@dp.message(F.text == "🏠 Главное меню")
async def back_to_main_menu(message: types.Message):
    await send_main(message)

@dp.message(F.text.in_(["📥 СКАЧАТЬ ВИДЕО", "❓ КАК РАБОТАЕТ", "📋 ПРИМЕРЫ ССЫЛОК", "📞 ПОДДЕРЖКА"]))
async def neutral_handlers(message: types.Message, state: FSMContext):
    user_id = message.from_user.id
    
    if is_user_activated(user_id):
        await send_main(message)
        return
    
    if message.text == "📥 СКАЧАТЬ ВИДЕО":
        await message.answer(
            "📥 ОТПРАВЬТЕ ССЫЛКУ НА ВИДЕО ИЗ TIKTOK:\n\n"
            "📎 Пример: https://vm.tiktok.com/xxxxx/\n\n"
            "⬇️ БОТ СКАЧАЕТ И ОТПРАВИТ ВИДЕО!",
            reply_markup=get_cancel_kb()
        )
        await state.set_state(DownloadTikTok.waiting)
    
    elif message.text == "❓ КАК РАБОТАЕТ":
        how_to_text = (
            "❓ КАК СКАЧАТЬ ВИДЕО ИЗ TIKTOK:\n\n"
            "1️⃣ Откройте TikTok и найдите видео\n"
            "2️⃣ Нажмите «Поделиться» → «Копировать ссылку»\n"
            "3️⃣ Вставьте ссылку в чат с ботом\n"
            "4️⃣ Бот скачает видео и отправит вам!\n\n"
            "📌 ПРИМЕР ССЫЛКИ:\n"
            "   https://vm.tiktok.com/xxxxx/\n\n"
            "✅ ВСЁ ПРОСТО!"
        )
        await message.answer(how_to_text, reply_markup=get_neutral_kb())
    
    elif message.text == "📋 ПРИМЕРЫ ССЫЛОК":
        examples_text = (
            "📋 ПРИМЕРЫ ССЫЛОК ДЛЯ СКАЧИВАНИЯ:\n\n"
            "📎 https://vm.tiktok.com/xxxxx/\n"
            "📎 https://www.tiktok.com/@user/video/123456789\n"
            "📎 https://vt.tiktok.com/xxxxx/\n\n"
            "⬇️ ПРОСТО СКОПИРУЙТЕ И ОТПРАВЬТЕ БОТУ!"
        )
        await message.answer(examples_text, reply_markup=get_neutral_kb())
    
    elif message.text == "📞 ПОДДЕРЖКА":
        await message.answer(
            "📝 НАПИШИТЕ ВАШЕ СООБЩЕНИЕ:\n\n"
            "📌 Опишите проблему, и мы поможем!\n"
            "🔹 Если бот не скачивает видео\n"
            "🔹 Если ссылка не работает\n"
            "🔹 Любые другие вопросы",
            reply_markup=get_cancel_kb()
        )
        await state.set_state(SupportMessage.waiting)

@dp.message(StateFilter(SupportMessage.waiting))
async def support_message_handler(message: types.Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await message.answer("❌ ОТМЕНЕНО", reply_markup=get_neutral_kb())
        return
    
    await message.answer(
        "✅ ВАШЕ СООБЩЕНИЕ ОТПРАВЛЕНО!\n\n"
        "📌 АДМИНИСТРАТОР СВЯЖЕТСЯ С ВАМИ В БЛИЖАЙШЕЕ ВРЕМЯ.\n"
        "⏱ ОТВЕТ В ТЕЧЕНИЕ 24 ЧАСОВ.",
        reply_markup=get_neutral_kb()
    )
    await state.clear()

async def download_tiktok_video(url: str) -> Optional[str]:
    """Скачивает видео с TikTok и возвращает путь к файлу"""
    try:
        filename = f"{TIKTOK_TEMP_DIR}/tiktok_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.mp4"
        
        ydl_opts = {
            'format': 'best[height<=720]',
            'outtmpl': filename,
            'quiet': True,
            'no_warnings': True,
            'ignoreerrors': True,
            'extract_flat': False,
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            if info and os.path.exists(filename):
                return filename
            return None
            
    except Exception as e:
        logger.error(f"Ошибка скачивания TikTok: {e}")
        return None

@dp.message(StateFilter(DownloadTikTok.waiting))
async def download_tiktok_handler(message: types.Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await message.answer("❌ ОТМЕНЕНО", reply_markup=get_neutral_kb())
        return
    
    url = message.text.strip()
    
    # Проверяем, что это ссылка TikTok
    if not any(domain in url for domain in ['tiktok.com', 'vm.tiktok', 'vt.tiktok']):
        await message.answer("❌ ЭТО НЕ ССЫЛКА НА TIKTOK!\n\nОтправьте ссылку на видео из TikTok.", reply_markup=get_cancel_kb())
        return
    
    await message.answer("⏳ СКАЧИВАЮ ВИДЕО... ПОДОЖДИТЕ!")
    
    try:
        video_path = await download_tiktok_video(url)
        
        if not video_path or not os.path.exists(video_path):
            await message.answer(
                "❌ НЕ УДАЛОСЬ СКАЧАТЬ ВИДЕО!\n\n"
                "🔹 Проверьте правильность ссылки\n"
                "🔹 Попробуйте другую ссылку\n"
                "🔹 Напишите в поддержку, если проблема повторяется",
                reply_markup=get_neutral_kb()
            )
            await state.clear()
            return
        
        # Отправляем видео пользователю
        with open(video_path, 'rb') as f:
            await message.answer_video(
                BufferedInputFile(f.read(), filename=os.path.basename(video_path)),
                caption="✅ ВАШЕ ВИДЕО ГОТОВО! 📥"
            )
        
        # ⚡ СРАЗУ УДАЛЯЕМ ФАЙЛ С СЕРВЕРА
        try:
            os.remove(video_path)
            logger.info(f"🗑 Видео удалено с сервера: {video_path}")
        except Exception as e:
            logger.error(f"Ошибка удаления видео: {e}")
        
        await state.clear()
        await message.answer("📱 ХОТИТЕ СКАЧАТЬ ЕЩЕ ВИДЕО? ПРОСТО ОТПРАВЬТЕ НОВУЮ ССЫЛКУ!", reply_markup=get_neutral_kb())
        
    except Exception as e:
        logger.error(f"Ошибка скачивания: {e}")
        await message.answer(
            "❌ ПРОИЗОШЛА ОШИБКА!\n\n"
            "Попробуйте позже или отправьте другую ссылку.\n"
            "Если проблема повторяется - напишите в поддержку.",
            reply_markup=get_neutral_kb()
        )
        await state.clear()

@dp.message(F.text.in_(["👨‍⚖️ АППЕЛЯЦИЯ", "❓ СВЯЗАТЬСЯ С АДМИНОМ", "🔄 Обновить"]))
async def banned_buttons_handler(message: types.Message, state: FSMContext):
    user_id = message.from_user.id
    is_banned_user, ban_reason, ban_until = is_user_banned(user_id)
    if not is_banned_user:
        await send_main(message)
        return
    if message.text == "🔄 Обновить":
        subscription_cache.pop(f"{user_id}_subs", None)
        subscription_cache.pop(f"{user_id}_subs_time", None)
        await send_main(message)
        return
    if message.text == "👨‍⚖️ АППЕЛЯЦИЯ":
        await state.update_data(is_appeal=True)
        await message.answer("📝 НАПИШИТЕ ТЕКСТ ВАШЕЙ АППЕЛЯЦИИ\n\nОпишите причину, по которой вы считаете бан несправедливым.\nАдминистратор рассмотрит ваше обращение.",
            reply_markup=get_cancel_kb())
        await state.set_state(SupportMsg.waiting)
        return
    if message.text == "❓ СВЯЗАТЬСЯ С АДМИНОМ":
        await state.update_data(is_appeal=False)
        await message.answer("📝 НАПИШИТЕ ВАШЕ СООБЩЕНИЕ ДЛЯ АДМИНИСТРАТОРА\n\nМы свяжемся с вами в этом чате.",
            reply_markup=get_cancel_kb())
        await state.set_state(SupportMsg.waiting)
        return

@dp.message(F.text.in_([
    "📸 Смотреть фото", "📸 Watch photo",
    "🎥 Смотреть видео", "🎥 Watch video",
    "👑 VIP контент", "👑 VIP content",
    "👤 Профиль", "👤 Profile",
    "❓ Поддержка", "❓ Support",
    "💰 Заработать", "💰 Earn",
    "🎁 Бонус",
    "🛒 МАГАЗИН", "🛒 SHOP"
]))
async def handle_main_buttons(message: types.Message, state: FSMContext):
    user_id = message.from_user.id
    if is_banned(user_id):
        await message.answer("❌ ВЫ ЗАБАНЕНЫ!")
        return
    if not is_user_activated(user_id):
        await message.answer("🔒 ДОСТУП ЗАКРЫТ!\n\nДля использования бота необходима активация.\nИспользуйте секретную ссылку от администратора.", reply_markup=get_neutral_kb())
        return
    text = message.text
    
    if text in ["❌ Отмена"]:
        await state.clear()
        if not await check_subscription_and_handle(message):
            return
        await send_main(message)
        return
    
    if text == "🎁 Бонус":
        if not await check_subscription_and_handle(message):
            return
        await claim_daily_bonus(message)
        return
    
    if text in ["🛒 МАГАЗИН", "🛒 SHOP"]:
        if not await check_subscription_and_handle(message):
            return
        shop_media = get_setting('photo_buy') or get_setting('video_buy')
        shop_text = "🛒 ДОБРО ПОЖАЛОВАТЬ В МАГАЗИН!\n\nВыберите товар:"
        if shop_media and os.path.exists(shop_media):
            if shop_media.endswith('.mp4'):
                await message.answer_video(FSInputFile(shop_media), caption=shop_text, reply_markup=get_shop_kb())
            else:
                await message.answer_photo(FSInputFile(shop_media), caption=shop_text, reply_markup=get_shop_kb())
        else:
            await message.answer(shop_text, reply_markup=get_shop_kb())
        return
    
    if not await check_subscription_and_handle(message):
        return
    
    if text in ["📸 Смотреть фото", "📸 Watch photo"]:
        if get_diamonds(user_id) < 1:
            return await message.answer("❌ Нужно 1💎")
        content = get_unique_photo_content(user_id)
        if not content or not content[0] or not content[0][0]:
            await message.answer("❌ Нет новых фото. Возвращайтесь позже!")
            return
        content_id, path = content[0]
        if not os.path.exists(path):
            return await message.answer("❌ Файл не найден")
        update_diamonds(user_id, -1)
        mark_content_viewed(user_id, content_id, 'photo')
        msg = await message.answer_photo(FSInputFile(path), caption=f"🖼️ -1💎 | 💎 {get_diamonds(user_id)}", protect_content=True)
        asyncio.create_task(delete_after_delay(message.chat.id, msg.message_id, 900))
    
    elif text in ["🎥 Смотреть видео", "🎥 Watch video"]:
        if get_diamonds(user_id) < 2:
            return await message.answer("❌ Нужно 2💎")
        content = get_random_unwatched_content(user_id, 'video', is_vip=False)
        if not content:
            await message.answer("❌ Нет новых видео. Возвращайтесь позже!")
            return
        content_id, path = content[0]
        if not os.path.exists(path):
            return await message.answer("❌ Файл не найден")
        update_diamonds(user_id, -2)
        mark_content_viewed(user_id, content_id, 'video')
        next_video_kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="▶️ СЛЕДУЮЩЕЕ ВИДЕО (-2💎)", callback_data="next_video")]
        ])
        msg = await message.answer_video(FSInputFile(path), caption=f"🎬 -2💎 | 💎 {get_diamonds(user_id)}", protect_content=True, reply_markup=next_video_kb)
        asyncio.create_task(delete_after_delay(message.chat.id, msg.message_id, 900))
    
    elif text in ["👑 VIP контент", "👑 VIP content"]:
        if not is_premium(user_id):
            price = get_setting('premium_price', as_int=True, force_refresh=True) or 125
            stars_price = get_stars_price('premium_price') or 125
            crypto_price = get_crypto_price('premium_price')
            discount_percent = get_active_discount()
            if discount_percent > 0:
                discounted_price = int(price * (100 - discount_percent) / 100)
                discounted_stars = int(stars_price * (100 - discount_percent) / 100)
                discounted_crypto = crypto_price * (100 - discount_percent) / 100
                discount_text = f"\n🎁 СКИДКА {discount_percent}%!"
            else:
                discounted_price = price
                discounted_stars = stars_price
                discounted_crypto = crypto_price
                discount_text = ""
            
            text_msg = (
                f"👑 <b>ДОСТУП К VIP КОНТЕНТУ ЗАКРЫТ!</b> 👑\n\n"
                f"⭐ <b>PREMIUM ПОДПИСКА</b>\n\n"
                f"<blockquote>🔥 <b>ОФОРМИ PREMIUM И ПОЛУЧИ:</b> 🔥\n\n"
                f"├─ 🎬 ДОСТУП К VIP-КОНТЕНТУ В БОТЕ\n"
                f"├─ 📹 {MAX_VIP_VIDEOS_PER_DAY} VIP ВИДЕО КАЖДЫЙ ДЕНЬ\n"
                f"├─ 💎 ЕЖЕДНЕВНЫЙ БОНУС {DAILY_BONUS_AMOUNT}💎 (каждые {VIP_BONUS_HOURS} ч)\n"
                f"├─ 🛡 ПРИОРИТЕТНАЯ ПОДДЕРЖКА\n"
                f"└─ 👑 <b>БЕСПЛАТНЫЙ ДОСТУП К КАТЕГОРИИ «ОБЩИЙ ПАК»!</b>\n\n"
                f"💎 <b>ЦЕНА: {discounted_price} {CURRENCY_SYMBOL}</b>{discount_text}\n"
                f"⭐ ИЛИ <b>{discounted_stars} ЗВЕЗД Telegram</b>\n"
                f"🪙 ИЛИ <b>{discounted_crypto:.2f} USDT</b></blockquote>\n\n"
                f"👇 <b>КУПИТЬ PREMIUM:</b>"
            )
            stars_msg = f"Здравствуйте 👋\n\nЯ хочу купить Premium подписку за {discounted_stars} 🌟"
            stars_text_encoded = urllib.parse.quote(stars_msg)
            buttons = [
                [InlineKeyboardButton(text="💰 ОПЛАТИТЬ СБП", callback_data="prem_sbp")],
                [InlineKeyboardButton(text="⭐ КУПИТЬ ЗА ЗВЕЗДЫ", url=f"https://t.me/{STARS_CONTACT}?text={stars_text_encoded}")],
                [InlineKeyboardButton(text="🪙 КРИПТОВАЛЮТОЙ", callback_data="pay_premium_crypto")],
                [InlineKeyboardButton(text="🔙 НАЗАД В ГЛАВНОЕ МЕНЮ", callback_data="back_to_main")]
            ]
            kb = InlineKeyboardMarkup(inline_keyboard=buttons)
            await message.answer(text_msg, reply_markup=kb)
            return
        vip_media = get_setting('photo_vip') or get_setting('video_vip')
        if vip_media and os.path.exists(vip_media):
            if vip_media.endswith('.mp4'):
                msg = await message.answer_video(FSInputFile(vip_media), protect_content=True)
            else:
                msg = await message.answer_photo(FSInputFile(vip_media), protect_content=True)
            asyncio.create_task(delete_after_delay(message.chat.id, msg.message_id, 900))
        watched_today = get_vip_watch_count(user_id)
        if watched_today >= MAX_VIP_VIDEOS_PER_DAY:
            return await message.answer(f"❌ Вы уже посмотрели {MAX_VIP_VIDEOS_PER_DAY} VIP видео сегодня! Лимит на сегодня исчерпан.")
        videos = get_unwatched_vip_content(user_id)
        if not videos:
            await message.answer("❌ Нет новых VIP видео. Возвращайтесь позже!")
            return
        vid, path = videos[0]
        if not os.path.exists(path):
            return await message.answer("❌ Файл не найден")
        mark_content_viewed(user_id, vid, 'video')
        msg = await message.answer_video(FSInputFile(path), caption=f"👑 VIP ВИДЕО ({watched_today + 1}/{MAX_VIP_VIDEOS_PER_DAY})", protect_content=True)
        asyncio.create_task(delete_after_delay(message.chat.id, msg.message_id, 900))
    
    elif text in ["👤 Профиль", "👤 Profile"]:
        await send_profile_to_user(user_id, message.chat.id)
    
    elif text in ["💰 Заработать", "💰 Earn"]:
        earn_text = "💰 ВЫБЕРИТЕ СПОСОБ ЗАРАБОТКА:\n\n🎬 ЗАДАНИЕ TIKTOK - 20💎\n🎬 ЗАДАНИЕ ВИДЕО - 50-500💎\n🤖 ТОКЕН BOTFATHER - 3💎 за токен (2 раза в 3 дня)"
        await message.answer(earn_text, reply_markup=get_earn_kb())

@dp.callback_query(F.data == "check_sub")
async def check_sub_callback(callback: types.CallbackQuery):
    await check_subscription_callback_handler(callback)

@dp.callback_query(F.data == "next_video")
async def next_video_callback(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    
    if not await check_subscription_callback(callback):
        return
    
    await callback.answer("🎬 Загружаю следующее видео...")
    if get_diamonds(user_id) < 2:
        await callback.message.answer("❌ Нужно 2💎 для просмотра следующего видео!")
        return
    content = get_random_unwatched_content(user_id, 'video', is_vip=False)
    if not content:
        await callback.message.answer("❌ Нет новых видео. Возвращайтесь позже!")
        return
    content_id, path = content[0]
    if not os.path.exists(path):
        await callback.message.answer("❌ Файл не найден")
        return
    update_diamonds(user_id, -2)
    mark_content_viewed(user_id, content_id, 'video')
    next_video_kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="▶️ СЛЕДУЮЩЕЕ ВИДЕО (-2💎)", callback_data="next_video")]
    ])
    await callback.message.answer_video(FSInputFile(path), caption=f"🎬 -2💎 | 💎 {get_diamonds(user_id)}", protect_content=True, reply_markup=next_video_kb)

@dp.callback_query(F.data == "back_to_main_from_shop")
async def back_to_main_from_shop(callback: types.CallbackQuery):
    await callback.answer()
    user_id = callback.from_user.id
    chat_id = callback.message.chat.id
    if is_banned(user_id):
        await callback.bot.send_message(chat_id, "❌ ВЫ ЗАБАНЕНЫ!")
        await callback.message.delete()
        return
    try:
        await callback.message.delete()
    except:
        pass
    await send_main_to_user(user_id, chat_id)

@dp.callback_query(F.data == "back_to_main_from_earn")
async def back_to_main_from_earn(callback: types.CallbackQuery):
    await callback.answer()
    user_id = callback.from_user.id
    chat_id = callback.message.chat.id
    try:
        await callback.message.delete()
    except:
        pass
    await send_main_to_user(user_id, chat_id)

@dp.callback_query(F.data == "back_to_main")
async def back_to_main(callback: types.CallbackQuery):
    await callback.answer()
    user_id = callback.from_user.id
    chat_id = callback.message.chat.id
    try:
        await callback.message.delete()
    except:
        pass
    await send_main_to_user(user_id, chat_id)

@dp.callback_query(F.data == "back_to_profile")
async def back_to_profile(callback: types.CallbackQuery):
    await callback.answer()
    user_id = callback.from_user.id
    chat_id = callback.message.chat.id
    await send_profile_to_user(user_id, chat_id)

@dp.callback_query(F.data == "back_to_categories")
async def back_to_categories(callback: types.CallbackQuery):
    await callback.answer()
    await callback.message.edit_text("📂 ВЫБЕРИТЕ КАТЕГОРИЮ:", reply_markup=get_categories_inline_keyboard())

@dp.callback_query(F.data == "back_to_shop")
async def back_to_shop(callback: types.CallbackQuery):
    await callback.answer()
    shop_media = get_setting('photo_buy') or get_setting('video_buy')
    shop_text = "🛒 ДОБРО ПОЖАЛОВАТЬ В МАГАЗИН!\n\nВыберите товар:"
    if shop_media and os.path.exists(shop_media):
        if shop_media.endswith('.mp4'):
            await callback.message.edit_media(InputMediaVideo(media=FSInputFile(shop_media), caption=shop_text), reply_markup=get_shop_kb())
        else:
            await callback.message.edit_media(InputMediaPhoto(media=FSInputFile(shop_media), caption=shop_text), reply_markup=get_shop_kb())
    else:
        await callback.message.edit_text(shop_text, reply_markup=get_shop_kb())

@dp.callback_query(F.data == "back_to_admin")
async def back_to_admin(callback: types.CallbackQuery):
    await callback.answer()
    user_id = callback.from_user.id
    if not is_admin(user_id):
        await callback.message.delete()
        await send_main_to_user(user_id, callback.message.chat.id)
        return
    try:
        await callback.message.delete()
    except:
        pass
    await callback.bot.send_message(callback.message.chat.id, "👑 АДМИН ПАНЕЛЬ", reply_markup=get_admin_kb())

@dp.callback_query(F.data == "profile_faq")
async def profile_faq_callback(callback: types.CallbackQuery):
    await callback.answer()
    faq_text = (
        "<b>❓ FAQ - ЧАСТО ЗАДАВАЕМЫЕ ВОПРОСЫ</b>\n\n"
        "<blockquote><b>1️⃣ Как пополнить баланс?</b>\n"
        "   → Перейдите в раздел «🛒 МАГАЗИН» и выберите нужный товар.\n\n"
        "<b>2️⃣ Как получить бесплатные алмазы?</b>\n"
        "   → Выполняйте задания в разделе «💰 Заработать».\n\n"
        "<b>3️⃣ Что дает Premium подписка?</b>\n"
        "   → Доступ к VIP-контенту, увеличенный бонус, приоритетная поддержка.\n\n"
        "<b>4️⃣ Как активировать промокод?</b>\n"
        "   → В профиле нажмите «🎁 ПРОМОКОД» и введите код.\n\n"
        "<b>5️⃣ Бот не работает / не отвечает</b>\n"
        "   → Напишите в поддержку.\n\n"
        "📌 По всем вопросам обращайтесь в поддержку</blockquote>"
    )
    back_kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔙 НАЗАД В ПРОФИЛЬ", callback_data="back_to_profile")]
    ])
    await callback.message.edit_text(faq_text, reply_markup=back_kb)

@dp.callback_query(F.data == "profile_about")
async def profile_about_callback(callback: types.CallbackQuery):
    await callback.answer()
    about_text = (
        "<b>ℹ️ О НАС</b>\n\n"
        "<blockquote>Добро пожаловать в Dark Angel Project! Мы предоставляем эксклюзивный контент и заботимся о безопасности наших пользователей. "
        "Наш бот имеет защиту от модерации Telegram, что позволяет нам работать стабильно и безопасно. "
        "Мы не храним логи и не передаем данные третьим лицам. Все платежи защищены. "
        "Спасибо, что вы с нами!</blockquote>"
    )
    back_kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔙 НАЗАД В ПРОФИЛЬ", callback_data="back_to_profile")]
    ])
    await callback.message.edit_text(about_text, reply_markup=back_kb)

@dp.callback_query(F.data == "profile_settings")
async def profile_settings_callback(callback: types.CallbackQuery):
    await callback.answer()
    settings_kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🌐 СМЕНИТЬ ЯЗЫК", callback_data="settings_lang")],
        [InlineKeyboardButton(text="🔙 НАЗАД В ПРОФИЛЬ", callback_data="back_to_profile")]
    ])
    await callback.message.edit_text("⚙️ НАСТРОЙКИ\n\nВыберите действие:", reply_markup=settings_kb)

@dp.callback_query(F.data == "settings_lang")
async def settings_lang_callback(callback: types.CallbackQuery):
    await callback.answer()
    lang_buttons = [
        [InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang_ru")],
        [InlineKeyboardButton(text="🇬🇧 English", callback_data="lang_en")],
        [InlineKeyboardButton(text="🔙 НАЗАД", callback_data="profile_settings")]
    ]
    lang_kb = InlineKeyboardMarkup(inline_keyboard=lang_buttons)
    await callback.message.edit_text("🌐 ВЫБЕРИТЕ ЯЗЫК / CHOOSE LANGUAGE:", reply_markup=lang_kb)

@dp.callback_query(F.data == "profile_support")
async def profile_support_callback(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📨 ОБЫЧНОЕ СООБЩЕНИЕ", callback_data="support_normal")],
        [InlineKeyboardButton(text="👨‍⚖️ АППЕЛЯЦИЯ (ОБЖАЛОВАНИЕ БАНА)", callback_data="support_appeal")],
        [InlineKeyboardButton(text="🔙 НАЗАД В ПРОФИЛЬ", callback_data="back_to_profile")]
    ])
    await callback.message.edit_text("📨 ВЫБЕРИТЕ ТИП ОБРАЩЕНИЯ:", reply_markup=kb)

@dp.callback_query(F.data == "profile_promo")
async def profile_promo_callback(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    await callback.message.answer("🎁 ВВЕДИТЕ ПРОМОКОД:", reply_markup=get_cancel_kb())
    await state.set_state(ActivatePromo.waiting)

@dp.callback_query(F.data == "profile_rules")
async def profile_rules_callback(callback: types.CallbackQuery):
    await callback.answer()
    
    rules_text = (
        "<b>📜 ПРАВИЛА ПРОЕКТА DARK ANGEL</b>\n\n"
        "<blockquote><b>🔞 ОСНОВНЫЕ ПРАВИЛА:</b>\n\n"
        "1️⃣ Запрещено оскорблять администрацию и других пользователей.\n"
        "2️⃣ Запрещён флуд в поддержку — повторные сообщения без ответа администратора блокируются.\n"
        "3️⃣ Запрещено отправлять рандомные задания TikTok — только чёткие скриншоты.\n"
        "4️⃣ Запрещено использовать токены BotFather повторно или чужие.\n"
        "5️⃣ Запрещено делиться контентом из бота с третьими лицами.\n"
        "6️⃣ Запрещены провокации, спам, реклама.\n"
        "7️⃣ Запрещено выдавать себя за администратора.\n\n"
        "<b>⏰ ПРОВЕРКА ЗАДАНИЙ:</b>\n"
        "└ TikTok, токены и другие задания проверяются строго с 08:00 до 00:00 по МСК.\n"
        "└ Вне этого времени заявки принимаются, но проверяются на следующий день.\n\n"
        "<b>🚫 ЗАПРЕЩЕНО В ПОДДЕРЖКУ:</b>\n"
        "├─ Флудить (писать более 3 сообщений подряд без ответа)\n"
        "├─ Отправлять задания TikTok чаще 5 раз в сутки\n"
        "├─ Присылать скриншоты без указания ID\n"
        "└─ Писать капсом и использовать нецензурную лексику\n\n"
        "<b>⚠️ НАРУШЕНИЯ КАРАЮТСЯ:</b>\n"
        "├─ Предупреждение\n"
        "├─ Временный бан (от 1 до 30 дней)\n"
        "└─ Вечный бан (без права апелляции при грубых нарушениях)</blockquote>\n\n"
        "👑 <b>СПАСИБО, ЧТО ВЫ С НАМИ!</b>"
    )
    
    back_kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔙 НАЗАД В ПРОФИЛЬ", callback_data="back_to_profile")]
    ])
    
    await callback.message.edit_text(rules_text, reply_markup=back_kb)

@dp.callback_query(F.data == "shop_diamonds")
async def shop_diamonds(callback: types.CallbackQuery):
    await callback.answer()
    discount_percent = get_active_discount()
    discount_text = f"\n🎁 СКИДКА {discount_percent}%!" if discount_percent > 0 else ""
    buttons = []
    for diam in [10, 20, 30, 40, 50, 100]:
        price = get_setting(f'price_{diam}', as_int=True, force_refresh=True)
        if price is None:
            price = 25 if diam == 10 else 35 if diam == 20 else 50 if diam == 30 else 80 if diam == 40 else 90 if diam == 50 else 125
        stars_price = get_stars_price(f'price_{diam}')
        crypto_price = get_crypto_price(f'price_{diam}')
        if discount_percent > 0:
            discounted_price = int(price * (100 - discount_percent) / 100)
            discounted_stars = int(stars_price * (100 - discount_percent) / 100)
            discounted_crypto = crypto_price * (100 - discount_percent) / 100
            btn_text = f"{diam}💎 - {discounted_price}{CURRENCY_SYMBOL} 🔥 | {discounted_stars}{STARS_SYMBOL} | {discounted_crypto:.2f}🪙"
        else:
            btn_text = f"{diam}💎 - {price}{CURRENCY_SYMBOL} | {stars_price}{STARS_SYMBOL} | {crypto_price:.2f}🪙"
        buttons.append([InlineKeyboardButton(text=btn_text, callback_data=f"select_diamonds_{diam}")])
    buttons.append([InlineKeyboardButton(text="🔙 НАЗАД В МАГАЗИН", callback_data="back_to_shop")])
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    buy_media = get_setting('photo_buy') or get_setting('video_buy')
    caption = f"💰 ВЫБЕРИТЕ КОЛИЧЕСТВО АЛМАЗОВ:{discount_text}"
    if buy_media and os.path.exists(buy_media):
        if buy_media.endswith('.mp4'):
            await callback.message.edit_media(InputMediaVideo(media=FSInputFile(buy_media), caption=caption), reply_markup=kb)
        else:
            await callback.message.edit_media(InputMediaPhoto(media=FSInputFile(buy_media), caption=caption), reply_markup=kb)
    else:
        await callback.message.edit_text(caption, reply_markup=kb)

@dp.callback_query(F.data == "shop_premium")
async def shop_premium(callback: types.CallbackQuery):
    await callback.answer()
    price = get_setting('premium_price', as_int=True, force_refresh=True) or 125
    stars_price = get_stars_price('premium_price') or 125
    crypto_price = get_crypto_price('premium_price')
    discount_percent = get_active_discount()
    if discount_percent > 0:
        discounted_price = int(price * (100 - discount_percent) / 100)
        discounted_stars = int(stars_price * (100 - discount_percent) / 100)
        discounted_crypto = crypto_price * (100 - discount_percent) / 100
        discount_text = f"\n🎁 СКИДКА {discount_percent}%!"
    else:
        discounted_price = price
        discounted_stars = stars_price
        discounted_crypto = crypto_price
        discount_text = ""
    
    text_msg = (
        f"🔞 <b>ВНИМАНИЕ! ПОДПИСКА 18+</b> 🔞\n\n"
        f"⭐ <b>PREMIUM ПОДПИСКА</b>\n\n"
        f"<blockquote>🔥 <b>ОФОРМИ PREMIUM И ПОЛУЧИ:</b> 🔥\n\n"
        f"├─ 🎬 ДОСТУП К VIP-КОНТЕНТУ В БОТЕ\n"
        f"├─ 📹 {MAX_VIP_VIDEOS_PER_DAY} VIP ВИДЕО КАЖДЫЙ ДЕНЬ\n"
        f"├─ 💎 ЕЖЕДНЕВНЫЙ БОНУС {DAILY_BONUS_AMOUNT}💎 (каждые {VIP_BONUS_HOURS} ч)\n"
        f"├─ 🛡 ПРИОРИТЕТНАЯ ПОДДЕРЖКА\n"
        f"└─ 👑 <b>БЕСПЛАТНЫЙ ДОСТУП К КАТЕГОРИИ «ОБЩИЙ ПАК»!</b>\n\n"
        f"💎 <b>ЦЕНА: {discounted_price} {CURRENCY_SYMBOL}</b>{discount_text}\n"
        f"⭐ ИЛИ <b>{discounted_stars} ЗВЕЗД Telegram</b>\n"
        f"🪙 ИЛИ <b>{discounted_crypto:.2f} USDT</b></blockquote>\n\n"
        f"💳 <b>РЕКВИЗИТЫ ДЛЯ ОПЛАТЫ В РУБЛЯХ:</b>\n"
        f"<code>{get_card_number()}</code> | {get_card_holder()}"
    )
    stars_msg = f"Здравствуйте 👋\n\nЯ хочу купить Premium подписку за {discounted_stars} 🌟"
    stars_text_encoded = urllib.parse.quote(stars_msg)
    buttons = [
        [InlineKeyboardButton(text="💰 ОПЛАТИТЬ СБП", callback_data="prem_sbp")],
        [InlineKeyboardButton(text="⭐ КУПИТЬ ЗА ЗВЕЗДЫ", url=f"https://t.me/{STARS_CONTACT}?text={stars_text_encoded}")],
        [InlineKeyboardButton(text="🪙 КРИПТОВАЛЮТОЙ", callback_data="pay_premium_crypto")],
        [InlineKeyboardButton(text="🔙 НАЗАД В МАГАЗИН", callback_data="back_to_shop")]
    ]
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    await callback.message.edit_text(text_msg, reply_markup=kb)

@dp.callback_query(F.data == "shop_channel")
async def shop_channel(callback: types.CallbackQuery):
    await callback.answer()
    price = get_setting('private_channel_price', as_int=True) or 175
    stars_price = get_stars_price('channel_price') or 200
    crypto_price = get_crypto_price('channel_price')
    discount_percent = get_active_discount()
    if discount_percent > 0:
        discounted_price = int(price * (100 - discount_percent) / 100)
        discounted_stars = int(stars_price * (100 - discount_percent) / 100)
        discounted_crypto = crypto_price * (100 - discount_percent) / 100
        discount_text = f"\n🎁 СКИДКА {discount_percent}%!"
    else:
        discounted_price = price
        discounted_stars = stars_price
        discounted_crypto = crypto_price
        discount_text = ""
    
    text_msg = (
        f"🔞 <b>ВНИМАНИЕ! КОНТЕНТ 18+</b> 🔞\n\n"
        f"<b>🔒 ПРИВАТНЫЙ TELEGRAM КАНАЛ</b>\n\n"
        f"<blockquote>🔥 <b>БОЛЕЕ 50 ГБ ЭКСКЛЮЗИВНОГО КОНТЕНТА!</b> 🔥\n\n"
        f"📀 <b>В КАНАЛЕ ВАС ЖДЁТ:</b>\n"
        f"├─ 🎬 БОЛЕЕ 1000 ВИДЕО\n"
        f"├─ 📸 БОЛЕЕ 5000 ФОТО\n"
        f"├─ 🔞 ЕЖЕДНЕВНЫЕ ОБНОВЛЕНИЯ\n"
        f"├─ ⚡ НОВИНКИ СРАЗУ ПОСЛЕ ВЫХОДА\n"
        f"└─ 🚫 ПОЛНОЕ ОТСУТСТВИЕ РЕКЛАМЫ\n\n"
        f"💎 <b>ДОСТУП НА {SUBSCRIPTION_DAYS} ДНЕЙ</b></blockquote>\n\n"
        f"💰 <b>ЦЕНА: {discounted_price} {CURRENCY_SYMBOL}</b>{discount_text}\n"
        f"⭐ ИЛИ <b>{discounted_stars} ЗВЕЗД Telegram</b>\n"
        f"🪙 ИЛИ <b>{discounted_crypto:.2f} USDT</b>\n\n"
        f"💳 <b>РЕКВИЗИТЫ ДЛЯ ОПЛАТЫ В РУБЛЯХ:</b>\n"
        f"<code>{get_card_number()}</code> | {get_card_holder()}"
    )
    stars_msg = f"Здравствуйте 👋\n\nЯ хочу купить доступ в приватный канал за {discounted_stars} 🌟"
    stars_text_encoded = urllib.parse.quote(stars_msg)
    buttons = [
        [InlineKeyboardButton(text="💰 ОПЛАТИТЬ СБП", callback_data="channel_sbp")],
        [InlineKeyboardButton(text="⭐ КУПИТЬ ЗА ЗВЕЗДЫ", url=f"https://t.me/{STARS_CONTACT}?text={stars_text_encoded}")],
        [InlineKeyboardButton(text="🪙 КРИПТОВАЛЮТОЙ", callback_data="pay_channel_crypto")],
        [InlineKeyboardButton(text="🔙 НАЗАД В МАГАЗИН", callback_data="back_to_shop")]
    ]
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    await callback.message.edit_text(text_msg, reply_markup=kb)

@dp.callback_query(F.data == "shop_categories")
async def shop_categories(callback: types.CallbackQuery):
    await callback.answer()
    await callback.message.edit_text("📂 ВЫБЕРИТЕ КАТЕГОРИЮ:", reply_markup=get_categories_inline_keyboard())

@dp.callback_query(F.data.startswith("select_category_"))
async def select_category(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    category_id = callback.data.split("_")[2]
    category_name = CATEGORIES[category_id]["name"]
    video_count = get_category_videos_count(category_id)
    text = (f"{CATEGORIES[category_id]['emoji']} {category_name}\n\n📹 Всего видео: {video_count}\n\n💰 ЦЕНА: {get_category_price(category_id, 'rub')}{CURRENCY_SYMBOL}\n⭐ ИЛИ {get_category_price(category_id, 'stars')}{STARS_SYMBOL}\n🪙 ИЛИ {get_category_price(category_id, 'usdt'):.2f} USDT\n\n")
    if is_premium(user_id) and category_id == "general":
        already_got = has_user_got_category_free(user_id, category_id)
        if not already_got:
            text += "👑 У ВАС ЕСТЬ PREMIUM!\n👇 Можете получить эту категорию БЕСПЛАТНО (один раз):"
            buttons = [
                [InlineKeyboardButton(text="🎁 ПОЛУЧИТЬ БЕСПЛАТНО", callback_data=f"vip_free_category_{category_id}")],
                [InlineKeyboardButton(text="💰 КУПИТЬ (если хотите поддержать)", callback_data=f"buy_category_{category_id}")],
                [InlineKeyboardButton(text="❌ ОТМЕНА", callback_data="cancel_payment", style="danger")]
            ]
        else:
            text += "✅ Вы уже получили эту категорию бесплатно по Premium!\n\nВидео уже у вас в чате."
            buttons = [[InlineKeyboardButton(text="🔙 НАЗАД К КАТЕГОРИЯМ", callback_data="back_to_categories")]]
    else:
        text += "👇 ВЫБЕРИТЕ СПОСОБ ОПЛАТЫ:"
        buttons = get_category_payment_keyboard(category_id).inline_keyboard
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    await callback.message.edit_text(text, reply_markup=kb)

@dp.callback_query(F.data.startswith("buy_category_"))
async def buy_category(callback: types.CallbackQuery):
    category_id = callback.data.split("_")[2]
    await callback.message.edit_reply_markup(reply_markup=get_category_payment_keyboard(category_id))

@dp.callback_query(F.data.startswith("vip_free_category_"))
async def vip_free_category(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    category_id = callback.data.split("_")[3]
    if not is_premium(user_id):
        await callback.answer("❌ У ВАС НЕТ PREMIUM ПОДПИСКИ!", show_alert=True)
        return
    if category_id != "general":
        await callback.answer("❌ БЕСПЛАТНО ДОСТУПНА ТОЛЬКО КАТЕГОРИЯ «ОБЩИЙ ПАК»!", show_alert=True)
        return
    if has_user_got_category_free(user_id, category_id):
        await callback.answer("❌ ВЫ УЖЕ ПОЛУЧАЛИ ЭТУ КАТЕГОРИЮ БЕСПЛАТНО!", show_alert=True)
        return
    await callback.answer("🎁 ОТПРАВЛЯЮ ВИДЕО...")
    mark_category_granted(user_id, category_id)
    await send_category_content(user_id, category_id, is_vip_free=True)

@dp.callback_query(F.data.startswith("select_diamonds_"))
async def select_diamonds(callback: types.CallbackQuery):
    diam = int(callback.data.split("_")[2])
    price = get_setting(f'price_{diam}', as_int=True, force_refresh=True)
    stars_price = get_stars_price(f'price_{diam}')
    crypto_price = get_crypto_price(f'price_{diam}')
    discount_percent = get_active_discount()
    if discount_percent > 0:
        discounted_price = int(price * (100 - discount_percent) / 100)
        discounted_stars = int(stars_price * (100 - discount_percent) / 100)
        discounted_crypto = crypto_price * (100 - discount_percent) / 100
        discount_text = f"\n🎁 СКИДКА {discount_percent}%!"
    else:
        discounted_price = price
        discounted_stars = stars_price
        discounted_crypto = crypto_price
        discount_text = ""
    stars_msg = f"Здравствуйте 👋\n\nЯ хочу купить {diam}💎 алмазов за {discounted_stars} 🌟"
    stars_text_encoded = urllib.parse.quote(stars_msg)
    text = (f"🔞 ВЫБЕРИТЕ СПОСОБ ОПЛАТЫ 🔞\n\n💎 АЛМАЗЫ: {diam} шт\n💰 ЦЕНА: {discounted_price} ₽{discount_text}\n⭐ ИЛИ {discounted_stars} ЗВЕЗД\n🪙 ИЛИ {discounted_crypto:.2f} USDT (КРИПТОВАЛЮТА)\n\n👇 ВЫБЕРИТЕ ВАРИАНТ:")
    buttons = [
        [InlineKeyboardButton(text="💰 ОПЛАТИТЬ СБП", callback_data=f"sbp_{diam}", style="primary")],
        [InlineKeyboardButton(text="⭐ КУПИТЬ ЗА ЗВЕЗДЫ", url=f"https://t.me/{STARS_CONTACT}?text={stars_text_encoded}", style="primary")],
        [InlineKeyboardButton(text="🪙 КРИПТОВАЛЮТОЙ", callback_data=f"crypto_{diam}", style="primary")],
        [InlineKeyboardButton(text="❌ ОТМЕНА", callback_data="cancel_payment", style="danger")]
    ]
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    await callback.answer()
    await callback.message.answer(text, reply_markup=kb)

@dp.callback_query(F.data.startswith("sbp_"))
async def sbp_pay(callback: types.CallbackQuery):
    diam = int(callback.data.split("_")[1])
    price = get_setting(f'price_{diam}', as_int=True, force_refresh=True)
    discount_percent = get_active_discount()
    if discount_percent > 0:
        discounted_price = int(price * (100 - discount_percent) / 100)
        discount_text = f"\n🎁 СКИДКА {discount_percent}%!"
    else:
        discounted_price = price
        discount_text = ""
    text = (f"🔞 ОПЛАТА ЧЕРЕЗ СБП 🔞\n\n💎 АЛМАЗЫ: {diam} шт\n💰 СУММА: {discounted_price} ₽{discount_text}\n\n🏦 РЕКВИЗИТЫ:\nСБЕРБАНК\nПОЛУЧАТЕЛЬ: {get_card_holder()}\nНОМЕР КАРТЫ: {get_card_number()}\n\n⚠️ В КОММЕНТАРИИ УКАЖИТЕ ID: {callback.from_user.id}\n✅ ПОСЛЕ ОПЛАТЫ НАЖМИТЕ КНОПКУ НИЖЕ")
    buttons = [[InlineKeyboardButton(text="✅ Я ОПЛАТИЛ", callback_data=f"pay_sbp_{diam}", style="success")]]
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    await callback.message.answer(text, reply_markup=kb)

@dp.callback_query(F.data.startswith("crypto_"))
async def crypto_pay(callback: types.CallbackQuery):
    diam = int(callback.data.split("_")[1])
    crypto_price = get_crypto_price(f'price_{diam}')
    discount_percent = get_active_discount()
    if discount_percent > 0:
        discounted_crypto = crypto_price * (100 - discount_percent) / 100
    else:
        discounted_crypto = crypto_price
    invoice = create_crypto_invoice(discounted_crypto, "USDT", f"Покупка {diam} алмазов")
    if not invoice:
        await callback.answer("❌ ОШИБКА СОЗДАНИЯ СЧЕТА!", show_alert=True)
        return
    invoice_id = invoice['invoice_id']
    pay_url = invoice['pay_url']
    _pending_crypto_payments[callback.from_user.id] = {
        'invoice_id': invoice_id,
        'item_type': 'diamonds',
        'item_data': diam,
        'message_id': None
    }
    save_crypto_payment(callback.from_user.id, invoice_id, 'diamonds', diam, None)
    text = (f"🪙 ОПЛАТА КРИПТОВАЛЮТОЙ (USDT)\n\n💎 ТОВАР: {diam} алмазов\n💰 СУММА: {discounted_crypto:.2f} USDT\n\n🔗 ССЫЛКА ДЛЯ ОПЛАТЫ:\n{pay_url}\n\n🔄 ОПЛАТА ПРОВЕРЯЕТСЯ АВТОМАТИЧЕСКИ!")
    buttons = [[InlineKeyboardButton(text="🪙 ОПЛАТИТЬ", url=pay_url, style="primary")]]
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    msg = await callback.message.answer(text, reply_markup=kb)
    _pending_crypto_payments[callback.from_user.id]['message_id'] = msg.message_id

@dp.callback_query(F.data.startswith("pay_sbp_"))
async def pay_sbp_button(callback: types.CallbackQuery, state: FSMContext):
    diam = int(callback.data.split("_")[2])
    await state.update_data(diam=diam, payment_type='diamonds', payment_method='sbp')
    await callback.answer()
    await callback.message.answer("📸 ОТПРАВЬТЕ СКРИНШОТ ОПЛАТЫ:", reply_markup=get_cancel_kb())
    await state.set_state(PaymentPhoto.waiting)

@dp.callback_query(F.data == "prem_sbp")
async def prem_sbp_pay(callback: types.CallbackQuery):
    price = get_setting('premium_price', as_int=True) or 125
    discount_percent = get_active_discount()
    if discount_percent > 0:
        discounted_price = int(price * (100 - discount_percent) / 100)
        discount_text = f"\n🎁 СКИДКА {discount_percent}%!"
    else:
        discounted_price = price
        discount_text = ""
    text = (f"🔞 ОПЛАТА PREMIUM ЧЕРЕЗ СБП 🔞\n\n⭐ ПОДПИСКА НА {SUBSCRIPTION_DAYS} ДНЕЙ\n💰 СУММА: {discounted_price} ₽{discount_text}\n\n🏦 РЕКВИЗИТЫ:\nСБЕРБАНК\nПОЛУЧАТЕЛЬ: {get_card_holder()}\nНОМЕР КАРТЫ: {get_card_number()}\n\n⚠️ В КОММЕНТАРИИ УКАЖИТЕ: PREMIUM {callback.from_user.id}\n✅ ПОСЛЕ ОПЛАТЫ НАЖМИТЕ КНОПКУ НИЖЕ")
    buttons = [[InlineKeyboardButton(text="✅ Я ОПЛАТИЛ", callback_data="pay_premium_sbp_confirm", style="success")]]
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    await callback.message.answer(text, reply_markup=kb)

@dp.callback_query(F.data == "pay_premium_sbp_confirm")
async def pay_premium_sbp_confirm(callback: types.CallbackQuery, state: FSMContext):
    await state.update_data(payment_type='premium', payment_method='sbp')
    await callback.answer()
    await callback.message.answer("📸 ОТПРАВЬТЕ СКРИНШОТ ОПЛАТЫ:", reply_markup=get_cancel_kb())
    await state.set_state(PaymentPhoto.waiting)

@dp.callback_query(F.data == "channel_sbp")
async def channel_sbp_pay(callback: types.CallbackQuery):
    price = get_setting('private_channel_price', as_int=True) or 175
    discount_percent = get_active_discount()
    if discount_percent > 0:
        discounted_price = int(price * (100 - discount_percent) / 100)
        discount_text = f"\n🎁 СКИДКА {discount_percent}%!"
    else:
        discounted_price = price
        discount_text = ""
    text = (f"🔞 ОПЛАТА ПРИВАТНОГО КАНАЛА ЧЕРЕЗ СБП 🔞\n\n🔒 ДОСТУП НА {SUBSCRIPTION_DAYS} ДНЕЙ\n💰 СУММА: {discounted_price} ₽{discount_text}\n\n🏦 РЕКВИЗИТЫ:\nСБЕРБАНК\nПОЛУЧАТЕЛЬ: {get_card_holder()}\nНОМЕР КАРТЫ: {get_card_number()}\n\n⚠️ В КОММЕНТАРИИ УКАЖИТЕ: CHANNEL {callback.from_user.id}\n✅ ПОСЛЕ ОПЛАТЫ НАЖМИТЕ КНОПКУ НИЖЕ")
    buttons = [[InlineKeyboardButton(text="✅ Я ОПЛАТИЛ", callback_data="pay_channel_sbp_confirm", style="success")]]
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    await callback.message.answer(text, reply_markup=kb)

@dp.callback_query(F.data == "pay_channel_sbp_confirm")
async def pay_channel_sbp_confirm(callback: types.CallbackQuery, state: FSMContext):
    await state.update_data(payment_type='channel', payment_method='sbp')
    await callback.answer()
    await callback.message.answer("📸 ОТПРАВЬТЕ СКРИНШОТ ОПЛАТЫ:", reply_markup=get_cancel_kb())
    await state.set_state(PaymentPhoto.waiting)

@dp.callback_query(F.data == "pay_premium_crypto")
async def pay_premium_crypto(callback: types.CallbackQuery):
    crypto_price = get_crypto_price('premium_price')
    discount_percent = get_active_discount()
    if discount_percent > 0:
        discounted_crypto = crypto_price * (100 - discount_percent) / 100
    else:
        discounted_crypto = crypto_price
    invoice = create_crypto_invoice(discounted_crypto, "USDT", "Premium подписка")
    if not invoice:
        await callback.answer("❌ ОШИБКА СОЗДАНИЯ СЧЕТА!", show_alert=True)
        return
    invoice_id = invoice['invoice_id']
    pay_url = invoice['pay_url']
    _pending_crypto_payments[callback.from_user.id] = {
        'invoice_id': invoice_id,
        'item_type': 'premium',
        'item_data': None,
        'message_id': None
    }
    save_crypto_payment(callback.from_user.id, invoice_id, 'premium', None, None)
    text = (f"🪙 ОПЛАТА КРИПТОВАЛЮТОЙ (USDT)\n\n⭐ ТОВАР: Premium подписка\n💰 СУММА: {discounted_crypto:.2f} USDT\n\n🔗 ССЫЛКА ДЛЯ ОПЛАТЫ:\n{pay_url}\n\n🔄 ОПЛАТА ПРОВЕРЯЕТСЯ АВТОМАТИЧЕСКИ!")
    buttons = [[InlineKeyboardButton(text="🪙 ОПЛАТИТЬ", url=pay_url, style="primary")]]
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    msg = await callback.message.answer(text, reply_markup=kb)
    _pending_crypto_payments[callback.from_user.id]['message_id'] = msg.message_id

@dp.callback_query(F.data == "pay_channel_crypto")
async def pay_channel_crypto(callback: types.CallbackQuery):
    crypto_price = get_crypto_price('channel_price')
    discount_percent = get_active_discount()
    if discount_percent > 0:
        discounted_crypto = crypto_price * (100 - discount_percent) / 100
    else:
        discounted_crypto = crypto_price
    invoice = create_crypto_invoice(discounted_crypto, "USDT", "Доступ в приватный канал")
    if not invoice:
        await callback.answer("❌ ОШИБКА СОЗДАНИЯ СЧЕТА!", show_alert=True)
        return
    invoice_id = invoice['invoice_id']
    pay_url = invoice['pay_url']
    _pending_crypto_payments[callback.from_user.id] = {
        'invoice_id': invoice_id,
        'item_type': 'channel',
        'item_data': None,
        'message_id': None
    }
    save_crypto_payment(callback.from_user.id, invoice_id, 'channel', None, None)
    text = (f"🪙 ОПЛАТА КРИПТОВАЛЮТОЙ (USDT)\n\n🔒 ТОВАР: Доступ в приватный канал\n💰 СУММА: {discounted_crypto:.2f} USDT\n\n🔗 ССЫЛКА ДЛЯ ОПЛАТЫ:\n{pay_url}\n\n🔄 ОПЛАТА ПРОВЕРЯЕТСЯ АВТОМАТИЧЕСКИ!")
    buttons = [[InlineKeyboardButton(text="🪙 ОПЛАТИТЬ", url=pay_url, style="primary")]]
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    msg = await callback.message.answer(text, reply_markup=kb)
    _pending_crypto_payments[callback.from_user.id]['message_id'] = msg.message_id

@dp.callback_query(F.data.startswith("pay_category_sbp_"))
async def pay_category_sbp(callback: types.CallbackQuery, state: FSMContext):
    category_id = callback.data.split("_")[3]
    rub_price = get_category_price(category_id, "rub")
    text = (f"🔞 ОПЛАТА КАТЕГОРИИ ЧЕРЕЗ СБП 🔞\n\n📂 {CATEGORIES[category_id]['name']}\n💰 СУММА: {rub_price} ₽\n\n🏦 РЕКВИЗИТЫ:\nСБЕРБАНК\nПОЛУЧАТЕЛЬ: {get_card_holder()}\nНОМЕР КАРТЫ: {get_card_number()}\n\n⚠️ В КОММЕНТАРИИ УКАЖИТЕ: CATEGORY_{category_id}_{callback.from_user.id}\n✅ ПОСЛЕ ОПЛАТЫ НАЖМИТЕ КНОПКУ НИЖЕ")
    buttons = [[InlineKeyboardButton(text="✅ Я ОПЛАТИЛ", callback_data=f"confirm_category_sbp_{category_id}", style="success")]]
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    await callback.message.answer(text, reply_markup=kb)

@dp.callback_query(F.data.startswith("confirm_category_sbp_"))
async def confirm_category_sbp(callback: types.CallbackQuery, state: FSMContext):
    category_id = callback.data.split("_")[3]
    await state.update_data(payment_type='category', payment_method='sbp', category_id=category_id)
    await callback.answer()
    await callback.message.answer("📸 ОТПРАВЬТЕ СКРИНШОТ ОПЛАТЫ:", reply_markup=get_cancel_kb())
    await state.set_state(PaymentPhoto.waiting)

@dp.callback_query(F.data.startswith("pay_category_crypto_"))
async def pay_category_crypto(callback: types.CallbackQuery):
    category_id = callback.data.split("_")[3]
    usdt_price = get_category_price(category_id, "usdt")
    invoice = create_crypto_invoice(usdt_price, "USDT", f"Категория: {CATEGORIES[category_id]['name']}")
    if not invoice:
        await callback.answer("❌ ОШИБКА СОЗДАНИЯ СЧЕТА!", show_alert=True)
        return
    invoice_id = invoice['invoice_id']
    pay_url = invoice['pay_url']
    _pending_crypto_payments[callback.from_user.id] = {
        'invoice_id': invoice_id,
        'item_type': 'category',
        'item_data': category_id,
        'message_id': None
    }
    save_crypto_payment(callback.from_user.id, invoice_id, 'category', category_id, None)
    text = (f"🪙 ОПЛАТА КРИПТОВАЛЮТОЙ (USDT)\n\n📂 ТОВАР: {CATEGORIES[category_id]['name']}\n💰 СУММА: {usdt_price:.2f} USDT\n\n🔗 ССЫЛКА ДЛЯ ОПЛАТЫ:\n{pay_url}\n\n🔄 ОПЛАТА ПРОВЕРЯЕТСЯ АВТОМАТИЧЕСКИ!")
    buttons = [[InlineKeyboardButton(text="🪙 ОПЛАТИТЬ", url=pay_url, style="primary")]]
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    msg = await callback.message.answer(text, reply_markup=kb)
    _pending_crypto_payments[callback.from_user.id]['message_id'] = msg.message_id

@dp.callback_query(F.data == "cancel_payment")
async def cancel_payment(callback: types.CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.answer("❌ ОПЛАТА ОТМЕНЕНА")
    user_id = callback.from_user.id
    chat_id = callback.message.chat.id
    if is_banned(user_id):
        await callback.message.delete()
        return
    try:
        await callback.message.delete()
    except:
        pass
    await send_main_to_user(user_id, chat_id)

@dp.message(StateFilter(PaymentPhoto.waiting), F.photo)
async def payment_photo(message: types.Message, state: FSMContext):
    data = await state.get_data()
    payment_type = data.get('payment_type', 'diamonds')
    payment_method = data.get('payment_method', 'card')
    diamonds = data.get('diam', 0)
    category_id = data.get('category_id', None)
    extra_data = None
    if payment_type == 'category' and category_id:
        extra_data = {'category_id': category_id}
    
    if payment_type == 'diamonds':
        price = get_setting(f'price_{diamonds}', as_int=True) or 0
        with db_pool.get_connection() as conn:
            c = conn.cursor()
            c.execute("INSERT INTO purchases (user_id, amount_rub, item_type, item_id) VALUES (?, ?, ?, ?)",
                      (message.from_user.id, price, 'diamonds', str(diamonds)))
    elif payment_type == 'category' and category_id:
        price = get_category_price(category_id, 'rub')
        with db_pool.get_connection() as conn:
            c = conn.cursor()
            c.execute("INSERT INTO purchases (user_id, amount_rub, item_type, item_id) VALUES (?, ?, ?, ?)",
                      (message.from_user.id, price, 'category', category_id))
    elif payment_type == 'premium':
        price = get_setting('premium_price', as_int=True) or 125
        with db_pool.get_connection() as conn:
            c = conn.cursor()
            c.execute("INSERT INTO purchases (user_id, amount_rub, item_type, item_id) VALUES (?, ?, ?, ?)",
                      (message.from_user.id, price, 'premium', str(SUBSCRIPTION_DAYS)))
    elif payment_type == 'channel':
        price = get_setting('private_channel_price', as_int=True) or 175
        with db_pool.get_connection() as conn:
            c = conn.cursor()
            c.execute("INSERT INTO purchases (user_id, amount_rub, item_type, item_id) VALUES (?, ?, ?, ?)",
                      (message.from_user.id, price, 'channel', 'access'))
    
    add_pending_payment(message.from_user.id, diamonds, message.photo[-1].file_id, payment_type, payment_method, extra_data)
    await message.answer("✅ ЗАПРОС ОТПРАВЛЕН! ОЖИДАЙТЕ ПОДТВЕРЖДЕНИЯ.", reply_markup=get_main_kb(message.from_user.id))
    
    payment_info = f"ТИП: {payment_type}"
    if payment_type == 'diamonds':
        payment_info += f"\n💎 АЛМАЗЫ: {diamonds}"
    elif payment_type == 'category' and category_id:
        payment_info += f"\n📂 КАТЕГОРИЯ: {CATEGORIES.get(category_id, {}).get('name', category_id)}"
    
    await notify_all_staff_including_owner(
        f"💰 НОВЫЙ ЗАПРОС НА ОПЛАТУ!\n"
        f"👤 ID: {message.from_user.id}\n"
        f"{payment_info}\n"
        f"💳 МЕТОД: {payment_method}\n"
        f"📸 ДЛЯ ПРОВЕРКИ ЗАЙДИТЕ В АДМИН-ПАНЕЛЬ -> ЗАПРОСЫ НА ОПЛАТУ"
    )
    
    await state.clear()

@dp.message(StateFilter(PaymentPhoto.waiting))
async def payment_not_photo(message: types.Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await send_main(message)
    else:
        await message.answer("📸 ОТПРАВЬТЕ ФОТО ЧЕКА!")

@dp.message(StateFilter(ActivatePromo.waiting))
async def promo_activate_v2(message: types.Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await send_main(message)
        return
    
    code = message.text.strip().upper()
    user_id = message.from_user.id
    
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT type, value, uses_left, expires, link FROM promo_codes WHERE code = ?", (code,))
        promo = c.fetchone()
    
    if not promo:
        return await message.answer("❌ ПРОМОКОД НЕ НАЙДЕН!")
    
    promo_type, promo_value, uses_left, expires, link = promo
    
    if expires and datetime.fromisoformat(expires) < datetime.now():
        return await message.answer("❌ ПРОМОКОД ПРОСРОЧЕН!")
    
    if uses_left <= 0:
        return await message.answer("❌ ПРОМОКОД УЖЕ ИСПОЛЬЗОВАН!")
    
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT 1 FROM promo_activations WHERE user_id = ? AND promo_code = ?", (user_id, code))
        if c.fetchone():
            return await message.answer("❌ ВЫ УЖЕ АКТИВИРОВАЛИ ЭТОТ ПРОМОКОД!")
    
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("UPDATE promo_codes SET uses_left = uses_left - 1 WHERE code = ?", (code,))
        c.execute("INSERT INTO promo_activations (user_id, promo_code) VALUES (?, ?)", (user_id, code))
    
    if promo_type == 'diamonds':
        diamonds = int(promo_value)
        update_diamonds(user_id, diamonds)
        await message.answer(f"✅ +{diamonds}💎 НАЧИСЛЕНЫ ПО ПРОМОКОДУ!")
    
    elif promo_type == 'premium':
        days = int(promo_value)
        set_premium(user_id, days)
        await message.answer(f"✅ PREMIUM НА {days} ДНЕЙ АКТИВИРОВАН!")
    
    elif promo_type == 'package':
        category_id = promo_value
        category_name = CATEGORIES.get(category_id, {}).get('name', category_id)
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="📦 ЗАБРАТЬ ПАК", callback_data=f"promo_package_{category_id}")]
        ])
        await message.answer(
            f"✅ ПРОМОКОД НА ПАК АКТИВИРОВАН!\n\n"
            f"📂 КАТЕГОРИЯ: {category_name}\n"
            f"👇 НАЖМИТЕ КНОПКУ, ЧТОБЫ ЗАБРАТЬ ПАК:",
            reply_markup=kb
        )
    
    elif promo_type == 'channel':
        channel_link = link or CHANNEL_LINK
        await message.answer(
            f"✅ ДОСТУП К ПРИВАТНОМУ КАНАЛУ АКТИВИРОВАН!\n\n"
            f"🔗 ВАША ССЫЛКА НА КАНАЛ (ОДНОРАЗОВАЯ):\n{channel_link}\n\n"
            f"⚠️ ССЫЛКА АКТИВНА ТОЛЬКО ДЛЯ ВАС!"
        )
    
    await state.clear()

@dp.callback_query(F.data.startswith("promo_package_"))
async def promo_package_take(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    category_id = callback.data.split("_")[2]
    await callback.answer("📦 ОТПРАВЛЯЮ ПАК...")
    await send_category_content(user_id, category_id, is_vip_free=False)

@dp.callback_query(F.data.startswith("support_"))
async def support_type(callback: types.CallbackQuery, state: FSMContext):
    msg_type = callback.data.split("_")[1]
    is_appeal = (msg_type == "appeal")
    await state.update_data(is_appeal=is_appeal, appeal=is_appeal)
    await callback.answer()
    await callback.message.answer("📝 НАПИШИТЕ ВАШЕ СООБЩЕНИЕ:", reply_markup=get_cancel_kb())
    await state.set_state(SupportMsg.waiting)

@dp.message(StateFilter(SupportMsg.waiting))
async def support_send(message: types.Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await send_main(message)
        return
    
    data = await state.get_data()
    is_appeal = data.get('appeal', False) or data.get('is_appeal', False)
    
    user_id = message.from_user.id
    user_text = message.text
    safe_text = html.escape(user_text)
    username = f"@{message.from_user.username}" if message.from_user.username else "нет"
    
    add_support_message(user_id, user_text, is_appeal)
    
    deepseek_reply = None
    if not is_appeal and DEEPSEEK_ENABLED:
        deepseek_reply = await ask_deepseek(user_text)
    
    if deepseek_reply:
        await message.answer(
            f"🤖 Автоответ (DeepSeek):\n\n{deepseek_reply}\n\n"
            f"━━━━━━━━━━━━━━━━━━━\n"
            f"💡 Если ответ не помог, напишите ещё — администратор ответит вручную."
        )
        
        await notify_all_staff_including_owner(
            f"🤖 [DEEPSEEK ОТВЕТИЛ]\n\n"
            f"📨 ВОПРОС ОТ ПОЛЬЗОВАТЕЛЯ:\n"
            f"👤 ID: {user_id}\n"
            f"👤 USERNAME: {username}\n"
            f"📝 ТЕКСТ:\n{safe_text}\n\n"
            f"─────────────────────\n"
            f"🤖 ОТВЕТ DEEPSEEK:\n{deepseek_reply}"
        )
        
        await state.clear()
        return
    
    appeal_tag = "👨‍⚖️ [АППЕЛЯЦИЯ] " if is_appeal else ""
    
    await notify_all_staff_including_owner(
        f"📨 {appeal_tag}НОВОЕ СООБЩЕНИЕ В ПОДДЕРЖКУ\n"
        f"👤 ID: {user_id}\n"
        f"👤 USERNAME: {username}\n"
        f"📝 ТЕКСТ:\n{safe_text}"
    )
    
    if is_appeal:
        await message.answer("✅ ВАША АППЕЛЯЦИЯ ОТПРАВЛЕНА!\n\nАДМИНИСТРАТОР РАССМОТРИТ ЕЁ В БЛИЖАЙШЕЕ ВРЕМЯ.\n\n📌 ОЖИДАЙТЕ ОТВЕТА В ЭТОТ ЧАТ.", reply_markup=get_main_kb(user_id))
    else:
        await message.answer("✅ СООБЩЕНИЕ ОТПРАВЛЕНО!\n\nАДМИНИСТРАТОР СВЯЖЕТСЯ С ВАМИ.", reply_markup=get_main_kb(user_id))
    
    await state.clear()

@dp.callback_query(F.data == "earn_tiktok")
async def earn_tiktok_handler(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    user_id = callback.from_user.id
    
    if not await check_subscription_callback(callback):
        return
    
    if not is_user_activated(user_id):
        await callback.message.answer("🔒 ДЛЯ ВЫПОЛНЕНИЯ ЗАДАНИЙ НЕОБХОДИМА АКТИВАЦИЯ!")
        return
    if has_pending_tiktok(user_id):
        return await callback.message.answer("⏰ У ВАС УЖЕ ЕСТЬ ЗАДАНИЕ НА ПРОВЕРКЕ!")
    if not can_do_tiktok(user_id):
        count = get_daily_tiktok_count(user_id)
        return await callback.message.answer(f"⏰ ВЫ УЖЕ ВЫПОЛНИЛИ {count}/{MAX_TIKTOK_PER_DAY} ЗАДАНИЙ СЕГОДНЯ!")
    selected_text = random.choice(TIKTOK_TEXTS)
    text = (f"🎬 ЗАДАНИЕ TIKTOK\n\n1️⃣ В ПОИСКЕ TIKTOK: детское питание\n2️⃣ ПОД 10 ВИДЕО КОММЕНТАРИЙ:\n👉 {selected_text} 👈\n3️⃣ ЛАЙКНИТЕ СВОЙ КОММЕНТАРИЙ\n4️⃣ ОТПРАВЬТЕ 10 СКРИНШОТОВ ОДНИМ СООБЩЕНИЕМ\n\n💰 НАГРАДА: {TIKTOK_REWARD}💎")
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📋 СКОПИРОВАТЬ ТЕКСТ", copy_text=CopyTextButton(text=selected_text))]
    ])
    await callback.message.answer(text, reply_markup=kb)
    await callback.message.answer("📸 ОТПРАВЬТЕ 10 СКРИНШОТОВ ОДНИМ СООБЩЕНИЕМ:", reply_markup=get_cancel_kb())
    await state.set_state(TikTokTask.waiting)

def get_daily_tiktok_count(user_id: int) -> int:
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT COUNT(*) FROM user_tasks WHERE user_id = ? AND task_type = 'tiktok' AND date(completed_at) = date('now')", (user_id,))
        return c.fetchone()[0]

@dp.message(StateFilter(TikTokTask.waiting), F.media_group_id)
async def tiktok_album(message: types.Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await send_main(message)
        return
    gid = message.media_group_id
    if gid not in tiktok_album_cache:
        tiktok_album_cache[gid] = []
    tiktok_album_cache[gid].append(message)
    if len(tiktok_album_cache[gid]) >= 10:
        screens = []
        for m in tiktok_album_cache[gid]:
            if m.photo:
                screens.append(m.photo[-1].file_id)
        if len(screens) >= 10:
            save_tiktok_task(message.from_user.id, screens[:10])
            await message.answer("✅ ЗАДАНИЕ ОТПРАВЛЕНО НА ПРОВЕРКУ!", reply_markup=get_main_kb(message.from_user.id))
            
            await notify_all_staff_including_owner(
                f"📸 НОВОЕ TIKTOK ЗАДАНИЕ!\n"
                f"👤 ID: {message.from_user.id}\n"
                f"👤 USERNAME: @{message.from_user.username or 'нет'}\n"
                f"📋 ДЛЯ ПРОВЕРКИ ЗАЙДИТЕ В АДМИН-ПАНЕЛЬ -> ПРОВЕРИТЬ ЗАДАНИЯ"
            )
        else:
            await message.answer("❌ ОТПРАВЬТЕ 10 СКРИНШОТОВ ОДНИМ СООБЩЕНИЕМ (АЛЬБОМОМ)!")
        del tiktok_album_cache[gid]
        await state.clear()

@dp.message(StateFilter(TikTokTask.waiting))
async def tiktok_not_album(message: types.Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await send_main(message)
    else:
        await message.answer("📸 ОТПРАВЬТЕ 10 СКРИНШОТОВ ОДНИМ СООБЩЕНИЕМ (АЛЬБОМОМ)!")

def get_pending_video_tasks():
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT id, user_id, video_link, created_at FROM video_tasks WHERE status = 'pending' ORDER BY created_at ASC")
        return c.fetchall()

def create_video_task(user_id: int, video_link: str) -> int:
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("INSERT INTO video_tasks (user_id, video_link) VALUES (?, ?)", (user_id, video_link))
        return c.lastrowid

def get_video_task_count(user_id: int) -> int:
    week_ago = (datetime.now() - timedelta(days=7)).isoformat()
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT COUNT(*) FROM video_tasks WHERE user_id = ? AND status IN ('pending', 'approved') AND created_at > ?", (user_id, week_ago))
        return c.fetchone()[0]

def can_do_video_task(user_id: int) -> tuple:
    week_ago = (datetime.now() - timedelta(days=7)).isoformat()
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT COUNT(*) FROM video_tasks WHERE user_id = ? AND status IN ('pending', 'approved') AND created_at > ?", (user_id, week_ago))
        count = c.fetchone()[0]
    
    if count < MAX_VIDEO_TASKS_PER_WEEK:
        return True, MAX_VIDEO_TASKS_PER_WEEK - count, 0
    else:
        c.execute("SELECT MIN(created_at) FROM video_tasks WHERE user_id = ? AND status IN ('pending', 'approved') AND created_at > ?", (user_id, week_ago))
        oldest = c.fetchone()[0]
        if oldest:
            reset_time = datetime.fromisoformat(oldest) + timedelta(days=7)
            seconds_left = int((reset_time - datetime.now()).total_seconds())
            return False, 0, max(0, seconds_left)
        return False, 0, 0

@dp.callback_query(F.data == "earn_video_task")
async def earn_video_task_handler(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    user_id = callback.from_user.id
    logger.info(f"📹 ПОЛЬЗОВАТЕЛЬ {user_id} ОТКРЫЛ ЗАДАНИЕ ВИДЕО")
    
    if not await check_subscription_callback(callback):
        return
    
    if not is_user_activated(user_id):
        await callback.message.answer("🔒 ДЛЯ ВЫПОЛНЕНИЯ ЗАДАНИЙ НЕОБХОДИМА АКТИВАЦИЯ!")
        return
    
    can_do, remaining, seconds_left = can_do_video_task(user_id)
    
    if not can_do:
        if seconds_left > 0:
            hours = seconds_left // 3600
            minutes = (seconds_left % 3600) // 60
            await callback.message.answer(
                f"⏳ ЛИМИТ: {MAX_VIDEO_TASKS_PER_WEEK} РАЗА В НЕДЕЛЮ!\n"
                f"СЛЕДУЮЩАЯ ПОПЫТКА ЧЕРЕЗ {hours}ч {minutes}м\n\n"
                f"📊 ВЫПОЛНЕНО: {get_video_task_count(user_id)}/{MAX_VIDEO_TASKS_PER_WEEK}"
            )
        else:
            await callback.message.answer(
                f"⏳ ЛИМИТ: {MAX_VIDEO_TASKS_PER_WEEK} РАЗА В НЕДЕЛЮ!\n"
                f"📊 ВЫПОЛНЕНО: {get_video_task_count(user_id)}/{MAX_VIDEO_TASKS_PER_WEEK}\n\n"
                f"ПОПРОБУЙТЕ ПОЗЖЕ."
            )
        return
    
    text = (
        "🎬 ЗАДАНИЕ ВИДЕО\n\n"
        "📌 ЧТО НУЖНО СДЕЛАТЬ:\n\n"
        "1️⃣ Создайте короткое видео (15-30 секунд)\n"
        "2️⃣ В видео должен быть виден наш сайт:\n"
        "   https://darkang.duckdns.org/\n"
        "3️⃣ Добавьте эти хештеги в описание:\n"
        "   #детпит #детскоэпитаниэ #детпитаниэ #fyp #питаниэ\n"
        "4️⃣ Выложите видео в TikTok\n"
        "5️⃣ Отправьте ссылку на видео в этот чат\n\n"
        f"💰 НАГРАДА: 50-500💎\n"
        f"💡 СУММА ЗАВИСИТ ОТ КОЛИЧЕСТВА ПРОСМОТРОВ\n"
        f"📅 ЛИМИТ: {MAX_VIDEO_TASKS_PER_WEEK} РАЗА В НЕДЕЛЮ\n"
        f"📊 ОСТАЛОСЬ ПОПЫТОК: {remaining}\n\n"
        "👇 НАЖМИТЕ КНОПКУ, ЧТОБЫ ОТПРАВИТЬ ССЫЛКУ:"
    )
    
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📤 ОТПРАВИТЬ ССЫЛКУ", callback_data="video_task_send_link")],
        [InlineKeyboardButton(text="🔙 НАЗАД", callback_data="back_to_main_from_earn")]
    ])
    
    await callback.message.answer(text, reply_markup=kb)

@dp.callback_query(F.data == "video_task_send_link")
async def video_task_send_link(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    await callback.message.answer("🔗 ВВЕДИТЕ ССЫЛКУ НА ВАШЕ ВИДЕО В TIKTOK:\n\nПример: https://vm.tiktok.com/xxxx/", reply_markup=get_cancel_kb())
    await state.set_state(VideoTaskState.waiting)

@dp.message(StateFilter(VideoTaskState.waiting))
async def video_task_submit(message: types.Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await send_main(message)
        return
    
    user_id = message.from_user.id
    video_link = message.text.strip()
    
    if not video_link.startswith(('http://', 'https://', 'www.', 'vm.tiktok.com', 'tiktok.com')):
        await message.answer(
            "❌ НЕВЕРНАЯ ССЫЛКА!\n\n"
            "Пожалуйста, отправьте корректную ссылку на видео в TikTok.\n\n"
            "📌 Пример: https://vm.tiktok.com/xxxx/"
        )
        return
    
    can_do, remaining, _ = can_do_video_task(user_id)
    if not can_do:
        await message.answer(
            f"⏳ ЛИМИТ: {MAX_VIDEO_TASKS_PER_WEEK} РАЗА В НЕДЕЛЮ!\n\nПОПРОБУЙТЕ ПОЗЖЕ."
        )
        await state.clear()
        return
    
    task_id = create_video_task(user_id, video_link)
    logger.info(f"📹 НОВОЕ ВИДЕО-ЗАДАНИЕ #{task_id} ОТ ПОЛЬЗОВАТЕЛЯ {user_id}")
    
    await message.answer(
        f"✅ ЗАДАНИЕ ОТПРАВЛЕНО НА ПРОВЕРКУ!\n\n"
        f"🔗 ССЫЛКА: {video_link}\n"
        f"💰 НАГРАДА: 50-500💎 (зависит от просмотров)\n"
        f"⏳ ОЖИДАЙТЕ ПРОВЕРКИ АДМИНИСТРАТОРОМ!\n\n"
        f"📊 ОСТАЛОСЬ ПОПЫТОК: {remaining - 1}",
        reply_markup=get_main_kb(user_id)
    )
    
    await notify_all_staff_including_owner(
        f"📹 НОВОЕ ВИДЕО-ЗАДАНИЕ #{task_id}!\n"
        f"👤 ID: {user_id}\n"
        f"👤 USERNAME: @{message.from_user.username or 'нет'}\n"
        f"🔗 ССЫЛКА: {video_link}\n"
        f"📋 ДЛЯ ПРОВЕРКИ ЗАЙДИТЕ В АДМИН-ПАНЕЛЬ -> ПРОВЕРИТЬ ВИДЕО"
    )
    
    await state.clear()

@dp.callback_query(F.data == "earn_token")
async def earn_token_handler(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    user_id = callback.from_user.id
    
    if not await check_subscription_callback(callback):
        return
    
    if not is_user_activated(user_id):
        await callback.message.answer("🔒 ДЛЯ ВЫПОЛНЕНИЯ ЗАДАНИЯ НЕОБХОДИМА АКТИВАЦИЯ!")
        return
    if not is_token_task_enabled():
        return await callback.message.answer("⏰ ЗАДАНИЕ С ТОКЕНОМ ВРЕМЕННО НЕДОСТУПНО!\nАдминистратор остановил приём токенов.")
    count = get_token_task_count(user_id)
    remaining = 2 - count
    if remaining <= 0:
        next_available = datetime.now() + timedelta(days=3)
        return await callback.message.answer(f"⏰ ВЫ ИСЧЕРПАЛИ ЛИМИТ ЗАДАНИЙ С ТОКЕНОМ!\n\n✅ МОЖНО ВЫПОЛНИТЬ: 2 РАЗА В 3 ДНЯ\n📊 ВЫПОЛНЕНО: {count}/2\n⏳ СЛЕДУЮЩАЯ ПОПЫТКА: ПОСЛЕ {next_available.strftime('%d.%m.%Y')}")
    text = (f"🤖 ЗАДАНИЕ С ТОКЕНОМ BOTFATHER\n\n✅ МОЖНО ВЫПОЛНИТЬ: 2 РАЗА В 3 ДНЯ\n📊 ОСТАЛОСЬ ПОПЫТОК: {remaining}\n\n1️⃣ Перейдите в бота @BotFather\n\n2️⃣ Отправьте команду /newbot\n\n3️⃣ Придумайте имя боту (любое)\n\n4️⃣ Придумайте username бота (должен заканчиваться на _bot)\n\n5️⃣ Скопируйте полученный ТОКЕН\n\nПример токена:\n1234567890:ABCdefGHIjklMNOpqrsTUVwxyz\n\n🎁 НАГРАДА: +{TOKEN_REWARD}💎 ЗА КАЖДЫЙ НОВЫЙ ТОКЕН\n\n👇 ВВЕДИТЕ ТОКЕН:")
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🤖 ПЕРЕЙТИ В BOTFATHER", url="https://t.me/BotFather")],
        [InlineKeyboardButton(text="🔙 НАЗАД", callback_data="back_to_main_from_earn")]
    ])
    await callback.message.answer(text, reply_markup=kb)
    await callback.message.answer("📝 ВВЕДИТЕ ТОКЕН:", reply_markup=get_cancel_kb())
    await state.set_state(TokenTask.waiting)

@dp.message(StateFilter(TokenTask.waiting))
async def token_check(message: types.Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await send_main(message)
        return
    token = message.text.strip()
    user_id = message.from_user.id
    if not is_token_task_enabled():
        await message.answer("⏰ ЗАДАНИЕ С ТОКЕНОМ ВРЕМЕННО НЕДОСТУПНО!", reply_markup=get_main_kb(user_id))
        await state.clear()
        return
    count = get_token_task_count(user_id)
    if count >= 2:
        await message.answer(f"⏰ ВЫ ИСЧЕРПАЛИ ЛИМИТ!\n\n✅ МОЖНО ВЫПОЛНИТЬ: 2 РАЗА В 3 ДНЯ\n📊 ВЫПОЛНЕНО: {count}/2\n\nВОЗВРАЩАЙТЕСЬ ПОЗЖЕ!", reply_markup=get_main_kb(user_id))
        await state.clear()
        return
    if not is_token_valid(token):
        await message.answer("❌ НЕВЕРНЫЙ ТОКЕН!\n\nПолучите новый токен у @BotFather и попробуйте снова.", reply_markup=get_main_kb(user_id))
        await state.clear()
        return
    if is_token_used(token):
        await message.answer("❌ ЭТОТ ТОКЕН УЖЕ БЫЛ ИСПОЛЬЗОВАН!\n\nКаждый токен можно использовать только 1 раз.\nСоздайте нового бота у @BotFather и попробуйте снова.", reply_markup=get_main_kb(user_id))
        await state.clear()
        return
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT 1 FROM used_tokens WHERE token = ? AND user_id = ?", (token, user_id))
        already_used_by_user = c.fetchone() is not None
    if already_used_by_user:
        await message.answer("❌ ВЫ УЖЕ ИСПОЛЬЗОВАЛИ ЭТОТ ТОКЕН РАНЬШЕ!\n\nИспользуйте новый токен от нового бота.", reply_markup=get_main_kb(user_id))
        await state.clear()
        return
    bot_username = get_bot_username_from_token(token)
    save_used_token(token, user_id, bot_username)
    save_token_task(user_id)
    update_diamonds(user_id, TOKEN_REWARD)
    new_count = get_token_task_count(user_id)
    remaining = 2 - new_count
    await message.answer(f"✅ ТОКЕН ПРИНЯТ!\n\n🤖 ЮЗЕРНЕЙМ БОТА: {bot_username}\n💎 +{TOKEN_REWARD}💎 НАЧИСЛЕНО!\n\n💰 БАЛАНС: {get_diamonds(user_id)}💎\n\n📊 ВЫПОЛНЕНО ЗА 3 ДНЯ: {new_count}/2\n⏳ ОСТАЛОСЬ ПОПЫТОК: {remaining}", reply_markup=get_main_kb(user_id))
    await state.clear()

@dp.callback_query(F.data.startswith("lang_"))
async def set_language(callback: types.CallbackQuery):
    lang = callback.data.split("_")[1]
    set_user_lang(callback.from_user.id, lang)
    await callback.answer()
    await callback.message.answer("✅ ЯЗЫК ИЗМЕНЕН!")
    await send_main(callback.message)

@dp.message(F.text == "👑 Админ панель")
async def admin_panel_entry(message: types.Message, state: FSMContext):
    user_id = message.from_user.id
    if is_admin(user_id):
        await message.answer("👑 АДМИН ПАНЕЛЬ", reply_markup=get_admin_kb())
    elif is_moderator(user_id):
        await message.answer("👮 ПАНЕЛЬ МОДЕРАТОРА\n\nДоступны только выданные функции.", reply_markup=get_moderator_admin_kb(user_id))
    else:
        await message.answer("❌ У ВАС НЕТ ДОСТУПА!")

@dp.message(F.text == "🤖 DeepSeek AI (вкл/выкл)", lambda m: is_admin(m.from_user.id))
async def toggle_deepseek(message: types.Message):
    global DEEPSEEK_ENABLED
    DEEPSEEK_ENABLED = not DEEPSEEK_ENABLED
    status = "🟢 ВКЛЮЧЕН" if DEEPSEEK_ENABLED else "🔴 ВЫКЛЮЧЕН"
    await message.answer(f"🤖 DeepSeek AI {status}!", reply_markup=get_admin_kb())
    logger.info(f"DeepSeek toggled: {DEEPSEEK_ENABLED}")

@dp.message(F.text == "📊 Статистика", lambda m: is_admin(m.from_user.id) or has_moderator_permission(m.from_user.id, "statistics"))
async def show_full_stats(message: types.Message):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT COUNT(*) FROM users")
        total = c.fetchone()[0]
        c.execute("SELECT COUNT(*) FROM users WHERE is_activated = 1")
        activated = c.fetchone()[0]
        c.execute("SELECT COUNT(*) FROM users WHERE is_premium = 1")
        premium = c.fetchone()[0]
        c.execute("SELECT SUM(diamonds) FROM users")
        total_diamonds = c.fetchone()[0] or 0
        c.execute("SELECT MAX(diamonds) FROM users")
        max_diamonds = c.fetchone()[0] or 0
        c.execute("SELECT COUNT(*) FROM pending_payments WHERE status='pending'")
        pending_payments = c.fetchone()[0]
        c.execute("SELECT COUNT(*) FROM screenshot_tasks WHERE status='pending'")
        pending_tasks = c.fetchone()[0]
        c.execute("SELECT COUNT(*) FROM support_messages WHERE is_read=0")
        unread_msgs = c.fetchone()[0]
        c.execute("SELECT COUNT(*) FROM used_tokens")
        total_tokens = c.fetchone()[0]
        c.execute("SELECT COUNT(*) FROM suggestions WHERE status='pending'")
        pending_suggestions = c.fetchone()[0]
        c.execute("SELECT COUNT(*) FROM video_tasks WHERE status='pending'")
        pending_video_tasks = c.fetchone()[0]
        category_stats = {}
        for cat_id in CATEGORIES.keys():
            c.execute("SELECT COUNT(DISTINCT file_hash) FROM category_videos WHERE category_id = ?", (cat_id,))
            count = c.fetchone()[0] or 0
            category_stats[cat_id] = count
    
    deepseek_status = "🟢 ВКЛЮЧЕН" if DEEPSEEK_ENABLED else "🔴 ВЫКЛЮЧЕН"
    deepseek_limit = f"{deepseek_daily_count}/{DEEPSEEK_DAILY_LIMIT}"
    deepseek_total = deepseek_stats.get("total_requests", 0)
    deepseek_answered = deepseek_stats.get("answered", 0)
    deepseek_ignored = deepseek_stats.get("ignored", 0)
    deepseek_errors = deepseek_stats.get("errors", 0)
    deepseek_last_error = deepseek_stats.get("last_error", "Нет")
    
    text = f"📈 ПОЛНАЯ СТАТИСТИКА БОТА\n\n"
    text += f"👥 ПОЛЬЗОВАТЕЛИ\n"
    text += f"├ Всего: {total}\n"
    text += f"├ Активировано: {activated}\n"
    text += f"├ Не активировано: {total - activated}\n"
    text += f"└ Premium: {premium}\n\n"
    text += f"💰 ЭКОНОМИКА\n"
    text += f"├ Всего алмазов: {total_diamonds}\n"
    text += f"├ Средний баланс: {total_diamonds//total if total>0 else 0}\n"
    text += f"└ Макс. баланс: {max_diamonds}\n\n"
    text += f"📂 КАТЕГОРИИ\n"
    for cat_id, cat_info in CATEGORIES.items():
        count = category_stats.get(cat_id, 0)
        text += f"├ {cat_info['name']}: {count} видео\n"
    text += f"\n📋 ЗАДАЧИ\n"
    text += f"├ Ожидают оплаты: {pending_payments}\n"
    text += f"├ Ожидают TikTok: {pending_tasks}\n"
    text += f"├ Ожидают видео: {pending_video_tasks}\n"
    text += f"├ Непрочитанных сообщений: {unread_msgs}\n"
    text += f"├ Ожидают предложки: {pending_suggestions}\n"
    text += f"└ Использовано токенов: {total_tokens}\n\n"
    text += f"🤖 DEEPSEEK AI СТАТИСТИКА\n"
    text += f"├ Статус: {deepseek_status}\n"
    text += f"├ Лимит сегодня: {deepseek_limit}\n"
    text += f"├ Всего запросов: {deepseek_total}\n"
    text += f"├ Отвечено: {deepseek_answered}\n"
    text += f"├ Проигнорировано: {deepseek_ignored}\n"
    text += f"├ Ошибок: {deepseek_errors}\n"
    text += f"└ Последняя ошибка: {deepseek_last_error}\n"
    
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔄 СБРОСИТЬ СТАТИСТИКУ DEEPSEEK", callback_data="reset_deepseek_stats", style="danger")],
        [InlineKeyboardButton(text="🧹 ОЧИСТИТЬ БЛОКНУВШИХ", callback_data="clean_blocked_users", style="danger")]
    ])
    await message.answer(text, reply_markup=kb)

@dp.callback_query(F.data == "reset_deepseek_stats")
async def reset_deepseek_stats(callback: types.CallbackQuery):
    global deepseek_stats
    deepseek_stats = {
        "total_requests": 0,
        "answered": 0,
        "ignored": 0,
        "errors": 0,
        "last_error": None
    }
    await callback.answer("✅ Статистика DeepSeek сброшена!")
    await callback.message.answer("✅ Статистика DeepSeek сброшена!", reply_markup=get_admin_kb())

@dp.message(F.text == "👮 Управление модераторами", lambda m: is_admin(m.from_user.id))
async def moderator_manage_menu(message: types.Message):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="➕ ДОБАВИТЬ МОДЕРАТОРА", callback_data="moderator_add")],
        [InlineKeyboardButton(text="📋 СПИСОК МОДЕРАТОРОВ", callback_data="moderator_list")],
        [InlineKeyboardButton(text="📜 ЛОГИ АДМИНИСТРАТОРОВ", callback_data="admin_logs_view")],
        [InlineKeyboardButton(text="❌ ЗАКРЫТЬ", callback_data="close_moderator_menu")]
    ])
    await message.answer("👮 УПРАВЛЕНИЕ МОДЕРАТОРАМИ", reply_markup=kb)

@dp.callback_query(F.data == "moderator_add")
async def moderator_add_start(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    await callback.message.answer("📝 ВВЕДИТЕ ID ИЛИ @USERNAME:\n\nПример: 123456789 или @username", reply_markup=get_cancel_kb())
    await state.set_state("waiting_moderator_id")

@dp.message(StateFilter("waiting_moderator_id"))
async def moderator_add_process(message: types.Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await moderator_manage_menu(message)
        return
    
    target = message.text.strip()
    target_user_id = None
    
    if target.startswith('@'):
        username = target[1:]
        with db_pool.get_connection() as conn:
            c = conn.cursor()
            c.execute("SELECT user_id FROM users WHERE username = ?", (username,))
            row = c.fetchone()
        if row:
            target_user_id = row[0]
        else:
            await message.answer(f"❌ ПОЛЬЗОВАТЕЛЬ {target} НЕ НАЙДЕН!", reply_markup=get_admin_kb())
            await state.clear()
            return
    else:
        try:
            target_user_id = int(target)
        except:
            await message.answer("❌ НЕВЕРНЫЙ ФОРМАТ!", reply_markup=get_cancel_kb())
            return
    
    if is_admin(target_user_id):
        await message.answer("❌ ЭТОТ ПОЛЬЗОВАТЕЛЬ УЖЕ АДМИНИСТРАТОР!", reply_markup=get_admin_kb())
        await state.clear()
        return
    
    if is_moderator(target_user_id):
        await message.answer("❌ ЭТОТ ПОЛЬЗОВАТЕЛЬ УЖЕ МОДЕРАТОР!", reply_markup=get_admin_kb())
        await state.clear()
        return
    
    if add_moderator(target_user_id, message.from_user.id):
        await message.answer(f"✅ ПОЛЬЗОВАТЕЛЬ {target_user_id} ДОБАВЛЕН В МОДЕРАТОРЫ!\n\nТеперь выберите права.", reply_markup=get_admin_kb())
        await show_permission_editor(message, target_user_id)
    else:
        await message.answer("❌ ОШИБКА!", reply_markup=get_admin_kb())
    
    await state.clear()

@dp.callback_query(F.data == "moderator_list")
async def moderator_list_show(callback: types.CallbackQuery):
    await callback.answer()
    moderators = get_all_moderators()
    
    if not moderators:
        await callback.message.answer("📋 СПИСОК МОДЕРАТОРОВ ПУСТ")
        return
    
    buttons = []
    for user_id, username, display_name, added_at, is_active, perm_count in moderators[:10]:
        name = display_name or username or str(user_id)
        buttons.append([InlineKeyboardButton(text=f"👤 {name}", callback_data=f"moderator_edit_{user_id}")])
    buttons.append([InlineKeyboardButton(text="❌ ЗАКРЫТЬ", callback_data="close_moderator_menu")])
    
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    await callback.message.edit_text("📋 ВЫБЕРИТЕ МОДЕРАТОРА:", reply_markup=kb)

@dp.callback_query(F.data.startswith("moderator_edit_"))
async def moderator_edit_permissions(callback: types.CallbackQuery):
    user_id = int(callback.data.split("_")[2])
    await callback.answer()
    await show_permission_editor(callback.message, user_id)

async def show_permission_editor(message_or_callback, moderator_id: int):
    current_perms = get_moderator_permissions(moderator_id)
    
    buttons = []
    for perm_key, button_text in MODERATOR_BUTTONS.items():
        if button_text is None:
            continue
        status = "✅" if perm_key in current_perms else "❌"
        buttons.append([InlineKeyboardButton(text=f"{status} {button_text}", callback_data=f"toggle_perm_{moderator_id}_{perm_key}")])
    
    buttons.append([InlineKeyboardButton(text="🗑 УДАЛИТЬ МОДЕРАТОРА", callback_data=f"delete_moderator_{moderator_id}")])
    buttons.append([InlineKeyboardButton(text="🔙 НАЗАД К СПИСКУ", callback_data="moderator_list")])
    
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    
    if hasattr(message_or_callback, 'edit_text'):
        await message_or_callback.edit_text(f"👮 РЕДАКТИРОВАНИЕ ПРАВ\n🆔 ID: {moderator_id}", reply_markup=kb)
    else:
        await message_or_callback.answer(f"👮 РЕДАКТИРОВАНИЕ ПРАВ\n🆔 ID: {moderator_id}", reply_markup=kb)

@dp.callback_query(F.data.startswith("toggle_perm_"))
async def toggle_moderator_permission(callback: types.CallbackQuery):
    parts = callback.data.split("_")
    moderator_id = int(parts[2])
    perm_key = "_".join(parts[3:])
    
    current_perms = get_moderator_permissions(moderator_id)
    
    if perm_key in current_perms:
        revoke_moderator_permission(moderator_id, perm_key, callback.from_user.id)
        await callback.answer(f"❌ ПРАВО ЗАБРАНО!")
    else:
        grant_moderator_permission(moderator_id, perm_key, callback.from_user.id)
        await callback.answer(f"✅ ПРАВО ВЫДАНО!")
    
    await show_permission_editor(callback.message, moderator_id)

@dp.callback_query(F.data.startswith("delete_moderator_"))
async def delete_moderator(callback: types.CallbackQuery):
    moderator_id = int(callback.data.split("_")[2])
    
    if is_admin(moderator_id):
        await callback.answer("❌ НЕЛЬЗЯ УДАЛИТЬ АДМИНИСТРАТОРА!", show_alert=True)
        return
    
    if remove_moderator(moderator_id, callback.from_user.id):
        await callback.answer("✅ МОДЕРАТОР УДАЛЕН!")
        await callback.message.edit_text("✅ Модератор удален")
        await asyncio.sleep(1)
        await moderator_list_show(callback)
    else:
        await callback.answer("❌ ОШИБКА!", show_alert=True)

@dp.callback_query(F.data == "admin_logs_view")
async def admin_logs_view(callback: types.CallbackQuery):
    await callback.answer()
    logs = get_admin_logs(limit=50)
    
    if not logs:
        await callback.message.answer("📜 ЛОГИ ПУСТЫ")
        return
    
    text = "📜 ПОСЛЕДНИЕ ДЕЙСТВИЯ:\n\n"
    for log_id, user_id, username, action, target_type, target_id, details, created_at in logs:
        text += f"🕐 {created_at[:19]}\n"
        text += f"👤 {username} (ID: {user_id})\n"
        text += f"📌 {action}\n"
        if details:
            text += f"📝 {details}\n"
        text += "─" * 20 + "\n"
    
    if len(text) > 4000:
        for i in range(0, len(text), 4000):
            await callback.message.answer(text[i:i+4000])
    else:
        await callback.message.answer(text)
    
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔙 НАЗАД", callback_data="moderator_list")]
    ])
    await callback.message.answer("🔙 Вернуться", reply_markup=kb)

@dp.callback_query(F.data == "close_moderator_menu")
async def close_moderator_menu(callback: types.CallbackQuery):
    await callback.answer()
    await callback.message.delete()
    await admin_panel_entry(callback.message, None)

@dp.message(StateFilter(AdminReply.waiting_reply))
async def send_admin_reply(message: types.Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        user_id = message.from_user.id
        if is_admin(user_id):
            await admin_panel_entry(message, state)
        elif is_moderator(user_id):
            await message.answer("👮 ПАНЕЛЬ МОДЕРАТОРА", reply_markup=get_moderator_admin_kb(user_id))
        else:
            await send_main(message)
        return
    
    data = await state.get_data()
    target_user_id = data.get('reply_user_id') or data.get('reply_uid')
    
    if not target_user_id:
        await message.answer("❌ ОШИБКА: НЕ НАЙДЕН ПОЛУЧАТЕЛЬ!", reply_markup=get_moderator_admin_kb(message.from_user.id))
        await state.clear()
        return
    
    try:
        admin_text = f"📨 СООБЩЕНИЕ ОТ АДМИНИСТРАТОРА:\n\n{message.text}"
        await message.bot.send_message(target_user_id, admin_text)
        log_admin_action(message.from_user.id, "send_message", "user", str(target_user_id), f"Текст: {message.text[:100]}")
        await message.answer(f"✅ СООБЩЕНИЕ ОТПРАВЛЕНО ПОЛЬЗОВАТЕЛЮ {target_user_id}!", reply_markup=get_moderator_admin_kb(message.from_user.id))
    except Exception as e:
        logger.error(f"Ошибка отправки: {e}")
        await message.answer(f"❌ ОШИБКА ОТПРАВКИ! {str(e)}", reply_markup=get_moderator_admin_kb(message.from_user.id))
    
    await state.clear()

@dp.callback_query(F.data.startswith("write_user_"))
async def write_to_user(callback: types.CallbackQuery, state: FSMContext):
    user_id = int(callback.data.split("_")[2])
    await state.update_data(reply_uid=user_id)
    await callback.answer()
    await callback.message.answer(f"📝 ВВЕДИТЕ СООБЩЕНИЕ ДЛЯ ПОЛЬЗОВАТЕЛЯ {user_id}:\n\nСообщение будет отправлено мгновенно.", reply_markup=get_cancel_kb())
    await state.set_state(AdminReply.waiting_reply)

@dp.message(StateFilter(GiveDiamonds.waiting_amount))
async def give_diamonds_amount(message: types.Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        user_id = message.from_user.id
        if is_admin(user_id):
            await admin_panel_entry(message, state)
        elif is_moderator(user_id):
            await message.answer("👮 ПАНЕЛЬ МОДЕРАТОРА", reply_markup=get_moderator_admin_kb(user_id))
        else:
            await send_main(message)
        return
    
    try:
        amount = int(message.text.strip())
        data = await state.get_data()
        user_id = data.get('give_uid')
        update_diamonds(user_id, amount)
        log_admin_action(message.from_user.id, "give_diamonds", "user", str(user_id), f"Amount: {amount}")
        await message.answer(f"✅ +{amount}💎 ПОЛЬЗОВАТЕЛЮ {user_id}", reply_markup=get_moderator_admin_kb(message.from_user.id))
        await message.bot.send_message(user_id, f"💰 АДМИНИСТРАТОР НАЧИСЛИЛ ВАМ +{amount}💎!")
    except:
        await message.answer("❌ ВВЕДИТЕ ЧИСЛО!", reply_markup=get_moderator_admin_kb(message.from_user.id))
    await state.clear()

@dp.message(F.text == "❌ Отмена")
async def cancel_admin_action(message: types.Message, state: FSMContext):
    current_state = await state.get_state()
    if current_state:
        await state.clear()
    
    user_id = message.from_user.id
    if is_admin(user_id):
        await message.answer("👑 АДМИН ПАНЕЛЬ", reply_markup=get_admin_kb())
    elif is_moderator(user_id):
        await message.answer("👮 ПАНЕЛЬ МОДЕРАТОРА", reply_markup=get_moderator_admin_kb(user_id))
    else:
        await send_main(message)

@dp.callback_query(F.data.contains("back"))
async def universal_back_handler(callback: types.CallbackQuery, state: FSMContext):
    await state.clear()
    user_id = callback.from_user.id
    
    try:
        await callback.message.delete()
    except:
        pass
    
    if is_admin(user_id):
        await callback.message.answer("👑 АДМИН ПАНЕЛЬ", reply_markup=get_admin_kb())
    elif is_moderator(user_id):
        await callback.message.answer("👮 ПАНЕЛЬ МОДЕРАТОРА", reply_markup=get_moderator_admin_kb(user_id))
    else:
        await send_main_to_user(user_id, callback.message.chat.id)

@dp.message(F.text == "🏠 Главное меню")
async def back_to_main_from_admin(message: types.Message, state: FSMContext):
    await state.clear()
    await send_main(message)

@dp.message(F.text == "👥 Все пользователи", lambda m: is_admin(m.from_user.id) or has_moderator_permission(m.from_user.id, "all_users"))
async def show_all_users(message: types.Message):
    users = get_all_users()
    if not users:
        await message.answer("📊 Нет пользователей в базе данных")
        return
    total = len(users)
    activated = sum(1 for u in users if u[5] == 1)
    premium = sum(1 for u in users if u[4] == 1)
    total_diamonds = sum(u[3] for u in users)
    
    text = f"📊 СТАТИСТИКА ПОЛЬЗОВАТЕЛЕЙ\n\n"
    text += f"👥 Всего: {total}\n"
    text += f"✅ Активировано: {activated}\n"
    text += f"⭐ Premium: {premium}\n"
    text += f"💎 Всего алмазов: {total_diamonds}\n"
    text += f"📈 Средний баланс: {total_diamonds//total if total>0 else 0}\n\n"
    text += f"📋 СПИСОК ПОЛЬЗОВАТЕЛЕЙ (первые 50):\n"
    
    for i, (uid, username, display_name, diamonds, is_premium, is_activated, premium_until, total_refs) in enumerate(users[:50], 1):
        name = display_name or username or str(uid)
        name = html.escape(name)
        status = "⭐" if is_premium else "👤"
        activated_status = "✅" if is_activated else "🔒"
        text += f"{i}. {status} {name} (ID: {uid}) - {diamonds}💎 {activated_status}\n"
    
    if len(users) > 50:
        text += f"\n... и ещё {len(users)-50} пользователей"
    
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📥 ЭКСПОРТ В CSV", callback_data="export_users_csv")],
        [InlineKeyboardButton(text="🧹 ОЧИСТИТЬ БЛОКНУВШИХ", callback_data="clean_blocked_users", style="danger")]
    ])
    
    await message.answer(text, reply_markup=kb)

@dp.callback_query(F.data == "clean_blocked_users")
async def clean_blocked_users(callback: types.CallbackQuery):
    await callback.answer("⏳ ПРОВЕРКА ПОЛЬЗОВАТЕЛЕЙ...")
    
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT user_id FROM users WHERE is_activated = 1")
        users = c.fetchall()
    
    blocked_users = []
    for (user_id,) in users:
        try:
            await callback.bot.send_chat_action(user_id, action="typing")
        except Exception as e:
            if "bot was blocked by the user" in str(e) or "Forbidden: bot was blocked" in str(e):
                blocked_users.append(user_id)
            await asyncio.sleep(0.05)
    
    if not blocked_users:
        await callback.message.answer("✅ НЕТ ПОЛЬЗОВАТЕЛЕЙ, КОТОРЫЕ ЗАБЛОКИРОВАЛИ БОТА!")
        return
    
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        for user_id in blocked_users:
            c.execute("DELETE FROM users WHERE user_id = ?", (user_id,))
            c.execute("DELETE FROM viewed_content WHERE user_id = ?", (user_id,))
            c.execute("DELETE FROM pending_payments WHERE user_id = ?", (user_id,))
            c.execute("DELETE FROM support_messages WHERE user_id = ?", (user_id,))
            c.execute("DELETE FROM promo_activations WHERE user_id = ?", (user_id,))
            c.execute("DELETE FROM screenshot_tasks WHERE user_id = ?", (user_id,))
            c.execute("DELETE FROM user_tasks WHERE user_id = ?", (user_id,))
            c.execute("DELETE FROM channel_requests WHERE user_id = ?", (user_id,))
            c.execute("DELETE FROM referrals WHERE referrer_id = ? OR referred_id = ?", (user_id, user_id))
            c.execute("DELETE FROM used_tokens WHERE user_id = ?", (user_id,))
            c.execute("DELETE FROM token_tasks WHERE user_id = ?", (user_id,))
            c.execute("DELETE FROM bans WHERE user_id = ?", (user_id,))
            c.execute("DELETE FROM vip_category_granted WHERE user_id = ?", (user_id,))
            c.execute("DELETE FROM user_site_pinned WHERE user_id = ?", (user_id,))
            c.execute("DELETE FROM suggestions WHERE user_id = ?", (user_id,))
            c.execute("DELETE FROM purchases WHERE user_id = ?", (user_id,))
            c.execute("DELETE FROM video_tasks WHERE user_id = ?", (user_id,))
    
    await callback.message.answer(f"✅ УДАЛЕНО {len(blocked_users)} ПОЛЬЗОВАТЕЛЕЙ, КОТОРЫЕ ЗАБЛОКИРОВАЛИ БОТА!\n\n🆔 ID: {', '.join(map(str, blocked_users[:20]))}" + (f"... и ещё {len(blocked_users)-20}" if len(blocked_users) > 20 else ""))
    logger.info(f"🧹 Очистка блокнувших: удалено {len(blocked_users)} пользователей")

@dp.callback_query(F.data == "export_users_csv")
async def export_users_csv(callback: types.CallbackQuery):
    await callback.answer("⏳ Формирую отчёт...")
    users = get_all_users()
    import csv
    from io import StringIO
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(['ID', 'Username', 'Имя', 'Алмазы', 'Premium', 'Активирован', 'Premium до', 'Рефералов'])
    for uid, username, display_name, diamonds, is_premium, is_activated, premium_until, total_refs in users:
        writer.writerow([
            uid, username or '', display_name or '', diamonds,
            'Да' if is_premium else 'Нет', 'Да' if is_activated else 'Нет',
            premium_until or 'Нет', total_refs or 0
        ])
    output.seek(0)
    await callback.message.answer_document(
        BufferedInputFile(output.getvalue().encode('utf-8'), filename=f'users_export_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'),
        caption=f"📊 Экспорт пользователей\n📅 {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}\n👥 Всего: {len(users)}"
    )

@dp.message(F.text == "📩 Сообщения", lambda m: is_admin(m.from_user.id) or has_moderator_permission(m.from_user.id, "support_messages"))
async def admin_view_messages(message: types.Message):
    msgs = get_unread_support_messages()
    if not msgs:
        await message.answer("📭 НЕТ НЕПРОЧИТАННЫХ СООБЩЕНИЙ ОТ ПОЛЬЗОВАТЕЛЕЙ")
        return
    for msg_id, user_id, msg_text, created_at, is_appeal in msgs:
        appeal_tag = "⚖️ АППЕЛЛЯЦИЯ " if is_appeal else ""
        safe_msg_text = html.escape(msg_text[:500])
        text = f"📨 {appeal_tag}#{msg_id}\n👤 ID: {user_id}\n📅 {created_at[:19]}\n\n📝 {safe_msg_text}"
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="✅ ОТВЕТИТЬ", callback_data=f"reply_msg_{user_id}_{msg_id}"),
             InlineKeyboardButton(text="🗑 УДАЛИТЬ", callback_data=f"delete_msg_{msg_id}", style="danger")]
        ])
        await message.answer(text, reply_markup=kb)
        await asyncio.sleep(0.3)

@dp.callback_query(F.data.startswith("reply_msg_"))
async def reply_to_user(callback: types.CallbackQuery, state: FSMContext):
    parts = callback.data.split("_")
    user_id = int(parts[2])
    msg_id = int(parts[3])
    await state.update_data(reply_user_id=user_id, reply_msg_id=msg_id)
    await callback.answer()
    await callback.message.answer(f"📝 Введите ответ для пользователя {user_id}:", reply_markup=get_cancel_kb())
    await state.set_state(AdminReply.waiting_reply)

@dp.callback_query(F.data.startswith("delete_msg_"))
async def delete_message_admin(callback: types.CallbackQuery):
    msg_id = int(callback.data.split("_")[2])
    delete_support_message(msg_id)
    await callback.answer("🗑 Сообщение удалено")
    await callback.message.delete()

@dp.message(F.text == "➕ Добавить видео", lambda m: is_admin(m.from_user.id) or has_moderator_permission(m.from_user.id, "add_video"))
async def add_video_start(message: types.Message, state: FSMContext):
    await state.update_data(content_type='video', is_vip=0)
    await message.answer("📤 ОТПРАВЬТЕ ВИДЕО (МОЖНО НЕСКОЛЬКО):", reply_markup=get_cancel_kb())
    await state.set_state(AddContent.waiting)

@dp.message(F.text == "➕ Добавить VIP видео", lambda m: is_admin(m.from_user.id) or has_moderator_permission(m.from_user.id, "add_vip_video"))
async def add_vip_video_start(message: types.Message, state: FSMContext):
    await state.update_data(content_type='video', is_vip=1)
    await message.answer("📤 ОТПРАВЬТЕ VIP ВИДЕО (МОЖНО НЕСКОЛЬКО):", reply_markup=get_cancel_kb())
    await state.set_state(AddContent.waiting)

@dp.message(F.text == "➕ Добавить фото", lambda m: is_admin(m.from_user.id) or has_moderator_permission(m.from_user.id, "add_photo"))
async def add_photo_start(message: types.Message, state: FSMContext):
    await state.update_data(content_type='photo', is_vip=0)
    await message.answer("📤 ОТПРАВЬТЕ ФОТО (МОЖНО НЕСКОЛЬКО):", reply_markup=get_cancel_kb())
    await state.set_state(AddContent.waiting)

@dp.message(StateFilter(AddContent.waiting), F.video | F.photo)
async def add_content_file(message: types.Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await admin_panel_entry(message, state)
        return
    data = await state.get_data()
    content_type, is_vip = data['content_type'], data['is_vip']
    file_id = message.video.file_id if message.video else message.photo[-1].file_id
    path = await download_media(file_id, content_type, is_vip=is_vip)
    file_hash = get_file_hash(path)
    add_content_to_db(content_type, path, is_vip, file_hash)
    await message.answer(f"✅ {content_type.upper()} ДОБАВЛЕН! МОЖЕТЕ ОТПРАВИТЬ ЕЩЕ ИЛИ НАЖМИТЕ ❌ ОТМЕНА.", reply_markup=get_cancel_kb())

@dp.message(StateFilter(AddContent.waiting))
async def add_content_invalid(message: types.Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await admin_panel_entry(message, None)
    else:
        await message.answer("❌ ОТПРАВЬТЕ ВИДЕО ИЛИ ФОТО!")

@dp.message(F.text == "➕ Добавить видео в категорию", lambda m: is_admin(m.from_user.id) or has_moderator_permission(m.from_user.id, "add_category_video"))
async def add_category_video_start(message: types.Message, state: FSMContext):
    buttons = []
    for cat_id, cat_info in CATEGORIES.items():
        buttons.append([InlineKeyboardButton(text=cat_info["name"], callback_data=f"cat_video_{cat_id}")])
    buttons.append([InlineKeyboardButton(text="❌ ОТМЕНА", callback_data="cancel_add_category")])
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    await message.answer("📂 ВЫБЕРИТЕ КАТЕГОРИЮ ДЛЯ ДОБАВЛЕНИЯ ВИДЕО:", reply_markup=kb)
    await state.set_state(AddCategoryVideo.waiting_category)

@dp.callback_query(F.data.startswith("cat_video_"))
async def cat_video_selected(callback: types.CallbackQuery, state: FSMContext):
    category_id = callback.data.split("_")[2]
    await state.update_data(category_id=category_id)
    await callback.answer()
    await callback.message.answer(f"📤 ОТПРАВЬТЕ ВИДЕО ДЛЯ КАТЕГОРИИ {CATEGORIES[category_id]['name']} (МОЖНО НЕСКОЛЬКО):", reply_markup=get_cancel_kb())
    await state.set_state(AddCategoryVideo.waiting_video)

@dp.callback_query(F.data == "cancel_add_category")
async def cancel_add_category(callback: types.CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.answer("❌ ОТМЕНЕНО")
    await callback.message.delete()
    await admin_panel_entry(callback.message, state)

@dp.message(StateFilter(AddCategoryVideo.waiting_video), F.video)
async def add_category_video_file(message: types.Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await admin_panel_entry(message, state)
        return
    data = await state.get_data()
    category_id = data.get('category_id')
    if not category_id:
        await state.clear()
        await admin_panel_entry(message, state)
        return
    file_id = message.video.file_id
    path = await download_media(file_id, 'video', category_id=category_id)
    file_hash = get_file_hash(path)
    add_category_video(category_id, path, file_hash)
    await message.answer(f"✅ ВИДЕО ДОБАВЛЕНО В КАТЕГОРИЮ {CATEGORIES[category_id]['name']}! МОЖЕТЕ ОТПРАВИТЬ ЕЩЕ ИЛИ НАЖМИТЕ ❌ ОТМЕНА.", reply_markup=get_cancel_kb())

@dp.message(StateFilter(AddCategoryVideo.waiting_video))
async def add_category_video_invalid(message: types.Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await admin_panel_entry(message, state)
    else:
        await message.answer("❌ ОТПРАВЬТЕ ВИДЕО!")

@dp.message(F.text == "💰 Изменить цену", lambda m: is_admin(m.from_user.id) or has_moderator_permission(m.from_user.id, "change_price"))
async def change_price_menu(message: types.Message, state: FSMContext):
    buttons = []
    for diam in [10, 20, 30, 40, 50, 100]:
        buttons.append([InlineKeyboardButton(text=f"{diam}💎", callback_data=f"edit_price_{diam}")])
    buttons.append([InlineKeyboardButton(text="⭐ Premium", callback_data="edit_price_premium")])
    buttons.append([InlineKeyboardButton(text="🔒 Приватный канал", callback_data="edit_price_channel")])
    buttons.append([InlineKeyboardButton(text="📂 КАТЕГОРИИ", callback_data="edit_category_prices")])
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    await message.answer("💰 ВЫБЕРИТЕ ПОЗИЦИЮ ДЛЯ ИЗМЕНЕНИЯ ЦЕНЫ:", reply_markup=kb)
    await state.set_state(ChangePrice.item)

@dp.callback_query(F.data == "edit_category_prices")
async def edit_category_prices(callback: types.CallbackQuery, state: FSMContext):
    buttons = []
    for cat_id, cat_info in CATEGORIES.items():
        buttons.append([InlineKeyboardButton(text=cat_info["name"], callback_data=f"edit_category_{cat_id}")])
    buttons.append([InlineKeyboardButton(text="❌ НАЗАД", callback_data="cancel_price_edit")])
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    await callback.answer()
    await callback.message.answer("📂 ВЫБЕРИТЕ КАТЕГОРИЮ ДЛЯ ИЗМЕНЕНИЯ ЦЕН:", reply_markup=kb)

@dp.callback_query(F.data.startswith("edit_category_"))
async def edit_category_currency(callback: types.CallbackQuery, state: FSMContext):
    category_id = callback.data.split("_")[2]
    await state.update_data(category_id=category_id)
    buttons = [
        [InlineKeyboardButton(text="💰 РУБЛИ", callback_data=f"cat_currency_rub_{category_id}")],
        [InlineKeyboardButton(text="⭐ ЗВЕЗДЫ", callback_data=f"cat_currency_stars_{category_id}")],
        [InlineKeyboardButton(text="🪙 КРИПТОВАЛЮТА (USDT)", callback_data=f"cat_currency_usdt_{category_id}")],
        [InlineKeyboardButton(text="❌ ОТМЕНА", callback_data="cancel_price_edit")]
    ]
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    await callback.answer()
    await callback.message.answer(f"💰 ВЫБЕРИТЕ ВАЛЮТУ ДЛЯ КАТЕГОРИИ {CATEGORIES[category_id]['name']}:", reply_markup=kb)

@dp.callback_query(F.data.startswith("cat_currency_"))
async def edit_category_price_value(callback: types.CallbackQuery, state: FSMContext):
    parts = callback.data.split("_")
    currency = parts[2]
    category_id = parts[3]
    await state.update_data(category_id=category_id, currency=currency)
    await callback.answer()
    currency_names = {'rub': 'РУБЛЯХ', 'stars': 'ЗВЕЗДАХ', 'usdt': 'USDT'}
    current_price = get_category_price(category_id, currency)
    await callback.message.answer(f"📝 ТЕКУЩАЯ ЦЕНА: {current_price} {currency_names[currency]}\n\nВВЕДИТЕ НОВУЮ ЦЕНУ:", reply_markup=get_cancel_kb())
    await state.set_state(ChangeCategoryPrice.waiting_price)

@dp.message(StateFilter(ChangeCategoryPrice.waiting_price))
async def save_category_price(message: types.Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await admin_panel_entry(message, state)
        return
    data = await state.get_data()
    category_id = data.get('category_id')
    currency = data.get('currency')
    if not category_id or not currency:
        await state.clear()
        await admin_panel_entry(message, state)
        return
    try:
        if currency == 'usdt':
            value = float(message.text.strip())
        else:
            value = int(message.text.strip())
        if value <= 0:
            await message.answer("❌ ЦЕНА ДОЛЖНА БЫТЬ БОЛЬШЕ 0!")
            return
        set_category_price(category_id, currency, value)
        await message.answer(f"✅ ЦЕНА ДЛЯ КАТЕГОРИИ {CATEGORIES[category_id]['name']} В {currency.upper()} ОБНОВЛЕНА: {value}", reply_markup=get_admin_kb())
        await state.clear()
    except ValueError:
        await message.answer("❌ ВВЕДИТЕ ЧИСЛО (ДЛЯ USDT МОЖНО С ТОЧКОЙ)!")

@dp.callback_query(F.data.startswith("edit_price_"))
async def edit_price_selected(callback: types.CallbackQuery, state: FSMContext):
    item = callback.data.replace("edit_price_", "")
    await state.update_data(price_item=item)
    buttons = [
        [InlineKeyboardButton(text="💰 РУБЛИ", callback_data=f"currency_rub_{item}")],
        [InlineKeyboardButton(text="⭐ ЗВЕЗДЫ", callback_data=f"currency_stars_{item}")],
        [InlineKeyboardButton(text="🪙 КРИПТОВАЛЮТА (USDT)", callback_data=f"currency_crypto_{item}")],
        [InlineKeyboardButton(text="❌ ОТМЕНА", callback_data="cancel_price_edit")]
    ]
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    await callback.answer()
    await callback.message.answer(f"💰 ВЫБЕРИТЕ ВАЛЮТУ ДЛЯ ИЗМЕНЕНИЯ ЦЕНЫ:", reply_markup=kb)
    await state.set_state(ChangePrice.currency)

@dp.callback_query(F.data.startswith("currency_"))
async def price_currency_selected(callback: types.CallbackQuery, state: FSMContext):
    parts = callback.data.split("_")
    currency = parts[1]
    item = parts[2]
    await state.update_data(price_currency=currency, price_item=item)
    await callback.answer()
    currency_names = {'rub': 'РУБЛЯХ', 'stars': 'ЗВЕЗДАХ', 'crypto': 'USDT (КРИПТОВАЛЮТА)'}
    await callback.message.answer(f"📝 ВВЕДИТЕ НОВУЮ ЦЕНУ В {currency_names.get(currency, currency.upper())}:", reply_markup=get_cancel_kb())
    await state.set_state(ChangePrice.val)

@dp.message(StateFilter(ChangePrice.val))
async def price_value_save(message: types.Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await admin_panel_entry(message, state)
        return
    try:
        data = await state.get_data()
        item = data['price_item']
        currency = data['price_currency']
        if currency == 'rub':
            value = int(message.text.strip())
            if value <= 0:
                await message.answer("❌ ЦЕНА ДОЛЖНА БЫТЬ БОЛЬШЕ 0!")
                return
            if item == 'premium':
                set_setting('premium_price', str(value))
            elif item == 'channel':
                set_setting('private_channel_price', str(value))
            else:
                diam = int(item)
                set_setting(f'price_{diam}', str(value))
            await message.answer(f"✅ ЦЕНА В РУБЛЯХ ОБНОВЛЕНА: {value}{CURRENCY_SYMBOL}", reply_markup=get_admin_kb())
        elif currency == 'stars':
            value = int(message.text.strip())
            if value <= 0:
                await message.answer("❌ ЦЕНА ДОЛЖНА БЫТЬ БОЛЬШЕ 0!")
                return
            if item == 'premium':
                set_setting('stars_premium_price', str(value))
            elif item == 'channel':
                set_setting('stars_channel_price', str(value))
            else:
                diam = int(item)
                set_setting(f'stars_price_{diam}', str(value))
            await message.answer(f"✅ ЦЕНА В ЗВЕЗДАХ ОБНОВЛЕНА: {value}{STARS_SYMBOL}", reply_markup=get_admin_kb())
        elif currency == 'crypto':
            value = float(message.text.strip())
            if value <= 0:
                await message.answer("❌ ЦЕНА ДОЛЖНА БЫТЬ БОЛЬШЕ 0!")
                return
            if item == 'premium':
                set_setting('crypto_premium_price', str(value))
            elif item == 'channel':
                set_setting('crypto_channel_price', str(value))
            else:
                diam = int(item)
                set_setting(f'crypto_price_{diam}', str(value))
            await message.answer(f"✅ ЦЕНА В USDT ОБНОВЛЕНА: {value:.2f} USDT", reply_markup=get_admin_kb())
        await state.clear()
    except ValueError:
        await message.answer("❌ ВВЕДИТЕ ЧИСЛО (ДЛЯ USDT МОЖНО С ТОЧКОЙ)!")
    except Exception as e:
        await message.answer(f"❌ ОШИБКА: {e}")

@dp.callback_query(F.data == "cancel_price_edit")
async def cancel_price_edit(callback: types.CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.answer("❌ ОТМЕНЕНО")
    await callback.message.delete()
    await admin_panel_entry(callback.message, None)

@dp.message(F.text == "💳 Реквизиты", lambda m: is_admin(m.from_user.id) or has_moderator_permission(m.from_user.id, "card_details"))
async def card_menu(message: types.Message, state: FSMContext):
    await message.answer(f"💳 ТЕКУЩИЕ РЕКВИЗИТЫ:\n\nКАРТА: {get_card_number()}\nВЛАДЕЛЕЦ: {get_card_holder()}\n\nВВЕДИТЕ НОВЫЙ НОМЕР КАРТЫ:", reply_markup=get_cancel_kb())
    await state.set_state(ChangeCard.num)

@dp.message(StateFilter(ChangeCard.num))
async def card_num(message: types.Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await admin_panel_entry(message, state)
        return
    await state.update_data(card_num=message.text.strip())
    await message.answer("ВВЕДИТЕ ИМЯ ВЛАДЕЛЬЦА КАРТЫ:")
    await state.set_state(ChangeCard.holder)

@dp.message(StateFilter(ChangeCard.holder))
async def card_holder(message: types.Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await admin_panel_entry(message, state)
        return
    data = await state.get_data()
    set_setting('card_number', data['card_num'])
    set_setting('card_holder', message.text.strip())
    await message.answer("✅ РЕКВИЗИТЫ ОБНОВЛЕНЫ!", reply_markup=get_admin_kb())
    await state.clear()

@dp.message(F.text == "💰 Запросы на оплату", lambda m: is_admin(m.from_user.id) or has_moderator_permission(m.from_user.id, "payment_requests"))
async def pending_payments_admin(message: types.Message):
    payments = get_pending_payments()
    if not payments:
        await message.answer("💰 НЕТ ЗАПРОСОВ НА ОПЛАТУ")
        return
    for pid, user_id, diamonds, photo, payment_type, payment_method, extra_json, created_at in payments:
        if payment_type == 'diamonds':
            text = f"🆔 #{pid}\n👤 ID: {user_id}\n💎 АЛМАЗЫ: {diamonds}\n💳 МЕТОД: {payment_method}\n📅 {created_at[:16]}"
        elif payment_type == 'premium':
            text = f"🆔 #{pid}\n👤 ID: {user_id}\n⭐ PREMIUM\n💳 МЕТОД: {payment_method}\n📅 {created_at[:16]}"
        elif payment_type == 'channel':
            text = f"🆔 #{pid}\n👤 ID: {user_id}\n🔒 ПРИВАТНЫЙ КАНАЛ\n💳 МЕТОД: {payment_method}\n📅 {created_at[:16]}"
        elif payment_type == 'category':
            extra = json.loads(extra_json) if extra_json else {}
            cat_id = extra.get('category_id', 'unknown')
            cat_name = CATEGORIES.get(cat_id, {}).get('name', cat_id)
            text = f"🆔 #{pid}\n👤 ID: {user_id}\n📂 КАТЕГОРИЯ: {cat_name}\n💳 МЕТОД: {payment_method}\n📅 {created_at[:16]}"
        else:
            text = f"🆔 #{pid}\n👤 ID: {user_id}\n📦 ТИП: {payment_type}\n💳 МЕТОД: {payment_method}\n📅 {created_at[:16]}"
        buttons = [[InlineKeyboardButton(text="✅ ПОДТВЕРДИТЬ", callback_data=f"apppay_{pid}", style="success"), InlineKeyboardButton(text="❌ ОТКЛОНИТЬ", callback_data=f"rejpay_{pid}", style="danger")]]
        kb = InlineKeyboardMarkup(inline_keyboard=buttons)
        if photo:
            await message.answer_photo(photo, caption=text, reply_markup=kb)
        else:
            await message.answer(text, reply_markup=kb)
        await asyncio.sleep(0.3)

@dp.callback_query(F.data.startswith("apppay_"))
async def approve_payment_cb(callback: types.CallbackQuery):
    payment_id = int(callback.data.split("_")[1])
    info = get_payment_info(payment_id)
    if not info:
        await callback.answer("❌ ЗАПРОС НЕ НАЙДЕН")
        return
    user_id, diamonds, payment_type, payment_method, extra_json = info
    
    if payment_type == 'diamonds':
        update_diamonds(user_id, diamonds)
        await callback.bot.send_message(user_id, f"✅✅✅ ОПЛАТА ПОДТВЕРЖДЕНА! ✅✅✅\n\n💎 ПОЛУЧЕНО: {diamonds}💎\n💰 ТЕКУЩИЙ БАЛАНС: {get_diamonds(user_id)}💎\n\n🎉 СПАСИБО ЗА ПОКУПКУ!")
        await callback.message.answer(f"✅ ЗАПРОС #{payment_id} ПОДТВЕРЖДЕН И УДАЛЕН!\n💎 ПОЛЬЗОВАТЕЛЬ ПОЛУЧИЛ {diamonds}💎")
        
    elif payment_type == 'premium':
        set_premium(user_id, SUBSCRIPTION_DAYS)
        await callback.bot.send_message(user_id, f"✅✅✅ ОПЛАТА ПОДТВЕРЖДЕНА! ✅✅✅\n\n👑 VIP СТАТУС АКТИВИРОВАН НА {SUBSCRIPTION_DAYS} ДНЕЙ!\n\n🎉 ТЕПЕРЬ ВАМ ДОСТУПНА КАТЕГОРИЯ «ОБЩИЙ ПАК» БЕСПЛАТНО!")
        await callback.message.answer(f"✅ ЗАПРОС #{payment_id} ПОДТВЕРЖДЕН И УДАЛЕН!\n⭐ ПОЛЬЗОВАТЕЛЬ ПОЛУЧИЛ PREMIUM НА {SUBSCRIPTION_DAYS} ДНЕЙ")
        
    elif payment_type == 'channel':
        await callback.bot.send_message(user_id, f"✅✅✅ ОПЛАТА ПОДТВЕРЖДЕНА! ✅✅✅\n\n🔒 ВАМ ОТКРЫТ ДОСТУП В ПРИВАТНЫЙ КАНАЛ НА {SUBSCRIPTION_DAYS} ДНЕЙ!\n\n🔗 ССЫЛКА НА КАНАЛ: {CHANNEL_LINK}\n\n🎉 ПРИЯТНОГО ПРОСМОТРА!")
        await callback.message.answer(f"✅ ЗАПРОС #{payment_id} ПОДТВЕРЖДЕН И УДАЛЕН!\n🔒 ПОЛЬЗОВАТЕЛЬ ПОЛУЧИЛ ДОСТУП В ПРИВАТНЫЙ КАНАЛ")
        
    elif payment_type == 'category':
        extra = json.loads(extra_json) if extra_json else {}
        category_id = extra.get('category_id')
        if category_id:
            await send_category_content(user_id, category_id, is_vip_free=False)
            category_name = CATEGORIES.get(category_id, {}).get('name', category_id)
            await callback.message.answer(f"✅ ЗАПРОС #{payment_id} ПОДТВЕРЖДЕН И УДАЛЕН!\n📦 ПОЛЬЗОВАТЕЛЬ ПОЛУЧИЛ ПАК: {category_name}")
        else:
            await callback.bot.send_message(user_id, "❌ ОШИБКА: категория не найдена!")
            await callback.message.answer(f"❌ ЗАПРОС #{payment_id} ОШИБКА: категория не найдена")
    
    approve_payment(payment_id)
    delete_payment(payment_id)
    await callback.answer()
    await callback.message.delete()

@dp.callback_query(F.data.startswith("rejpay_"))
async def reject_payment_cb(callback: types.CallbackQuery):
    payment_id = int(callback.data.split("_")[1])
    info = get_payment_info(payment_id)
    if info:
        user_id = info[0]
        try:
            await callback.bot.send_message(user_id, "❌ ВАШ ПЛАТЕЖ ОТКЛОНЕН. ПРОВЕРЬТЕ ПРАВИЛЬНОСТЬ ЧЕКА И ОТПРАВЬТЕ СНОВА.")
        except:
            pass
    reject_payment(payment_id)
    delete_payment(payment_id)
    await callback.answer()
    await callback.message.delete()
    await callback.message.answer(f"❌ ЗАПРОС #{payment_id} ОТКЛОНЕН И УДАЛЕН!")

@dp.message(F.text == "🖼️ Сменить медиа", lambda m: is_admin(m.from_user.id) or has_moderator_permission(m.from_user.id, "change_media"))
async def change_media_menu(message: types.Message):
    buttons = []
    for section in ['welcome', 'buy', 'vip', 'profile', 'support']:
        photo_path = get_setting(f'photo_{section}')
        video_path = get_setting(f'video_{section}')
        photo_status = "✅" if photo_path and os.path.exists(photo_path) else "❌"
        video_status = "✅" if video_path and os.path.exists(video_path) else "❌"
        buttons.append([InlineKeyboardButton(text=f"📸 ФОТО {section} {photo_status}", callback_data=f"media_change_photo_{section}")])
        buttons.append([InlineKeyboardButton(text=f"🎥 ВИДЕО {section} {video_status}", callback_data=f"media_change_video_{section}")])
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    await message.answer("🖼️ СМЕНА МЕДИА\n✅ - УСТАНОВЛЕНО, ❌ - НЕТ", reply_markup=kb)

@dp.callback_query(F.data.startswith("media_change_"))
async def media_type_selected(callback: types.CallbackQuery, state: FSMContext):
    parts = callback.data.split("_")
    if len(parts) != 4:
        await callback.answer("Ошибка!")
        return
    media_type = parts[2]
    section = parts[3]
    await state.update_data(media_type=media_type, section=section)
    await callback.answer()
    await callback.message.answer(f"📤 ОТПРАВЬТЕ {media_type.upper()} ДЛЯ РАЗДЕЛА '{section}':", reply_markup=get_cancel_kb())
    await state.set_state(ChangeMedia.waiting)

@dp.message(StateFilter(ChangeMedia.waiting), F.video | F.photo)
async def media_received(message: types.Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await admin_panel_entry(message, state)
        return
    data = await state.get_data()
    media_type = data['media_type']
    section = data['section']
    old_key = f'{media_type}_{section}'
    old_path = get_setting(old_key)
    if old_path and os.path.exists(old_path) and old_path != WELCOME_PHOTO_PATH:
        try:
            os.remove(old_path)
            logger.info(f"Старый файл удален: {old_path}")
        except Exception as e:
            logger.error(f"Ошибка удаления старого файла {old_path}: {e}")
    if message.video:
        file_id = message.video.file_id
        file_type = 'video'
    elif message.photo:
        file_id = message.photo[-1].file_id
        file_type = 'photo'
    else:
        await message.answer("❌ ОТПРАВЬТЕ ФОТО ИЛИ ВИДЕО!")
        return
    path = await download_media(file_id, file_type, menu_key=f"{media_type}_{section}")
    set_setting(old_key, path)
    await message.answer(f"✅ МЕДИА ДЛЯ РАЗДЕЛА '{section}' СОХРАНЕНО!\n📁 Путь: {path}", reply_markup=get_admin_kb())
    await state.clear()

@dp.message(StateFilter(ChangeMedia.waiting))
async def media_invalid(message: types.Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await admin_panel_entry(message, state)
    else:
        await message.answer("❌ ОТПРАВЬТЕ ФОТО ИЛИ ВИДЕО!")

def create_safe_backup() -> str:
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = f"{BACKUP_DIR}/backup_{timestamp}.db"
    try:
        source = sqlite3.connect("westvideo.db", timeout=30.0)
        source.execute("PRAGMA journal_mode=WAL")
        dest = sqlite3.connect(backup_path, timeout=30.0)
        source.backup(dest)
        source.close()
        dest.close()
        logger.info(f"✅ Бэкап создан: {backup_path}")
        return backup_path
    except Exception as e:
        logger.error(f"❌ Ошибка создания бэкапа: {e}")
        return None

@dp.message(F.text == "💾 Бэкап", lambda m: is_admin(m.from_user.id) or has_moderator_permission(m.from_user.id, "backup"))
async def backup_menu_admin(message: types.Message):
    buttons = [
        [InlineKeyboardButton(text="💾 СОЗДАТЬ БЭКАП БД", callback_data="backup_create")],
        [InlineKeyboardButton(text="📦 СКАЧАТЬ ТЕКУЩУЮ БД", callback_data="backup_db")],
        [InlineKeyboardButton(text="🔑 БЭКАП ТОКЕНОВ (TXT)", callback_data="backup_tokens_txt")],
        [InlineKeyboardButton(text="❌ ЗАКРЫТЬ", callback_data="close_backup_menu")]
    ]
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    await message.answer("💾 СИСТЕМА БЭКАПА\n\nВыберите действие:", reply_markup=kb)

@dp.callback_query(F.data == "backup_create")
async def backup_create(callback: types.CallbackQuery):
    await callback.answer("⏳ СОЗДАЮ БЭКАП...")
    backup_path = create_safe_backup()
    if backup_path and os.path.exists(backup_path):
        try:
            with open(backup_path, 'rb') as f:
                await callback.message.answer_document(
                    BufferedInputFile(f.read(), filename=f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"),
                    caption=f"📦 Бэкап БД\n🕐 {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}"
                )
        except Exception as e:
            logger.error(f"Ошибка отправки бэкапа: {e}")
            await callback.message.answer(f"❌ Ошибка отправки файла: {e}")
        
        try:
            os.remove(backup_path)
        except:
            pass
    else:
        await callback.message.answer("❌ Ошибка создания бэкапа!")
    
    try:
        await callback.message.delete()
    except:
        pass
    
    await admin_panel_entry(callback.message, None)

@dp.callback_query(F.data == "backup_db")
async def backup_db(callback: types.CallbackQuery):
    await callback.answer("⏳ ПОДГОТАВЛИВАЮ ФАЙЛ...")
    
    temp_backup = create_safe_backup()
    
    if temp_backup and os.path.exists(temp_backup):
        try:
            with open(temp_backup, 'rb') as f:
                await callback.message.answer_document(
                    BufferedInputFile(f.read(), filename=f"westvideo_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"),
                    caption=f"📁 Бэкап базы данных\n📅 {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}"
                )
        except Exception as e:
            logger.error(f"Ошибка отправки бэкапа БД: {e}")
            await callback.message.answer(f"❌ Ошибка отправки файла: {e}")
        
        try:
            os.remove(temp_backup)
        except:
            pass
    else:
        await callback.message.answer("❌ Не удалось создать бэкап!")
    
    try:
        await callback.message.delete()
    except:
        pass
    
    await admin_panel_entry(callback.message, None)

@dp.callback_query(F.data == "backup_tokens_txt")
async def backup_tokens_txt(callback: types.CallbackQuery):
    await callback.answer("⏳ ФОРМИРУЮ ФАЙЛ...")
    
    tokens = get_all_used_tokens()
    content = "=== БЭКАП ТОКЕНОВ ===\nДата: " + datetime.now().strftime('%Y-%m-%d %H:%M:%S') + "\n" + "="*50 + "\n\n"
    
    for token, bot_username, user_id, used_at, username, display_name in tokens:
        user_name = display_name or username or str(user_id)
        content += f"ID: {user_id}\nИмя: {user_name}\nТокен: {token}\nБот: {bot_username or '❌'}\nДата: {used_at}\n" + "-"*40 + "\n"
    
    filename = f"tokens_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    filepath = f"{BACKUP_DIR}/{filename}"
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    
    try:
        with open(filepath, 'rb') as f:
            await callback.message.answer_document(
                BufferedInputFile(f.read(), filename=filename),
                caption=f"🔑 Бэкап токенов\n📅 {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}\n📊 Всего: {len(tokens)}"
            )
    except Exception as e:
        logger.error(f"Ошибка отправки бэкапа токенов: {e}")
        await callback.message.answer(f"❌ Ошибка отправки файла: {e}")
    
    try:
        os.remove(filepath)
    except:
        pass
    
    try:
        await callback.message.delete()
    except:
        pass
    
    await admin_panel_entry(callback.message, None)

@dp.callback_query(F.data == "close_backup_menu")
async def close_backup_menu(callback: types.CallbackQuery):
    await callback.answer()
    await callback.message.delete()
    await admin_panel_entry(callback.message, None)

@dp.message(F.text == "📨 Рассылка", lambda m: is_admin(m.from_user.id) or has_moderator_permission(m.from_user.id, "broadcast"))
async def broadcast_start(message: types.Message, state: FSMContext):
    await message.answer(
        "📨 ВВЕДИТЕ ТЕКСТ ДЛЯ РАССЫЛКИ\n\n"
        "📌 Используйте HTML-теги для форматирования:\n"
        "<b>жирный</b>, <i>курсив</i>, <u>подчёркнутый</u>\n\n"
        "ИЛИ используйте Markdown (автоматически конвертируется):\n"
        "**жирный**, *курсив*, __подчёркнутый__\n\n"
        "📎 Можно приложить фото (будет отправлено с текстом)",
        reply_markup=get_cancel_kb()
    )
    await state.set_state(Broadcast.waiting)

@dp.message(StateFilter(Broadcast.waiting))
async def broadcast_preview(message: types.Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await admin_panel_entry(message, state)
        return
    broadcast_text = message.text if message.text else message.caption
    broadcast_photo = message.photo[-1].file_id if message.photo else None
    await state.update_data(broadcast_text=broadcast_text, broadcast_photo=broadcast_photo)
    buttons = [[InlineKeyboardButton(text="✅ ОТПРАВИТЬ", callback_data="confirm_broadcast", style="success"), InlineKeyboardButton(text="❌ ОТМЕНА", callback_data="cancel_broadcast", style="danger")]]
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    if broadcast_photo:
        preview_msg = await message.answer_photo(broadcast_photo, caption=f"📨 ПРЕВЬЮ РАССЫЛКИ:\n\n{broadcast_text}", reply_markup=kb)
    else:
        preview_msg = await message.answer(f"📨 ПРЕВЬЮ РАССЫЛКИ:\n\n{broadcast_text}", reply_markup=kb)
    await state.update_data(preview_msg_id=preview_msg.message_id)
    await state.set_state(Broadcast.confirm)

@dp.callback_query(F.data == "confirm_broadcast")
async def broadcast_confirm(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    text = data.get('broadcast_text')
    photo = data.get('broadcast_photo')
    preview_msg_id = data.get('preview_msg_id')
    
    text = markdown_to_html(text)
    text = parse_formatting(text)
    
    if preview_msg_id:
        try:
            await callback.bot.delete_message(callback.message.chat.id, preview_msg_id)
        except:
            pass
    
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT user_id FROM users WHERE is_activated = 1")
        users = c.fetchall()
    
    total = len(users)
    if total == 0:
        await callback.message.answer("❌ НЕТ АКТИВИРОВАННЫХ ПОЛЬЗОВАТЕЛЕЙ ДЛЯ РАССЫЛКИ!")
        await state.clear()
        return
    
    status_msg = await callback.message.answer(
        f"📨 ЗАПУЩЕНА РАССЫЛКА\n\n"
        f"👥 Всего: {total}\n"
        f"📤 Отправлено: 0\n"
        f"❌ Ошибок: 0\n"
        f"📊 Прогресс: 0%\n\n"
        f"⚡ Статус: ВЫПОЛНЯЕТСЯ..."
    )
    
    sent = 0
    errors = 0
    batch_size = 50
    
    for i in range(0, total, batch_size):
        batch = users[i:i+batch_size]
        tasks = []
        for (user_id,) in batch:
            try:
                if photo:
                    task = asyncio.create_task(
                        callback.bot.send_photo(user_id, photo, caption=text, protect_content=True)
                    )
                else:
                    task = asyncio.create_task(
                        callback.bot.send_message(user_id, text, protect_content=True)
                    )
                tasks.append((user_id, task))
            except Exception as e:
                logger.error(f"Ошибка создания задачи для {user_id}: {e}")
                errors += 1
        
        for user_id, task in tasks:
            try:
                await task
                sent += 1
            except Exception as e:
                logger.error(f"Ошибка отправки пользователю {user_id}: {e}")
                errors += 1
        
        percent = int((i + len(batch)) / total * 100)
        try:
            await status_msg.edit_text(
                f"📨 РАССЫЛКА\n\n"
                f"👥 Всего: {total}\n"
                f"📤 Отправлено: {sent}\n"
                f"❌ Ошибок: {errors}\n"
                f"📊 Прогресс: {percent}%\n\n"
                f"⚡ Статус: {'ЗАВЕРШЕНО ✅' if i + len(batch) >= total else 'ВЫПОЛНЯЕТСЯ...'}"
            )
        except:
            pass
        await asyncio.sleep(0.1)
    
    try:
        await status_msg.edit_text(
            f"✅ РАССЫЛКА ЗАВЕРШЕНА!\n\n"
            f"👥 Всего: {total}\n"
            f"✅ Успешно: {sent}\n"
            f"❌ Ошибок: {errors}\n"
            f"📊 Успешность: {int(sent/total*100)}%\n\n"
            f"⚡ Время: {datetime.now().strftime('%H:%M:%S')}"
        )
    except:
        await callback.message.answer(
            f"✅ РАССЫЛКА ЗАВЕРШЕНА!\n\n"
            f"👥 {total} | ✅ {sent} | ❌ {errors}"
        )
    
    await state.clear()

@dp.callback_query(F.data == "cancel_broadcast")
async def broadcast_cancel(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer("❌ ОТМЕНЕНО")
    await callback.message.delete()
    data = await state.get_data()
    preview_msg_id = data.get('preview_msg_id')
    if preview_msg_id:
        try:
            await callback.bot.delete_message(callback.message.chat.id, preview_msg_id)
        except:
            pass
    await admin_panel_entry(callback.message, state)
    await state.clear()

@dp.message(F.text == "🔘 Проверка подписки", lambda m: is_admin(m.from_user.id) or has_moderator_permission(m.from_user.id, "subscription_check"))
async def subscription_settings_menu(message: types.Message, state: FSMContext):
    current = is_sub_check_enabled()
    channel = get_setting('subscription_channel') or ''
    channel2 = get_setting('subscription_channel2') or ''
    status = "ВКЛЮЧЕНА" if current else "ОТКЛЮЧЕНА"
    
    text = f"🔘 ПРОВЕРКА ПОДПИСКИ\n\n"
    text += f"📌 СТАТУС: {status}\n\n"
    text += f"📢 КАНАЛ №1: @{channel if channel else 'НЕ УСТАНОВЛЕН'}\n"
    text += f"📢 КАНАЛ №2: @{channel2 if channel2 else 'НЕ УСТАНОВЛЕН'}"
    
    buttons = [
        [InlineKeyboardButton(text="✅ ВКЛЮЧИТЬ" if not current else "❌ ВЫКЛЮЧИТЬ", callback_data="toggle_sub_check")],
        [InlineKeyboardButton(text="📝 СМЕНИТЬ КАНАЛ №1", callback_data="change_sub_channel_1")],
        [InlineKeyboardButton(text="📝 СМЕНИТЬ КАНАЛ №2", callback_data="change_sub_channel_2")],
        [InlineKeyboardButton(text="🗑 ОЧИСТИТЬ ВСЕ КАНАЛЫ", callback_data="clear_sub_channels", style="danger")],
        [InlineKeyboardButton(text="🔙 НАЗАД", callback_data="back_to_admin")]
    ]
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    await message.answer(text, reply_markup=kb)

@dp.callback_query(F.data == "toggle_sub_check")
async def toggle_sub_check(callback: types.CallbackQuery):
    current = is_sub_check_enabled()
    new_status = not current
    set_setting('subscription_check_enabled', '1' if new_status else '0')
    status_text = "ВКЛЮЧЕНА" if new_status else "ОТКЛЮЧЕНА"
    await callback.answer(f"✅ ПРОВЕРКА ПОДПИСКИ {status_text}!")
    await subscription_settings_menu(callback.message, None)

@dp.callback_query(F.data == "clear_sub_channels")
async def clear_sub_channels(callback: types.CallbackQuery):
    """Очищает все каналы для проверки подписки"""
    set_setting('subscription_channel', '')
    set_setting('subscription_channel_link', '')
    set_setting('subscription_channel2', '')
    set_setting('subscription_channel2_link', '')
    
    subscription_cache.clear()
    
    await callback.answer("🗑 ВСЕ КАНАЛЫ ОЧИЩЕНЫ!", show_alert=True)
    await subscription_settings_menu(callback.message, None)

@dp.callback_query(F.data.startswith("change_sub_channel_"))
async def change_sub_channel_start(callback: types.CallbackQuery, state: FSMContext):
    channel_num = callback.data.split("_")[3]
    await state.update_data(sub_channel_num=channel_num)
    await callback.answer()
    await callback.message.answer(
        f"📝 ВВЕДИТЕ USERNAME КАНАЛА №{channel_num}:\n\n"
        f"📌 Пример: legends_team_channel\n\n"
        f"⚠️ Бот должен быть добавлен в канал!",
        reply_markup=get_cancel_kb()
    )
    await state.set_state(SubscriptionSettings.waiting_channel)

@dp.message(StateFilter(SubscriptionSettings.waiting_channel))
async def save_sub_channel(message: types.Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await admin_panel_entry(message, state)
        return
    
    data = await state.get_data()
    channel_num = data.get('sub_channel_num', '1')
    raw = message.text.strip()
    
    channel = raw.replace('@', '')
    if 't.me/' in channel:
        channel = channel.split('t.me/')[-1].split('?')[0].rstrip('/')
    channel = channel.replace('@', '')
    
    if channel_num == '1':
        set_setting('subscription_channel', channel)
        set_setting('subscription_channel_link', f"https://t.me/{channel}")
    else:
        set_setting('subscription_channel2', channel)
        set_setting('subscription_channel2_link', f"https://t.me/{channel}")
    
    await message.answer(
        f"✅ КАНАЛ №{channel_num} СОХРАНЕН!\n"
        f"📌 @{channel}\n"
        f"🔗 https://t.me/{channel}",
        reply_markup=get_admin_kb()
    )
    await state.clear()
    await subscription_settings_menu(message, None)

@dp.message(F.text == "🔒 Приватный канал (админ)", lambda m: is_admin(m.from_user.id) or has_moderator_permission(m.from_user.id, "private_channel_admin"))
async def private_channel_admin(message: types.Message):
    price = get_setting('private_channel_price', as_int=True) or 175
    stars_price = get_stars_price('channel_price') or 200
    crypto_price = get_crypto_price('channel_price')
    buttons = [
        [InlineKeyboardButton(text="💰 ИЗМЕНИТЬ ЦЕНУ", callback_data="edit_price_channel")],
        [InlineKeyboardButton(text="🔗 ИЗМЕНИТЬ ССЫЛКУ", callback_data="ch_link")],
        [InlineKeyboardButton(text="📋 ЗАПРОСЫ НА ДОСТУП", callback_data="ch_requests")]
    ]
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    await message.answer(f"🔒 ПРИВАТНЫЙ КАНАЛ\n💰 ЦЕНА В РУБ: {price}{CURRENCY_SYMBOL}\n⭐ ЦЕНА В ЗВЕЗДАХ: {stars_price}{STARS_SYMBOL}\n🪙 ЦЕНА В USDT: {crypto_price:.2f} USDT\n🔗 ССЫЛКА: {CHANNEL_LINK}", reply_markup=kb)

@dp.callback_query(F.data == "ch_link")
async def change_channel_link(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    await callback.message.answer("🔗 ВВЕДИТЕ НОВУЮ ССЫЛКУ НА КАНАЛ:", reply_markup=get_cancel_kb())
    await state.set_state(PrivateChannelLink.waiting)

@dp.message(StateFilter(PrivateChannelLink.waiting))
async def save_channel_link(message: types.Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await admin_panel_entry(message, state)
        return
    global CHANNEL_LINK
    CHANNEL_LINK = message.text.strip()
    await message.answer("✅ ССЫЛКА СОХРАНЕНА!", reply_markup=get_admin_kb())
    await state.clear()

@dp.callback_query(F.data == "ch_requests")
async def channel_requests_list(callback: types.CallbackQuery):
    requests = get_channel_requests()
    if not requests:
        await callback.answer("НЕТ ЗАПРОСОВ НА ДОСТУП!")
        return
    for rid, user_id, created_at in requests:
        text = f"📨 ЗАПРОС #{rid}\n👤 ПОЛЬЗОВАТЕЛЬ: {user_id}\n📅 {created_at[:16]}"
        buttons = [[InlineKeyboardButton(text="✅ ВЫДАТЬ ДОСТУП", callback_data=f"appch_{rid}_{user_id}", style="success")]]
        kb = InlineKeyboardMarkup(inline_keyboard=buttons)
        await callback.message.answer(text, reply_markup=kb)
        await asyncio.sleep(0.3)

@dp.callback_query(F.data.startswith("appch_"))
async def approve_channel_request_cb(callback: types.CallbackQuery):
    parts = callback.data.split("_")
    rid = int(parts[1])
    user_id = int(parts[2])
    approve_channel_request(rid)
    await callback.answer()
    await callback.message.edit_text(f"✅ ЗАПРОС #{rid} ОДОБРЕН! ПОЛЬЗОВАТЕЛЬ ПОЛУЧИТ ССЫЛКУ.")
    await callback.bot.send_message(user_id, f"✅ ВАШ ЗАПРОС НА ДОСТУП В ПРИВАТНЫЙ КАНАЛ ОДОБРЕН!\n🔗 {CHANNEL_LINK}")

@dp.message(F.text == "🔍 Поиск пользователя", lambda m: is_admin(m.from_user.id) or has_moderator_permission(m.from_user.id, "search_user"))
async def search_user_start(message: types.Message, state: FSMContext):
    await message.answer("🔍 ВВЕДИТЕ ID ИЛИ @USERNAME:", reply_markup=get_cancel_kb())
    await state.set_state(SearchUser.waiting)

@dp.message(StateFilter(SearchUser.waiting))
async def search_user_process(message: types.Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await admin_panel_entry(message, state)
        return
    users = search_users(message.text.strip())
    if not users:
        return await message.answer("❌ ПОЛЬЗОВАТЕЛЬ НЕ НАЙДЕН")
    for user_id, username, display_name, diamonds, banned, premium in users:
        name = display_name or username or str(user_id)
        name = html.escape(name)
        is_banned_user, ban_reason, ban_until = is_user_banned(user_id)
        ban_status = "🚫 ЗАБАНЕН" if is_banned_user else "✅ АКТИВЕН"
        status = (f"👤 {name}\n"
                  f"🆔 ID: {user_id}\n"
                  f"💎 АЛМАЗЫ: {diamonds}\n"
                  f"⭐ PREMIUM: {'✅ ДА' if premium else '❌ НЕТ'}\n"
                  f"🚫 СТАТУС: {ban_status}")
        if is_banned_user:
            status += f"\n📋 ПРИЧИНА БАНА: {ban_reason}"
            if ban_until:
                status += f"\n⏱ ДО: {ban_until[:16]}"
        buttons = [
            [InlineKeyboardButton(text="🔒 ЗАБАНИТЬ" if not is_banned_user else "🔓 РАЗБАНИТЬ", callback_data=f"userban_{user_id}", style="danger")],
            [InlineKeyboardButton(text="💎 ВЫДАТЬ АЛМАЗЫ", callback_data=f"userdiam_{user_id}")],
            [InlineKeyboardButton(text="⭐ PREMIUM" if not premium else "⭐ ЗАБРАТЬ PREMIUM", callback_data=f"userprem_{user_id}")],
            [InlineKeyboardButton(text="📨 НАПИСАТЬ ПОЛЬЗОВАТЕЛЮ", callback_data=f"write_user_{user_id}")]
        ]
        kb = InlineKeyboardMarkup(inline_keyboard=buttons)
        await message.answer(status, reply_markup=kb)
    await state.clear()

@dp.callback_query(F.data.startswith("userban_"))
async def user_ban_cb(callback: types.CallbackQuery):
    user_id = int(callback.data.split("_")[1])
    if user_id == callback.from_user.id:
        await callback.answer("❌ НЕЛЬЗЯ ЗАБАНИТЬ САМОГО СЕБЯ!", show_alert=True)
        return
    is_banned_user, ban_reason, _ = is_user_banned(user_id)
    if is_banned_user:
        unban_user_full(user_id)
        await callback.answer("✅ ПОЛЬЗОВАТЕЛЬ РАЗБАНЕН")
        await callback.message.edit_text(f"✅ ПОЛЬЗОВАТЕЛЬ {user_id} РАЗБАНЕН")
        await callback.bot.send_message(user_id, "✅ АДМИНИСТРАТОР СНЯЛ С ВАС БАН!")
    else:
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="1 ЧАС", callback_data=f"bannew_{user_id}_1h")],
            [InlineKeyboardButton(text="1 ДЕНЬ", callback_data=f"bannew_{user_id}_1d")],
            [InlineKeyboardButton(text="3 ДНЯ", callback_data=f"bannew_{user_id}_3d")],
            [InlineKeyboardButton(text="7 ДНЕЙ", callback_data=f"bannew_{user_id}_7d")],
            [InlineKeyboardButton(text="30 ДНЕЙ", callback_data=f"bannew_{user_id}_30d")],
            [InlineKeyboardButton(text="90 ДНЕЙ", callback_data=f"bannew_{user_id}_90d")],
            [InlineKeyboardButton(text="♾ НАВСЕГДА", callback_data=f"bannew_{user_id}_forever")],
            [InlineKeyboardButton(text="❌ ОТМЕНА", callback_data="cancel_ban")]
        ])
        await callback.message.answer(f"📅 ВЫБЕРИТЕ СРОК БАНА ДЛЯ {user_id}:", reply_markup=kb)

@dp.callback_query(F.data.startswith("bannew_"))
async def ban_new_user(callback: types.CallbackQuery, state: FSMContext):
    parts = callback.data.split("_")
    user_id = int(parts[1])
    duration = parts[2]
    days_map = {'1h': 0.04, '1d': 1, '3d': 3, '7d': 7, '30d': 30, '90d': 90, 'forever': 0}
    days = days_map.get(duration, 0)
    await state.update_data(ban_user_id=user_id, ban_days=days)
    await callback.answer()
    await callback.message.answer(f"📝 ВВЕДИТЕ ПРИЧИНУ БАНА ДЛЯ ПОЛЬЗОВАТЕЛЯ {user_id}:", reply_markup=get_cancel_kb())
    await state.set_state(BanUserState.waiting_reason)

@dp.message(StateFilter(BanUserState.waiting_reason))
async def ban_reason_full(message: types.Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await admin_panel_entry(message, state)
        return
    data = await state.get_data()
    user_id = data.get('ban_user_id')
    days = data.get('ban_days')
    reason = message.text.strip()
    if user_id == message.from_user.id:
        await message.answer("❌ НЕЛЬЗЯ ЗАБАНИТЬ САМОГО СЕБЯ!", reply_markup=get_admin_kb())
        await state.clear()
        return
    if days == 0.04:
        ban_until = (datetime.now() + timedelta(hours=1)).isoformat()
        duration_text = "1 ЧАС"
    elif days == 0:
        ban_until = None
        duration_text = "НАВСЕГДА"
    else:
        ban_until = (datetime.now() + timedelta(days=days)).isoformat()
        duration_text = f"{int(days)} ДНЕЙ"
    ban_user_full(user_id, reason, message.from_user.id, 0 if days == 0.04 else days)
    await message.answer(f"✅ ПОЛЬЗОВАТЕЛЬ {user_id} ЗАБАНЕН {duration_text}!\nПРИЧИНА: {reason}", reply_markup=get_admin_kb())
    if ban_until:
        await message.bot.send_message(user_id, f"🚫 ВЫ ЗАБАНЕНЫ {duration_text}!\n\nПРИЧИНА: {reason}\n\n👨‍⚖️ ДЛЯ ОБЖАЛОВАНИЯ НАЖМИТЕ «АППЕЛЯЦИЯ» В ГЛАВНОМ МЕНЮ")
    else:
        await message.bot.send_message(user_id, f"🚫 ВЫ ЗАБАНЕНЫ НАВСЕГДА!\n\nПРИЧИНА: {reason}\n\n👨‍⚖️ ДЛЯ ОБЖАЛОВАНИЯ НАЖМИТЕ «АППЕЛЯЦИЯ» В ГЛАВНОМ МЕНЮ")
    await state.clear()

@dp.callback_query(F.data.startswith("userdiam_"))
async def user_diam_cb(callback: types.CallbackQuery, state: FSMContext):
    user_id = int(callback.data.split("_")[1])
    await state.update_data(give_uid=user_id)
    await callback.answer()
    await callback.message.answer(f"💰 ВВЕДИТЕ КОЛИЧЕСТВО АЛМАЗОВ ДЛЯ ПОЛЬЗОВАТЕЛЯ {user_id}:", reply_markup=get_cancel_kb())
    await state.set_state(GiveDiamonds.waiting_amount)

@dp.callback_query(F.data.startswith("userprem_"))
async def user_prem_cb(callback: types.CallbackQuery, state: FSMContext):
    user_id = int(callback.data.split("_")[1])
    await state.update_data(premium_uid=user_id)
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="7 ДНЕЙ", callback_data=f"prem_{user_id}_7"), InlineKeyboardButton(text="14 ДНЕЙ", callback_data=f"prem_{user_id}_14")],
        [InlineKeyboardButton(text="30 ДНЕЙ", callback_data=f"prem_{user_id}_30"), InlineKeyboardButton(text="90 ДНЕЙ", callback_data=f"prem_{user_id}_90")],
        [InlineKeyboardButton(text="365 ДНЕЙ", callback_data=f"prem_{user_id}_365"), InlineKeyboardButton(text="НАВСЕГДА", callback_data=f"prem_{user_id}_0")],
        [InlineKeyboardButton(text="❌ ЗАБРАТЬ PREMIUM", callback_data=f"prem_remove_{user_id}", style="danger")],
        [InlineKeyboardButton(text="❌ ОТМЕНА", callback_data="cancel_user_prem")]
    ])
    await callback.message.answer(f"⭐ ВЫБЕРИТЕ СРОК PREMIUM ДЛЯ {user_id}:", reply_markup=kb)

@dp.callback_query(F.data.startswith("prem_") & ~F.data.startswith("prem_remove_"))
async def user_prem_days(callback: types.CallbackQuery):
    parts = callback.data.split("_")
    user_id = int(parts[1])
    days = int(parts[2])
    if days == 0:
        set_premium(user_id, 0)
        await callback.bot.send_message(user_id, "⭐ АДМИНИСТРАТОР ВЫДАЛ ВАМ PREMIUM НАВСЕГДА!")
    else:
        set_premium(user_id, days)
        await callback.bot.send_message(user_id, f"⭐ АДМИНИСТРАТОР ВЫДАЛ ВАМ PREMIUM НА {days} ДНЕЙ!")
    await callback.answer(f"✅ PREMIUM ВЫДАН НА {days} ДНЕЙ")
    await callback.message.edit_text(f"✅ PREMIUM ВЫДАН ПОЛЬЗОВАТЕЛЮ {user_id} НА {days} ДНЕЙ")

@dp.callback_query(F.data.startswith("prem_remove_"))
async def user_prem_remove(callback: types.CallbackQuery):
    user_id = int(callback.data.split("_")[2])
    remove_premium(user_id)
    await callback.bot.send_message(user_id, "❌ АДМИНИСТРАТОР ЗАБРАЛ У ВАС PREMIUM!")
    await callback.answer("✅ PREMIUM ЗАБРАН")
    await callback.message.edit_text(f"✅ PREMIUM ЗАБРАН У ПОЛЬЗОВАТЕЛЯ {user_id}")

@dp.callback_query(F.data == "cancel_user_prem")
async def cancel_user_prem(callback: types.CallbackQuery):
    await callback.answer("❌ ОТМЕНЕНО")
    await callback.message.delete()

@dp.message(F.text == "📸 Проверить задания", lambda m: is_admin(m.from_user.id) or has_moderator_permission(m.from_user.id, "check_tiktok"))
async def check_tiktok(message: types.Message):
    tasks = get_pending_tiktok()
    if not tasks:
        return await message.answer("📸 НЕТ ЗАДАНИЙ НА ПРОВЕРКУ")
    for task_id, user_id, screenshots, created_at in tasks:
        screens = json.loads(screenshots)
        media = MediaGroupBuilder(caption=f"📸 ЗАДАНИЕ #{task_id} | 👤 {user_id} | {created_at[:16]}")
        for fid in screens[:10]:
            media.add_photo(media=fid)
        await message.answer_media_group(media=media.build())
        buttons = [
            [InlineKeyboardButton(text=f"✅ ВЫДАТЬ {TIKTOK_REWARD}💎", callback_data=f"apptik_{task_id}_{user_id}", style="success")],
            [InlineKeyboardButton(text="❌ ОТКЛОНИТЬ", callback_data=f"rejtik_{task_id}", style="danger")]
        ]
        kb = InlineKeyboardMarkup(inline_keyboard=buttons)
        await message.answer(f"📌 ЗАДАНИЕ #{task_id}", reply_markup=kb)

@dp.callback_query(F.data.startswith("apptik_"))
async def approve_tiktok_cb(callback: types.CallbackQuery):
    parts = callback.data.split("_")
    task_id = int(parts[1])
    user_id = int(parts[2])
    approve_tiktok(task_id, user_id)
    log_admin_action(callback.from_user.id, "approve_tiktok", "task", str(task_id), f"User: {user_id}")
    await callback.answer()
    await callback.message.edit_text(f"✅ ЗАДАНИЕ #{task_id} ОДОБРЕНО! ПОЛЬЗОВАТЕЛЬ ПОЛУЧИЛ {TIKTOK_REWARD}💎")
    await callback.bot.send_message(user_id, f"✅ ВАШЕ TIKTOK ЗАДАНИЕ ОДОБРЕНО!\n💰 ВАМ НАЧИСЛЕНО +{TIKTOK_REWARD}💎!")
    
    await notify_all_staff_including_owner(
        f"✅ TikTok задание #{task_id} одобрено!\n"
        f"👤 Пользователь: {user_id}\n"
        f"💰 Начислено {TIKTOK_REWARD}💎"
    )

@dp.callback_query(F.data.startswith("rejtik_"))
async def reject_tiktok_cb(callback: types.CallbackQuery):
    task_id = int(callback.data.split("_")[1])
    reject_tiktok(task_id)
    await callback.answer()
    await callback.message.edit_text(f"❌ ЗАДАНИЕ #{task_id} ОТКЛОНЕНО")
    await notify_all_staff_including_owner(f"❌ TikTok задание #{task_id} отклонено!")

@dp.message(F.text == "📹 Проверить видео", lambda m: is_admin(m.from_user.id) or has_moderator_permission(m.from_user.id, "check_video_tasks"))
async def check_video_tasks(message: types.Message):
    tasks = get_pending_video_tasks()
    logger.info(f"📹 ПРОВЕРКА ВИДЕО-ЗАДАНИЙ: найдено {len(tasks)}")
    
    if not tasks:
        await message.answer("📹 НЕТ ВИДЕО-ЗАДАНИЙ НА ПРОВЕРКУ!")
        return
    
    for task_id, user_id, video_link, created_at in tasks:
        text = (
            f"📹 ВИДЕО-ЗАДАНИЕ #{task_id}\n\n"
            f"👤 ПОЛЬЗОВАТЕЛЬ: {user_id}\n"
            f"📅 ДАТА: {created_at[:16]}\n"
            f"🔗 ССЫЛКА: {video_link}\n\n"
            f"💰 НАГРАДА: 50-500💎 (зависит от просмотров)"
        )
        
        buttons = [
            [InlineKeyboardButton(text="✅ ВЫДАТЬ АЛМАЗЫ", callback_data=f"appvid_{task_id}_{user_id}", style="success")],
            [InlineKeyboardButton(text="❌ ОТКЛОНИТЬ", callback_data=f"rejvid_{task_id}", style="danger")]
        ]
        kb = InlineKeyboardMarkup(inline_keyboard=buttons)
        
        link_kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔗 ПЕРЕЙТИ ПО ССЫЛКЕ", url=video_link)]
        ])
        await message.answer(text, reply_markup=link_kb)
        await message.answer("👇 ВЫБЕРИТЕ ДЕЙСТВИЕ:", reply_markup=kb)
        await asyncio.sleep(0.3)

@dp.callback_query(F.data.startswith("appvid_"))
async def approve_video_task_cb(callback: types.CallbackQuery, state: FSMContext):
    parts = callback.data.split("_")
    task_id = int(parts[1])
    user_id = int(parts[2])
    
    await state.update_data(video_task_id=task_id, video_user_id=user_id)
    
    await callback.answer()
    await callback.message.answer(
        f"💰 ВВЕДИТЕ СУММУ НАГРАДЫ ДЛЯ ПОЛЬЗОВАТЕЛЯ {user_id} (ОТ 50 ДО 500):\n\n"
        f"📹 ЗАДАНИЕ #{task_id}\n"
        f"📊 СТАВКА: 50-500💎\n"
        f"💡 Сумма зависит от просмотров видео",
        reply_markup=get_cancel_kb()
    )
    await state.set_state(VideoAwardState.waiting)

@dp.message(StateFilter(VideoAwardState.waiting))
async def video_award_amount(message: types.Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await admin_panel_entry(message, state)
        return
    
    try:
        amount = int(message.text.strip())
        if amount < 50 or amount > 500:
            await message.answer("❌ СУММА ДОЛЖНА БЫТЬ ОТ 50 ДО 500!", reply_markup=get_cancel_kb())
            return
        
        data = await state.get_data()
        task_id = data.get('video_task_id')
        user_id = data.get('video_user_id')
        
        if not task_id or not user_id:
            await message.answer("❌ ОШИБКА! ПОВТОРИТЕ ПОПЫТКУ.", reply_markup=get_admin_kb())
            await state.clear()
            return
        
        with db_pool.get_connection() as conn:
            c = conn.cursor()
            c.execute("UPDATE video_tasks SET status = 'approved', approved_at = ?, diamonds_awarded = ? WHERE id = ?",
                      (datetime.now().isoformat(), amount, task_id))
        
        update_diamonds(user_id, amount)
        log_admin_action(message.from_user.id, "approve_video_task", "task", str(task_id), f"User: {user_id}, Amount: {amount}")
        
        await message.answer(
            f"✅ ВИДЕО-ЗАДАНИЕ #{task_id} ОДОБРЕНО!\n"
            f"👤 ПОЛЬЗОВАТЕЛЬ: {user_id}\n"
            f"💰 ВЫДАНО: {amount}💎",
            reply_markup=get_admin_kb()
        )
        
        await message.bot.send_message(
            user_id,
            f"✅ ВАШЕ ВИДЕО-ЗАДАНИЕ ОДОБРЕНО!\n\n"
            f"💰 ВАМ НАЧИСЛЕНО +{amount}💎!\n"
            f"🎉 СПАСИБО ЗА УЧАСТИЕ!\n\n"
            f"📊 ТЕКУЩИЙ БАЛАНС: {get_diamonds(user_id)}💎"
        )
        
        await notify_all_staff_including_owner(
            f"✅ Видео-задание #{task_id} одобрено!\n"
            f"👤 Пользователь: {user_id}\n"
            f"💰 Начислено {amount}💎"
        )
        
        logger.info(f"📹 Видео-задание #{task_id} одобрено администратором {message.from_user.id} на {amount}💎")
        await state.clear()
        
    except ValueError:
        await message.answer("❌ ВВЕДИТЕ ЧИСЛО ОТ 50 ДО 500!", reply_markup=get_cancel_kb())

@dp.callback_query(F.data.startswith("rejvid_"))
async def reject_video_task_cb(callback: types.CallbackQuery):
    task_id = int(callback.data.split("_")[1])
    
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("UPDATE video_tasks SET status = 'rejected' WHERE id = ?", (task_id,))
    
    await callback.answer()
    await callback.message.edit_text(f"❌ ВИДЕО-ЗАДАНИЕ #{task_id} ОТКЛОНЕНО")
    
    await notify_all_staff_including_owner(f"❌ Видео-задание #{task_id} отклонено!")
    
    logger.info(f"📹 Видео-задание #{task_id} отклонено администратором {callback.from_user.id}")

@dp.message(F.text == "🎁 Промокоды (админ)", lambda m: is_admin(m.from_user.id) or has_moderator_permission(m.from_user.id, "promo_admin"))
async def promo_admin_v2(message: types.Message):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="➕ СОЗДАТЬ НОВЫЙ ПРОМОКОД", callback_data="create_promo")],
        [InlineKeyboardButton(text="📋 ВСЕ ПРОМОКОДЫ", callback_data="list_promos")],
        [InlineKeyboardButton(text="🗑 УДАЛИТЬ ПРОМОКОД", callback_data="delete_promo")]
    ])
    await message.answer("🎁 УПРАВЛЕНИЕ ПРОМОКОДАМИ\n\n"
                         "💎 АЛМАЗЫ — выдача алмазов\n"
                         "⭐ PREMIUM — выдача подписки\n"
                         "📦 ПАК — выдача категории\n"
                         "🔒 КАНАЛ — выдача ссылки на канал",
                         reply_markup=kb)

@dp.callback_query(F.data == "create_promo")
async def create_promo_start(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💎 АЛМАЗЫ", callback_data="promo_type_diamonds")],
        [InlineKeyboardButton(text="⭐ PREMIUM", callback_data="promo_type_premium")],
        [InlineKeyboardButton(text="📦 ПАК (КАТЕГОРИЯ)", callback_data="promo_type_package")],
        [InlineKeyboardButton(text="🔒 ПРИВАТНЫЙ КАНАЛ", callback_data="promo_type_channel")],
        [InlineKeyboardButton(text="❌ ОТМЕНА", callback_data="cancel_promo")]
    ])
    await callback.message.answer("📝 ВЫБЕРИТЕ ТИП ПРОМОКОДА:", reply_markup=kb)
    await state.set_state(CreatePromo.type)

@dp.callback_query(F.data.startswith("promo_type_"))
async def promo_type_selected(callback: types.CallbackQuery, state: FSMContext):
    promo_type = callback.data.split("_")[2]
    await state.update_data(promo_type=promo_type)
    await callback.answer()
    
    if promo_type == "diamonds":
        await callback.message.answer("💰 ВВЕДИТЕ КОЛИЧЕСТВО АЛМАЗОВ:", reply_markup=get_cancel_kb())
        await state.set_state(CreatePromo.value)
    elif promo_type == "premium":
        await callback.message.answer("📅 ВВЕДИТЕ КОЛИЧЕСТВО ДНЕЙ PREMIUM:", reply_markup=get_cancel_kb())
        await state.set_state(CreatePromo.value)
    elif promo_type == "package":
        buttons = []
        for cat_id, cat_info in CATEGORIES.items():
            buttons.append([InlineKeyboardButton(text=cat_info["name"], callback_data=f"promo_pack_{cat_id}")])
        kb = InlineKeyboardMarkup(inline_keyboard=buttons)
        await callback.message.answer("📂 ВЫБЕРИТЕ КАТЕГОРИЮ:", reply_markup=kb)
        await state.set_state(CreatePromo.value)
    elif promo_type == "channel":
        link = CHANNEL_LINK
        await state.update_data(promo_link=link)
        await callback.message.answer(f"🔗 ССЫЛКА НА КАНАЛ: {link}\n\n✅ ПРОДОЛЖИТЬ?", reply_markup=get_cancel_kb())
        await state.set_state(CreatePromo.value)

@dp.callback_query(F.data.startswith("promo_pack_"))
async def promo_pack_selected(callback: types.CallbackQuery, state: FSMContext):
    category_id = callback.data.split("_")[2]
    await state.update_data(promo_value=category_id)
    await callback.answer()
    await callback.message.answer("📊 ВВЕДИТЕ КОЛИЧЕСТВО АКТИВАЦИЙ:", reply_markup=get_cancel_kb())
    await state.set_state(CreatePromo.uses)

@dp.message(StateFilter(CreatePromo.value))
async def promo_value_input(message: types.Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await admin_panel_entry(message, state)
        return
    
    data = await state.get_data()
    promo_type = data.get('promo_type')
    
    if promo_type == "diamonds":
        try:
            value = int(message.text.strip())
            if value <= 0:
                await message.answer("❌ ВВЕДИТЕ ПОЛОЖИТЕЛЬНОЕ ЧИСЛО!")
                return
            await state.update_data(promo_value=str(value))
            await message.answer("📊 ВВЕДИТЕ КОЛИЧЕСТВО АКТИВАЦИЙ:", reply_markup=get_cancel_kb())
            await state.set_state(CreatePromo.uses)
        except:
            await message.answer("❌ ВВЕДИТЕ ЧИСЛО!")
    elif promo_type == "premium":
        try:
            value = int(message.text.strip())
            if value <= 0:
                await message.answer("❌ ВВЕДИТЕ ПОЛОЖИТЕЛЬНОЕ ЧИСЛО!")
                return
            await state.update_data(promo_value=str(value))
            await message.answer("📊 ВВЕДИТЕ КОЛИЧЕСТВО АКТИВАЦИЙ:", reply_markup=get_cancel_kb())
            await state.set_state(CreatePromo.uses)
        except:
            await message.answer("❌ ВВЕДИТЕ ЧИСЛО!")
    elif promo_type == "package":
        await message.answer("📊 ВВЕДИТЕ КОЛИЧЕСТВО АКТИВАЦИЙ:", reply_markup=get_cancel_kb())
        await state.set_state(CreatePromo.uses)
    elif promo_type == "channel":
        await state.update_data(promo_value="channel_access")
        await message.answer("📊 ВВЕДИТЕ КОЛИЧЕСТВО АКТИВАЦИЙ:", reply_markup=get_cancel_kb())
        await state.set_state(CreatePromo.uses)

@dp.message(StateFilter(CreatePromo.uses))
async def promo_uses_input(message: types.Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await admin_panel_entry(message, state)
        return
    try:
        uses = int(message.text.strip())
        if uses <= 0:
            await message.answer("❌ ВВЕДИТЕ ПОЛОЖИТЕЛЬНОЕ ЧИСЛО!")
            return
        await state.update_data(promo_uses=uses)
        await message.answer("📅 ВВЕДИТЕ СРОК ДЕЙСТВИЯ В ДНЯХ (0 = БЕССРОЧНО):", reply_markup=get_cancel_kb())
        await state.set_state(CreatePromo.days)
    except:
        await message.answer("❌ ВВЕДИТЕ ЧИСЛО!")

@dp.message(StateFilter(CreatePromo.days))
async def promo_days_input(message: types.Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await admin_panel_entry(message, state)
        return
    try:
        days = int(message.text.strip())
        if days < 0:
            await message.answer("❌ ВВЕДИТЕ НЕОТРИЦАТЕЛЬНОЕ ЧИСЛО!")
            return
        
        data = await state.get_data()
        promo_type = data.get('promo_type')
        promo_value = data.get('promo_value')
        promo_uses = data.get('promo_uses')
        promo_link = data.get('promo_link', None)
        
        import random
        import string
        code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
        expires = (datetime.now() + timedelta(days=days)).isoformat() if days > 0 else None
        
        with db_pool.get_connection() as conn:
            c = conn.cursor()
            c.execute("""
                INSERT INTO promo_codes (code, type, value, uses_left, expires, link)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (code, promo_type, promo_value, promo_uses, expires, promo_link))
        
        type_names = {
            'diamonds': f'💎 {promo_value} алмазов',
            'premium': f'⭐ Premium на {promo_value} дней',
            'package': f'📦 Пак: {CATEGORIES.get(promo_value, {}).get("name", promo_value)}',
            'channel': f'🔒 Доступ в приватный канал'
        }
        
        await message.answer(
            f"✅ ПРОМОКОД СОЗДАН!\n\n"
            f"🎫 КОД: {code}\n"
            f"📌 ТИП: {type_names.get(promo_type, promo_type)}\n"
            f"📊 АКТИВАЦИЙ: {promo_uses}\n"
            f"📅 СРОК: {'БЕССРОЧНО' if days == 0 else f'{days} ДНЕЙ'}\n\n"
            f"🔗 КОД ДЛЯ ПОЛЬЗОВАТЕЛЕЙ:\n{code}",
            reply_markup=get_admin_kb()
        )
        await state.clear()
    except:
        await message.answer("❌ ВВЕДИТЕ ЧИСЛО!")

@dp.callback_query(F.data == "list_promos")
async def list_promos(callback: types.CallbackQuery):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT code, type, value, uses_left, expires FROM promo_codes ORDER BY created_at DESC LIMIT 20")
        promos = c.fetchall()
    
    if not promos:
        await callback.answer("📭 НЕТ ПРОМОКОДОВ!", show_alert=True)
        return
    
    text = "📋 СПИСОК ПРОМОКОДОВ (последние 20)\n\n"
    for code, ptype, pvalue, uses_left, expires in promos:
        type_name = {'diamonds': '💎', 'premium': '⭐', 'package': '📦', 'channel': '🔒'}.get(ptype, '❓')
        exp = datetime.fromisoformat(expires).strftime('%d.%m.%Y') if expires else '∞'
        text += f"{type_name} {code} — {uses_left} акт., до {exp}\n"
    
    await callback.message.answer(text)
    await callback.answer()

@dp.callback_query(F.data == "delete_promo")
async def delete_promo_start(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    await callback.message.answer("🗑 ВВЕДИТЕ КОД ПРОМОКОДА ДЛЯ УДАЛЕНИЯ:", reply_markup=get_cancel_kb())
    await state.set_state("waiting_delete_promo")

@dp.message(StateFilter("waiting_delete_promo"))
async def delete_promo_confirm(message: types.Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await admin_panel_entry(message, state)
        return
    code = message.text.strip().upper()
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("DELETE FROM promo_codes WHERE code = ?", (code,))
    await message.answer(f"✅ ПРОМОКОД {code} УДАЛЕН!", reply_markup=get_admin_kb())
    await state.clear()

@dp.callback_query(F.data == "cancel_promo")
async def cancel_promo(callback: types.CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.answer("❌ ОТМЕНЕНО")
    await callback.message.delete()
    await admin_panel_entry(callback.message, None)

@dp.message(F.text.in_(["⏹ СТОП ТОКЕНЫ", "▶️ СТАРТ ТОКЕНЫ"]), lambda m: is_admin(m.from_user.id) or has_moderator_permission(m.from_user.id, "toggle_tokens"))
async def toggle_token_task(message: types.Message):
    current = is_token_task_enabled()
    if current:
        set_token_task_enabled(False)
        await message.answer("⏹ ПРИЁМ ТОКЕНОВ ОСТАНОВЛЕН!", reply_markup=get_admin_kb())
    else:
        set_token_task_enabled(True)
        await message.answer("▶️ ПРИЁМ ТОКЕНОВ ВКЛЮЧЁН!", reply_markup=get_admin_kb())

@dp.message(F.text == "🔑 Токены", lambda m: is_admin(m.from_user.id) or has_moderator_permission(m.from_user.id, "tokens"))
async def view_tokens(message: types.Message):
    tokens = get_all_used_tokens()
    text = "🔑 ИСПОЛЬЗОВАННЫЕ ТОКЕНЫ ПОЛЬЗОВАТЕЛЕЙ:\n\n"
    if tokens:
        for i, (token, bot_username, user_id, used_at, username, display_name) in enumerate(tokens[:20], 1):
            user_name = display_name or username or str(user_id)
            bot_name = bot_username or "❌ НЕ УКАЗАН"
            token_short = token[:20] + "..." if len(token) > 25 else token
            text += f"{i}. 👤 {html.escape(user_name)} (ID: {user_id})\n   🤖 БОТ: {bot_name}\n   🔑 {token_short}\n   📅 {used_at[:16]}\n\n"
        if len(tokens) > 20:
            text += f"... И ЕЩЁ {len(tokens) - 20} ТОКЕНОВ"
    else:
        text += "НЕТ ИСПОЛЬЗОВАННЫХ ТОКЕНОВ\n"
    text += f"\n📊 СТАТУС ПРИЁМА ТОКЕНОВ: {'✅ ВКЛЮЧЁН' if is_token_task_enabled() else '❌ ОСТАНОВЛЕН'}"
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💾 БЭКАП ТОКЕНОВ (.txt)", callback_data="backup_tokens_txt")],
        [InlineKeyboardButton(text="💾 БЭКАП ВСЕЙ БД", callback_data="backup_simple")]
    ])
    await message.answer(text, reply_markup=kb)

@dp.message(F.text == "📦 ВЫДАТЬ ПАК", lambda m: is_admin(m.from_user.id) or has_moderator_permission(m.from_user.id, "send_package"))
async def admin_send_package_start(message: types.Message, state: FSMContext):
    buttons = []
    for cat_id, cat_info in CATEGORIES.items():
        count = get_category_videos_count(cat_id)
        buttons.append([InlineKeyboardButton(text=f"{cat_info['name']} ({count} видео)", callback_data=f"admin_pack_{cat_id}")])
    buttons.append([InlineKeyboardButton(text="❌ ОТМЕНА", callback_data="cancel_admin_pack", style="danger")])
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    await message.answer("📦 ВЫБЕРИТЕ ПАК (КАТЕГОРИЮ) ДЛЯ ВЫДАЧИ ПОЛЬЗОВАТЕЛЮ:", reply_markup=kb)
    await state.set_state(AdminSendPackage.waiting_category)

@dp.callback_query(F.data.startswith("admin_pack_"))
async def admin_send_package_select(callback: types.CallbackQuery, state: FSMContext):
    category_id = callback.data.split("_")[2]
    await state.update_data(pack_category=category_id)
    await callback.answer()
    await callback.message.delete()
    await callback.message.answer(f"📝 ВВЕДИТЕ ID ПОЛЬЗОВАТЕЛЯ ИЛИ @USERNAME ДЛЯ ВЫДАЧИ ПАКА {CATEGORIES[category_id]['name']}:\n\nПример: 123456789 или @username", reply_markup=get_cancel_kb())
    await state.set_state(AdminSendPackage.waiting_target)

@dp.callback_query(F.data == "cancel_admin_pack")
async def cancel_admin_pack(callback: types.CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.answer("❌ ОТМЕНЕНО")
    await callback.message.delete()
    await admin_panel_entry(callback.message, state)

@dp.message(StateFilter(AdminSendPackage.waiting_target))
async def admin_send_package_target(message: types.Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await admin_panel_entry(message, state)
        return
    data = await state.get_data()
    category_id = data.get('pack_category')
    if not category_id:
        await state.clear()
        await admin_panel_entry(message, state)
        return
    target = message.text.strip()
    target_user_id = None
    if target.startswith('@'):
        username = target[1:]
        with db_pool.get_connection() as conn:
            c = conn.cursor()
            c.execute("SELECT user_id FROM users WHERE username = ?", (username,))
            row = c.fetchone()
        if row:
            target_user_id = row[0]
        else:
            await message.answer(f"❌ ПОЛЬЗОВАТЕЛЬ {target} НЕ НАЙДЕН!", reply_markup=get_admin_kb())
            await state.clear()
            return
    else:
        try:
            target_user_id = int(target)
        except:
            await message.answer("❌ НЕВЕРНЫЙ ФОРМАТ! Введите ID или @username.", reply_markup=get_cancel_kb())
            return
    user = get_user_by_id(target_user_id)
    if not user:
        await message.answer(f"❌ ПОЛЬЗОВАТЕЛЬ С ID {target_user_id} НЕ НАЙДЕН!", reply_markup=get_admin_kb())
        await state.clear()
        return
    category_name = CATEGORIES[category_id]['name']
    videos = get_unique_category_videos(category_id)
    if not videos:
        await message.answer(f"❌ В ПАКЕ {category_name} НЕТ ВИДЕО!", reply_markup=get_admin_kb())
        await state.clear()
        return
    await message.answer(f"📦 НАЧИНАЮ ВЫДАЧУ ПАКА {category_name} ПОЛЬЗОВАТЕЛЮ {target_user_id}...\n🎬 ВСЕГО ВИДЕО: {len(videos)}")
    sent_count = 0
    for i, (vid_id, path) in enumerate(videos, 1):
        if not os.path.exists(path):
            continue
        try:
            await message.bot.send_video(target_user_id, FSInputFile(path), caption=f"📹 {category_name} ({i}/{len(videos)}) | ВЫДАНО АДМИНОМ", protect_content=True)
            await asyncio.sleep(0.3)
            sent_count += 1
        except:
            pass
    log_admin_action(message.from_user.id, "send_package", "user", str(target_user_id), f"Category: {category_id}")
    await message.answer(f"✅ ПАК {category_name} ВЫДАН! 📹 {sent_count}/{len(videos)}", reply_markup=get_admin_kb())
    await state.clear()

# =====================================================
# ========== ПРЕДЛОЖКИ (SUGGESTIONS) ==================
# =====================================================

def check_video_exists_in_bot(file_hash: str) -> bool:
    """Проверяет, есть ли видео с таким хешем в боте"""
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT 1 FROM content WHERE file_hash = ?", (file_hash,))
        if c.fetchone():
            return True
        c.execute("SELECT 1 FROM category_videos WHERE file_hash = ?", (file_hash,))
        if c.fetchone():
            return True
    return False

def get_existing_suggestion_hashes(user_id: int) -> set:
    """Получает все хеши видео, уже отправленных в предложку этим пользователем"""
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("""
            SELECT file_paths FROM suggestions 
            WHERE user_id = ? AND status IN ('pending', 'approved')
        """, (user_id,))
        rows = c.fetchall()
    
    hashes = set()
    for (file_paths_json,) in rows:
        try:
            paths = json.loads(file_paths_json)
            for path in paths:
                if os.path.exists(path):
                    h = get_file_hash(path)
                    if h:
                        hashes.add(h)
        except:
            pass
    return hashes

def create_suggestion(user_id: int, file_paths: list) -> int:
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("INSERT INTO suggestions (user_id, video_count, file_paths) VALUES (?, ?, ?)",
                  (user_id, len(file_paths), json.dumps(file_paths)))
        return c.lastrowid

def update_suggestion_files(suggestion_id: int, file_paths: list):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("UPDATE suggestions SET video_count = ?, file_paths = ? WHERE id = ?",
                  (len(file_paths), json.dumps(file_paths), suggestion_id))

def delete_suggestion_files(suggestion_id: int):
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT file_paths FROM suggestions WHERE id = ?", (suggestion_id,))
        row = c.fetchone()
        if row:
            try:
                paths = json.loads(row[0])
                for path in paths:
                    if os.path.exists(path):
                        os.remove(path)
            except:
                pass
        c.execute("DELETE FROM suggestions WHERE id = ?", (suggestion_id,))

def get_pending_suggestions() -> list:
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("""
            SELECT id, user_id, video_count, file_paths, created_at 
            FROM suggestions 
            WHERE status = 'pending'
            ORDER BY created_at ASC
        """)
        return c.fetchall()

@dp.callback_query(F.data == "profile_suggest")
async def profile_suggest(callback: types.CallbackQuery):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📋 МОИ ПРЕДЛОЖКИ", callback_data="suggest_list")],
        [InlineKeyboardButton(text="📤 ПРЕДЛОЖИТЬ ВИДЕО", callback_data="suggest_add")],
        [InlineKeyboardButton(text="🔙 НАЗАД В ПРОФИЛЬ", callback_data="back_to_profile")]
    ])
    await callback.message.edit_text(
        "📤 ПРЕДЛОЖКА\n\n"
        "Здесь вы можете предложить свои видео и получить за них алмазы!\n\n"
        "📌 УСЛОВИЯ:\n"
        "└ За каждое одобренное видео — 3💎\n"
        "└ Можно загружать до 100 видео за раз\n"
        "└ Видео проверяются администратором\n\n"
        "👇 Выберите действие:",
        reply_markup=kb
    )

@dp.callback_query(F.data == "suggest_list")
async def suggest_list(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("""
            SELECT id, video_count, status, created_at, diamonds_awarded 
            FROM suggestions 
            WHERE user_id = ? 
            ORDER BY created_at DESC
        """, (user_id,))
        suggestions = c.fetchall()
    
    if not suggestions:
        await callback.message.answer("📭 У ВАС НЕТ ПРЕДЛОЖЕК!", reply_markup=get_cancel_kb())
        return
    
    text = "📋 МОИ ПРЕДЛОЖКИ\n\n"
    for sugg_id, count, status, created_at, awarded in suggestions:
        status_text = {
            'pending': '⏳ Ожидает проверки',
            'approved': f'✅ Одобрено (+{awarded}💎)',
            'rejected': '❌ Отклонено'
        }.get(status, status)
        created = datetime.fromisoformat(created_at).strftime('%d.%m.%Y %H:%M')
        text += f"#{sugg_id} | {created} | {count} видео | {status_text}\n"
    
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔙 НАЗАД В ПРЕДЛОЖКУ", callback_data="profile_suggest")]
    ])
    await callback.message.answer(text, reply_markup=kb)
    await callback.answer()

@dp.callback_query(F.data == "suggest_add")
async def suggest_add_start(callback: types.CallbackQuery, state: FSMContext):
    await callback.answer()
    await state.update_data(
        suggestion_files=[], 
        suggestion_id=None, 
        processed_albums=set(),
        file_hashes=set()
    )
    await callback.message.answer(
        "📤 ОТПРАВЬТЕ ВИДЕО ДЛЯ ПРЕДЛОЖКИ\n\n"
        "📌 ПРАВИЛА:\n"
        "├ Можно отправлять ДО 100 видео ЗА ОДИН РАЗ\n"
        "├ Отправляйте видео ПО ОДНОМУ или АЛЬБОМАМИ\n"
        "├ После отправки всех видео нажмите ❌ ОТМЕНА\n"
        "└ За каждое одобренное видео — 3💎\n\n"
        "⏳ Ожидаю видео...",
        reply_markup=get_cancel_kb()
    )
    await state.set_state(SuggestionStates.uploading)

@dp.message(StateFilter(SuggestionStates.uploading), F.video)
async def suggest_add_video_single(message: types.Message, state: FSMContext):
    data = await state.get_data()
    files = data.get('suggestion_files', [])
    suggestion_id = data.get('suggestion_id')
    file_hashes = data.get('file_hashes', set())
    user_id = message.from_user.id
    
    if len(files) >= 100:
        await message.answer("❌ МАКСИМУМ 100 ВИДЕО ЗА РАЗ!")
        return
    
    file_id = message.video.file_id
    
    path = await download_media(file_id, 'video', category_id=f"suggestions/{user_id}")
    file_hash = get_file_hash(path)
    
    # Проверка дубликатов
    if check_video_exists_in_bot(file_hash):
        os.remove(path)
        await message.answer("⚠️ ЭТО ВИДЕО УЖЕ ЕСТЬ В БОТЕ! Пропускаем.")
        return
    
    if file_hash in file_hashes:
        os.remove(path)
        await message.answer("⚠️ ЭТО ВИДЕО УЖЕ ОТПРАВЛЕНО В ЭТОЙ ПРЕДЛОЖКЕ!")
        return
    
    existing_hashes = get_existing_suggestion_hashes(user_id)
    if file_hash in existing_hashes:
        os.remove(path)
        await message.answer("⚠️ ЭТО ВИДЕО ВЫ УЖЕ ОТПРАВЛЯЛИ В ПРЕДЛОЖКУ РАНЬШЕ!")
        return
    
    files.append(path)
    file_hashes.add(file_hash)
    await state.update_data(suggestion_files=files, file_hashes=file_hashes)
    
    if not suggestion_id:
        new_id = create_suggestion(user_id, files)
        await state.update_data(suggestion_id=new_id)
    else:
        update_suggestion_files(suggestion_id, files)
    
    await message.answer(f"✅ ВИДЕО {len(files)}/100 ДОБАВЛЕНО!")

@dp.message(StateFilter(SuggestionStates.uploading), F.media_group_id)
async def suggest_add_video_album(message: types.Message, state: FSMContext):
    data = await state.get_data()
    files = data.get('suggestion_files', [])
    suggestion_id = data.get('suggestion_id')
    file_hashes = data.get('file_hashes', set())
    user_id = message.from_user.id
    gid = message.media_group_id
    processed_albums = data.get('processed_albums', set())
    
    if gid in processed_albums:
        return
    
    if gid not in tiktok_album_cache:
        tiktok_album_cache[gid] = []
    tiktok_album_cache[gid].append(message)
    
    await asyncio.sleep(2)
    
    album_messages = tiktok_album_cache.pop(gid, [])
    
    unique_file_ids = set()
    for m in album_messages:
        if m.video:
            unique_file_ids.add(m.video.file_id)
    
    if not unique_file_ids:
        return
    
    processed_albums.add(gid)
    await state.update_data(processed_albums=processed_albums)
    
    added_count = 0
    skipped_count = 0
    existing_hashes = get_existing_suggestion_hashes(user_id)
    
    for file_id in unique_file_ids:
        if len(files) >= 100:
            await message.answer(f"⚠️ ДОСТИГНУТ ЛИМИТ 100 ВИДЕО!")
            break
        
        path = await download_media(file_id, 'video', category_id=f"suggestions/{user_id}")
        file_hash = get_file_hash(path)
        
        # Проверка дубликатов
        if check_video_exists_in_bot(file_hash):
            os.remove(path)
            skipped_count += 1
            continue
        
        if file_hash in file_hashes:
            os.remove(path)
            skipped_count += 1
            continue
        
        if file_hash in existing_hashes:
            os.remove(path)
            skipped_count += 1
            continue
        
        files.append(path)
        file_hashes.add(file_hash)
        added_count += 1
    
    await state.update_data(suggestion_files=files, file_hashes=file_hashes)
    
    if not suggestion_id and files:
        new_id = create_suggestion(user_id, files)
        await state.update_data(suggestion_id=new_id)
    elif files:
        update_suggestion_files(suggestion_id, files)
    
    if added_count > 0:
        await message.answer(f"✅ ДОБАВЛЕНО {added_count} ВИДЕО! ВСЕГО: {len(files)}/100")
    if skipped_count > 0:
        await message.answer(f"⚠️ ПРОПУЩЕНО {skipped_count} ВИДЕО (дубликаты)")

@dp.message(StateFilter(SuggestionStates.uploading), F.text == "❌ Отмена")
async def suggest_add_cancel(message: types.Message, state: FSMContext):
    data = await state.get_data()
    files = data.get('suggestion_files', [])
    suggestion_id = data.get('suggestion_id')
    user_id = message.from_user.id
    
    if files:
        if not suggestion_id:
            suggestion_id = create_suggestion(user_id, files)
        else:
            update_suggestion_files(suggestion_id, files)
        
        await message.answer(
            f"✅ ВАША ПРЕДЛОЖКА ОТПРАВЛЕНА!\n\n"
            f"📹 ВСЕГО ВИДЕО: {len(files)}\n"
            f"⏳ ОЖИДАЙТЕ ПРОВЕРКИ АДМИНИСТРАТОРОМ!\n\n"
            f"💎 ЗА КАЖДОЕ ОДОБРЕННОЕ ВИДЕО ВЫ ПОЛУЧИТЕ 3💎",
            reply_markup=get_main_kb(user_id)
        )
        
        await notify_all_staff_including_owner(
            f"📤 НОВАЯ ПРЕДЛОЖКА #{suggestion_id}!\n"
            f"👤 ПОЛЬЗОВАТЕЛЬ: {user_id}\n"
            f"📹 ВИДЕО: {len(files)} шт.\n"
            f"📋 ДЛЯ ПРОВЕРКИ ЗАЙДИТЕ В АДМИН-ПАНЕЛЬ -> ПРЕДЛОЖКИ"
        )
    else:
        await message.answer("❌ ВЫ НЕ ОТПРАВИЛИ НИ ОДНОГО ВИДЕО!", reply_markup=get_main_kb(user_id))
    
    await state.clear()

@dp.message(F.text == "📤 Предложки", lambda m: is_admin(m.from_user.id) or has_moderator_permission(m.from_user.id, "suggestions"))
async def admin_suggestions_menu(message: types.Message):
    pending = get_pending_suggestions()
    
    if not pending:
        await message.answer("📭 НЕТ НОВЫХ ПРЕДЛОЖЕК!")
        return
    
    user_map = {}
    for sugg_id, user_id, video_count, file_paths, created_at in pending:
        if user_id not in user_map:
            user_map[user_id] = []
        user_map[user_id].append((sugg_id, video_count, file_paths, created_at))
    
    buttons = []
    for user_id, suggestions in user_map.items():
        total_videos = sum(s[1] for s in suggestions)
        buttons.append([InlineKeyboardButton(
            text=f"👤 {user_id} ({len(suggestions)} предл., {total_videos} видео)", 
            callback_data=f"suggest_user_{user_id}"
        )])
    
    buttons.append([InlineKeyboardButton(text="🗑 ОЧИСТИТЬ ВСЕ ПРЕДЛОЖКИ", callback_data="suggest_clear_all", style="danger")])
    buttons.append([InlineKeyboardButton(text="❌ ЗАКРЫТЬ", callback_data="close_suggest")])
    
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    await message.answer("📤 СПИСОК ПРЕДЛОЖЕК:", reply_markup=kb)

@dp.callback_query(F.data.startswith("suggest_user_"))
async def admin_view_suggestion(callback: types.CallbackQuery, state: FSMContext):
    user_id = int(callback.data.split("_")[2])
    
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("""
            SELECT id, file_paths FROM suggestions 
            WHERE user_id = ? AND status = 'pending'
            ORDER BY id ASC
        """, (user_id,))
        suggestions = c.fetchall()
    
    if not suggestions:
        await callback.answer("❌ НЕТ ПРЕДЛОЖЕК!")
        return
    
    all_files = []
    suggestion_ids = []
    for sugg_id, file_paths_json in suggestions:
        files = json.loads(file_paths_json)
        all_files.extend(files)
        suggestion_ids.append(sugg_id)
    
    await state.update_data(suggestion_user_id=user_id, suggestion_ids=suggestion_ids, suggestion_files=all_files)
    
    for i in range(0, len(all_files), 10):
        batch = all_files[i:i+10]
        media_group = MediaGroupBuilder()
        for path in batch:
            if os.path.exists(path):
                media_group.add_video(media=FSInputFile(path))
        try:
            await callback.message.answer_media_group(media=media_group.build())
        except:
            for path in batch:
                if os.path.exists(path):
                    await callback.message.answer_video(FSInputFile(path))
        await asyncio.sleep(0.5)
    
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ ОДОБРИТЬ ВСЕ ВИДЕО", callback_data=f"suggest_approve_{user_id}")],
        [InlineKeyboardButton(text="❌ ОТКЛОНИТЬ", callback_data=f"suggest_reject_{user_id}")]
    ])
    await callback.message.answer(
        f"📹 ВСЕГО ВИДЕО: {len(all_files)}\n"
        f"👤 ПОЛЬЗОВАТЕЛЬ: {user_id}\n\n"
        f"👇 ВЫБЕРИТЕ ДЕЙСТВИЕ:",
        reply_markup=kb
    )
    await callback.answer()

@dp.callback_query(F.data.startswith("suggest_approve_"))
async def suggest_approve(callback: types.CallbackQuery, state: FSMContext):
    user_id = int(callback.data.split("_")[2])
    await state.update_data(suggest_user_id=user_id)
    await callback.answer()
    await callback.message.answer("💰 ВВЕДИТЕ КОЛИЧЕСТВО АЛМАЗОВ ДЛЯ ВЫДАЧИ:", reply_markup=get_cancel_kb())
    await state.set_state(SuggestionStates.awarding)

@dp.message(StateFilter(SuggestionStates.awarding))
async def suggest_award(message: types.Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await admin_panel_entry(message, state)
        return
    
    try:
        diamonds = int(message.text.strip())
        if diamonds < 0:
            await message.answer("❌ ВВЕДИТЕ НЕОТРИЦАТЕЛЬНОЕ ЧИСЛО!")
            return
        
        data = await state.get_data()
        user_id = data.get('suggest_user_id')
        suggestion_ids = data.get('suggestion_ids', [])
        files = data.get('suggestion_files', [])
        
        update_diamonds(user_id, diamonds)
        
        with db_pool.get_connection() as conn:
            c = conn.cursor()
            for sugg_id in suggestion_ids:
                c.execute("""
                    UPDATE suggestions 
                    SET status = 'approved', approved_at = ?, diamonds_awarded = ? 
                    WHERE id = ?
                """, (datetime.now().isoformat(), diamonds, sugg_id))
        
        for path in files:
            try:
                if os.path.exists(path):
                    os.remove(path)
                    logger.info(f"🗑 Удалено видео из предложки: {path}")
            except:
                pass
        
        await message.answer(
            f"✅ ПРЕДЛОЖКА ОДОБРЕНА!\n\n"
            f"👤 ПОЛЬЗОВАТЕЛЬ: {user_id}\n"
            f"💎 ВЫДАНО: {diamonds}💎\n"
            f"📹 ВИДЕО УДАЛЕНЫ ИЗ СИСТЕМЫ",
            reply_markup=get_admin_kb()
        )
        
        await message.bot.send_message(
            user_id,
            f"✅ ВАША ПРЕДЛОЖКА ОДОБРЕНА!\n\n"
            f"💎 ВАМ НАЧИСЛЕНО: {diamonds}💎\n"
            f"💰 ТЕКУЩИЙ БАЛАНС: {get_diamonds(user_id)}💎\n\n"
            f"🎉 СПАСИБО ЗА КОНТЕНТ!"
        )
        
        await state.clear()
        
    except ValueError:
        await message.answer("❌ ВВЕДИТЕ ЧИСЛО!")

@dp.callback_query(F.data.startswith("suggest_reject_"))
async def suggest_reject(callback: types.CallbackQuery, state: FSMContext):
    user_id = int(callback.data.split("_")[2])
    
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("""
            SELECT id, file_paths FROM suggestions 
            WHERE user_id = ? AND status = 'pending'
        """, (user_id,))
        suggestions = c.fetchall()
    
    if not suggestions:
        await callback.answer("❌ НЕТ ПРЕДЛОЖЕК ДЛЯ ОТКЛОНЕНИЯ!")
        return
    
    all_files = []
    suggestion_ids = []
    for sugg_id, file_paths_json in suggestions:
        files = json.loads(file_paths_json)
        all_files.extend(files)
        suggestion_ids.append(sugg_id)
    
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        for sugg_id in suggestion_ids:
            c.execute("UPDATE suggestions SET status = 'rejected' WHERE id = ?", (sugg_id,))
    
    deleted_count = 0
    for path in all_files:
        try:
            if os.path.exists(path):
                os.remove(path)
                deleted_count += 1
                logger.info(f"🗑 Удалено видео из предложки (отклонено): {path}")
        except Exception as e:
            logger.error(f"Ошибка удаления {path}: {e}")
    
    await callback.answer()
    await callback.message.answer(
        f"❌ ПРЕДЛОЖКИ ОТКЛОНЕНЫ!\n\n"
        f"👤 ПОЛЬЗОВАТЕЛЬ: {user_id}\n"
        f"📹 УДАЛЕНО ВИДЕО: {deleted_count} шт.\n"
        f"🗑 УДАЛЕНО ПРЕДЛОЖЕК: {len(suggestion_ids)} шт.",
        reply_markup=get_admin_kb()
    )
    
    await callback.bot.send_message(
        user_id,
        f"❌ ВАША ПРЕДЛОЖКА ОТКЛОНЕНА.\n\n"
        f"📌 ПРИЧИНА: не прошла проверку.\n"
        f"💡 Попробуйте отправить другой контент."
    )
    
    await state.clear()

@dp.callback_query(F.data == "suggest_clear_all")
async def suggest_clear_all(callback: types.CallbackQuery):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ ДА, УДАЛИТЬ ВСЁ", callback_data="suggest_clear_confirm", style="danger")],
        [InlineKeyboardButton(text="❌ ОТМЕНА", callback_data="close_suggest")]
    ])
    await callback.message.answer(
        "⚠️ ВНИМАНИЕ!\n\n"
        "Вы уверены, что хотите УДАЛИТЬ ВСЕ ПРЕДЛОЖКИ?\n\n"
        "🗑 Будут удалены:\n"
        "├ Все видео из предложок (файлы)\n"
        "└ Все записи из базы данных\n\n"
        "♻️ ВОССТАНОВЛЕНИЕ НЕВОЗМОЖНО!",
        reply_markup=kb
    )

@dp.callback_query(F.data == "suggest_clear_confirm")
async def suggest_clear_confirm(callback: types.CallbackQuery):
    await callback.answer("⏳ УДАЛЯЮ ВСЕ ПРЕДЛОЖКИ...")
    
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT id, file_paths FROM suggestions WHERE status = 'pending'")
        suggestions = c.fetchall()
    
    deleted_files = 0
    deleted_suggestions = 0
    
    for sugg_id, file_paths_json in suggestions:
        try:
            paths = json.loads(file_paths_json)
            for path in paths:
                if os.path.exists(path):
                    os.remove(path)
                    deleted_files += 1
        except:
            pass
        
        with db_pool.get_connection() as conn:
            c = conn.cursor()
            c.execute("DELETE FROM suggestions WHERE id = ?", (sugg_id,))
            deleted_suggestions += 1
    
    await callback.message.answer(
        f"✅ ВСЕ ПРЕДЛОЖКИ ОЧИЩЕНЫ!\n\n"
        f"🗑 УДАЛЕНО ПРЕДЛОЖЕК: {deleted_suggestions}\n"
        f"📹 УДАЛЕНО ВИДЕО: {deleted_files}\n\n"
        f"♻️ МЕСТО ОСВОБОЖДЕНО!",
        reply_markup=get_admin_kb()
    )
    
    try:
        await callback.message.delete()
    except:
        pass

@dp.callback_query(F.data == "close_suggest")
async def close_suggest(callback: types.CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.answer()
    await callback.message.delete()
    await admin_panel_entry(callback.message, None)

@dp.callback_query(F.data == "profile_top")
async def profile_top_menu(callback: types.CallbackQuery):
    await callback.answer()
    
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🏆 ТОП РЕФЕРАЛОВ", callback_data="top_ref_1")],
        [InlineKeyboardButton(text="💎 ТОП ПОКУПАТЕЛЕЙ", callback_data="top_buyers_1")],
        [InlineKeyboardButton(text="🔙 НАЗАД В ПРОФИЛЬ", callback_data="back_to_profile")]
    ])
    
    await callback.message.edit_text(
        "🏆 ВЫБЕРИТЕ КАТЕГОРИЮ ТОПА:\n\n"
        "📌 Топ рефералов — кто пригласил больше всех\n"
        "💰 Топ покупателей — кто больше всех потратил",
        reply_markup=kb
    )

@dp.callback_query(F.data.startswith("top_ref_"))
async def top_referrals(callback: types.CallbackQuery):
    page = int(callback.data.split("_")[2])
    per_page = 10
    offset = (page - 1) * per_page
    
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT COUNT(*) FROM users WHERE total_referrals > 0")
        total = c.fetchone()[0]
        
        c.execute("""
            SELECT user_id, username, display_name, total_referrals, diamonds
            FROM users 
            WHERE total_referrals > 0
            ORDER BY total_referrals DESC
            LIMIT ? OFFSET ?
        """, (per_page, offset))
        rows = c.fetchall()
    
    if not rows:
        await callback.answer("📭 ПОКА НЕТ РЕФЕРАЛОВ!", show_alert=True)
        return
    
    total_pages = ((total - 1) // per_page) + 1 if total > 0 else 1
    text = f"🏆 ТОП РЕФЕРАЛОВ (стр. {page}/{total_pages})\n\n"
    
    for i, (uid, username, display_name, refs, diamonds) in enumerate(rows, start=offset+1):
        name = display_name or username or f"ID{uid}"
        text += f"{i}. @{username or 'нет'} — {refs} чел. | 💎 {diamonds}\n"
    
    buttons = []
    row_buttons = []
    if page > 1:
        row_buttons.append(InlineKeyboardButton(text="⬅️", callback_data=f"top_ref_{page-1}"))
    if total > page * per_page:
        row_buttons.append(InlineKeyboardButton(text="➡️", callback_data=f"top_ref_{page+1}"))
    if row_buttons:
        buttons.append(row_buttons)
    buttons.append([InlineKeyboardButton(text="🔙 НАЗАД К ВЫБОРУ ТОПА", callback_data="profile_top")])
    
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    await callback.message.edit_text(text, reply_markup=kb)
    await callback.answer()

@dp.callback_query(F.data.startswith("top_buyers_"))
async def top_buyers(callback: types.CallbackQuery):
    page = int(callback.data.split("_")[2])
    per_page = 10
    offset = (page - 1) * per_page
    
    usd_rate = int(get_setting('usd_rate') or 80)
    
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("SELECT COUNT(DISTINCT user_id) FROM purchases")
        total = c.fetchone()[0]
        
        c.execute("""
            SELECT p.user_id, u.username, u.display_name, 
                   SUM(p.amount_rub) as total_rub,
                   COUNT(p.id) as purchases_count
            FROM purchases p
            LEFT JOIN users u ON p.user_id = u.user_id
            GROUP BY p.user_id
            ORDER BY total_rub DESC
            LIMIT ? OFFSET ?
        """, (per_page, offset))
        rows = c.fetchall()
    
    if not rows:
        await callback.answer("📭 ПОКА НЕТ ПОКУПОК!", show_alert=True)
        return
    
    total_pages = ((total - 1) // per_page) + 1 if total > 0 else 1
    text = f"💎 ТОП ПОКУПАТЕЛЕЙ (стр. {page}/{total_pages})\n"
    text += f"📊 Курс: 1$ = {usd_rate}₽\n\n"
    
    for i, (uid, username, display_name, total_rub, count) in enumerate(rows, start=offset+1):
        name = display_name or username or f"ID{uid}"
        total_usd = round(total_rub / usd_rate, 2)
        text += f"{i}. @{username or 'нет'} — {total_rub}₽ (${total_usd}) | {count} покупок\n"
    
    buttons = []
    row_buttons = []
    if page > 1:
        row_buttons.append(InlineKeyboardButton(text="⬅️", callback_data=f"top_buyers_{page-1}"))
    if total > page * per_page:
        row_buttons.append(InlineKeyboardButton(text="➡️", callback_data=f"top_buyers_{page+1}"))
    if row_buttons:
        buttons.append(row_buttons)
    buttons.append([InlineKeyboardButton(text="🔙 НАЗАД К ВЫБОРУ ТОПА", callback_data="profile_top")])
    
    kb = InlineKeyboardMarkup(inline_keyboard=buttons)
    await callback.message.edit_text(text, reply_markup=kb)
    await callback.answer()

@dp.message(F.text == "💰 Курс доллара", lambda m: is_admin(m.from_user.id))
async def set_usd_rate(message: types.Message, state: FSMContext):
    await message.answer("📊 ВВЕДИТЕ ТЕКУЩИЙ КУРС ДОЛЛАРА (в рублях):\n\nПример: 80", reply_markup=get_cancel_kb())
    await state.set_state(SetUsdRate.waiting)

@dp.message(StateFilter(SetUsdRate.waiting))
async def save_usd_rate(message: types.Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await admin_panel_entry(message, state)
        return
    try:
        rate = int(message.text.strip())
        if rate <= 0:
            await message.answer("❌ КУРС ДОЛЖЕН БЫТЬ БОЛЬШЕ 0!")
            return
        set_setting('usd_rate', str(rate))
        await message.answer(f"✅ КУРС УСТАНОВЛЕН: 1$ = {rate}₽", reply_markup=get_admin_kb())
        await state.clear()
    except:
        await message.answer("❌ ВВЕДИТЕ ЧИСЛО!")

async def check_crypto_payments_loop():
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        rows = c.execute("SELECT id, user_id, invoice_id, item_type, item_data, message_id, created_at FROM pending_crypto_payments").fetchall()
    
    for pid, user_id, invoice_id, item_type, item_data, message_id, created_at in rows:
        _pending_crypto_payments[user_id] = {
            'payment_id': pid,
            'invoice_id': invoice_id,
            'item_type': item_type,
            'item_data': item_data,
            'message_id': message_id,
            'created_at': datetime.fromisoformat(created_at)
        }
    
    while True:
        try:
            to_remove = []
            for user_id, payment_data in list(_pending_crypto_payments.items()):
                invoice_id = payment_data['invoice_id']
                created_at = payment_data.get('created_at')
                
                if created_at and (datetime.now() - created_at).total_seconds() > 600:
                    if 'payment_id' in payment_data:
                        delete_crypto_payment(payment_data['payment_id'])
                    try:
                        if payment_data.get('message_id'):
                            await bot.delete_message(user_id, payment_data['message_id'])
                        await bot.send_message(user_id, "⏰ ВРЕМЯ ОПЛАТЫ ИСТЕКЛО! Пожалуйста, повторите покупку заново.")
                    except:
                        pass
                    to_remove.append(user_id)
                    continue
                
                invoice = check_crypto_invoice(invoice_id)
                if invoice and invoice.get('status') == 'paid':
                    item_type = payment_data['item_type']
                    item_data = payment_data['item_data']
                    
                    if item_type == 'diamonds':
                        diamonds = int(float(item_data)) if item_data else 0
                        update_diamonds(user_id, diamonds)
                        await bot.send_message(user_id, f"✅✅✅ ОПЛАТА КРИПТОВАЛЮТОЙ ПОДТВЕРЖДЕНА! ✅✅✅\n\n💎 ПОЛУЧЕНО: {diamonds}💎\n💰 ТЕКУЩИЙ БАЛАНС: {get_diamonds(user_id)}💎\n\n🎉 СПАСИБО ЗА ПОКУПКУ!")
                    elif item_type == 'premium':
                        set_premium(user_id, SUBSCRIPTION_DAYS)
                        await bot.send_message(user_id, f"✅✅✅ ОПЛАТА КРИПТОВАЛЮТОЙ ПОДТВЕРЖДЕНА! ✅✅✅\n\n👑 VIP СТАТУС АКТИВИРОВАН НА {SUBSCRIPTION_DAYS} ДНЕЙ!\n\n🎉 СПАСИБО ЗА ПОКУПКУ!")
                    elif item_type == 'channel':
                        await bot.send_message(user_id, f"✅✅✅ ОПЛАТА КРИПТОВАЛЮТОЙ ПОДТВЕРЖДЕНА! ✅✅✅\n\n🔒 ВАМ ОТКРЫТ ДОСТУП В ПРИВАТНЫЙ КАНАЛ НА {SUBSCRIPTION_DAYS} ДНЕЙ!\n\n🔗 ССЫЛКА НА КАНАЛ: {CHANNEL_LINK}\n\n🎉 ПРИЯТНОГО ПРОСМОТРА!")
                    elif item_type == 'category':
                        await send_category_content(user_id, item_data, is_vip_free=False)
                    
                    if 'payment_id' in payment_data:
                        delete_crypto_payment(payment_data['payment_id'])
                    to_remove.append(user_id)
                    try:
                        if payment_data.get('message_id'):
                            await bot.delete_message(user_id, payment_data['message_id'])
                    except:
                        pass
            
            for user_id in to_remove:
                del _pending_crypto_payments[user_id]
                
        except Exception as e:
            logger.error(f"Ошибка в цикле проверки крипто платежей: {e}")
        
        await asyncio.sleep(5)

async def main():
    with db_pool.get_connection() as conn:
        c = conn.cursor()
        c.execute("DELETE FROM user_site_pinned")
    logger.info("📌 Таблица user_site_pinned очищена, сообщения будут отправлены заново")
    
    asyncio.create_task(check_crypto_payments_loop())
    await bot.delete_webhook(drop_pending_updates=True)
    logger.info("✅ БОТ DARK ANGEL PROJECT ЗАПУЩЕН!")
    logger.info(f"📌 СЕКРЕТНАЯ ССЫЛКА ДЛЯ АКТИВАЦИИ: {SECRET_START_LINK}")
    logger.info(f"🔘 ПРОВЕРКА ПОДПИСКИ: {'ВКЛЮЧЕНА' if is_sub_check_enabled() else 'ОТКЛЮЧЕНА'}")
    logger.info(f"🤖 DeepSeek AI: {'🟢 ВКЛЮЧЕН' if DEEPSEEK_ENABLED else '🔴 ВЫКЛЮЧЕН'}")
    logger.info(f"📊 Лимит DeepSeek: {DEEPSEEK_DAILY_LIMIT} запросов/день")
    await set_commands()
    try:
        await dp.start_polling(bot)
    finally:
        db_pool.close_all()
        logger.info("✅ Соединения с БД закрыты")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("👋 ОСТАНОВЛЕН")
        db_pool.close_all()