import random
import time
from aiogram import Bot, Dispatcher, types
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils import executor

TOKEN = "8782323076:AAHjFBQw_KXLJ6nf5oomlYgNNo7wst766H0"
OWNER_ID = 7097207923
ADMIN_PASSWORD = "DavidTOP"

bot = Bot(token=TOKEN)
dp = Dispatcher(bot)

users = {}
bonus_time = {}
admin_sessions = {}
mines_games = {}

# START
@dp.message_handler(commands=['start'])
async def start(msg: types.Message):
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.add("Добавить")

    await msg.answer("🔎 ЧТОБЫ ИГРАТЬ В BoomWin ДОБАВЬТЕ БОТ В ЧАТ 🔎", reply_markup=kb)

@dp.message_handler(lambda msg: msg.text == "Добавить")
async def add_bot(msg: types.Message):
    await msg.answer("✅ Бот успешно добавлен!")

# BALANCE
@dp.message_handler(commands=['balance'])
async def balance(msg: types.Message):
    uid = msg.from_user.id
    users[uid] = users.get(uid, 1000)
    await msg.answer(f"💰 Баланс: {users[uid]}")

# BONUS
@dp.message_handler(commands=['bonus'])
async def bonus(msg: types.Message):
    uid = msg.from_user.id
    now = time.time()

    if uid in bonus_time and now - bonus_time[uid] < 86400:
        return await msg.answer("⏳ Уже брал бонус")

    users[uid] = users.get(uid, 1000) + 500
    bonus_time[uid] = now
    await msg.answer("🎁 +500")

# TOP
@dp.message_handler(commands=['top'])
async def top(msg: types.Message):
    top_users = sorted(users.items(), key=lambda x: x[1], reverse=True)[:10]

    text = "🏆 ТОП:\n"
    for i, (uid, bal) in enumerate(top_users, 1):
        text += f"{i}. {uid} — {bal}\n"

    await msg.answer(text)

# BOOM GAME
@dp.message_handler(lambda msg: msg.text.startswith("В "))
async def boom(msg: types.Message):
    uid = msg.from_user.id
    users[uid] = users.get(uid, 1000)

    try:
        bet = int(msg.text.split()[1])
    except:
        return await msg.answer("❌ Пример: В 1000")

    if bet > users[uid]:
        return await msg.answer("❌ Недостаточно денег")

    if random.random() < 0.5:
        users[uid] -= bet
        await msg.answer(f"💣 БУМ! -{bet}")
    else:
        win = bet * 2
        users[uid] += win
        await msg.answer(f"💰 +{win}")

# MINES
@dp.message_handler(commands=['mines'])
async def mines_start(msg: types.Message):
    uid = msg.from_user.id

    try:
        bet = int(msg.get_args())
    except:
        return await msg.answer("Пример: /mines 1000")

    if users.get(uid, 1000) < bet:
        return await msg.answer("❌ Недостаточно денег")

    users[uid] -= bet

    bomb = random.randint(0, 8)

    mines_games[uid] = {
        "bet": bet,
        "bomb": bomb,
        "opened": [],
        "mult": 1
    }

    kb = InlineKeyboardMarkup(row_width=3)
    for i in range(9):
        kb.insert(InlineKeyboardButton("❓", callback_data=f"mine_{i}"))

    await msg.answer("💣 Найди безопасные клетки!", reply_markup=kb)

@dp.callback_query_handler(lambda c: c.data.startswith("mine_"))
async def mines_click(call: types.CallbackQuery):
    uid = call.from_user.id

    if uid not in mines_games:
        return await call.answer("Нет игры")

    game = mines_games[uid]
    index = int(call.data.split("_")[1])

    if index in game["opened"]:
        return await call.answer("Уже открыто")

    game["opened"].append(index)

    if index == game["bomb"]:
        del mines_games[uid]
        return await call.message.edit_text("💣 БУМ! Проиграл")

    game["mult"] += 0.5

    kb = InlineKeyboardMarkup(row_width=3)
    for i in range(9):
        if i in game["opened"]:
            kb.insert(InlineKeyboardButton("💎", callback_data="x"))
        else:
            kb.insert(InlineKeyboardButton("❓", callback_data=f"mine_{i}"))

    await call.message.edit_text(
        f"💰 x{game['mult']}\nЖми дальше или /cashout",
        reply_markup=kb
    )

@dp.message_handler(commands=['cashout'])
async def cashout(msg: types.Message):
    uid = msg.from_user.id

    if uid not in mines_games:
        return await msg.answer("Нет игры")

    game = mines_games[uid]
    win = int(game["bet"] * game["mult"])

    users[uid] += win
    del mines_games[uid]

    await msg.answer(f"💰 Ты забрал {win}")

# ADMIN
@dp.message_handler(commands=['admin'])
async def admin(msg: types.Message):
    if msg.from_user.id != OWNER_ID:
        return await msg.answer("❌ Нет доступа")

    admin_sessions[msg.from_user.id] = "pass"
    await msg.answer("Пароль:")

@dp.message_handler(lambda msg: msg.from_user.id in admin_sessions)
async def admin_panel(msg: types.Message):
    uid = msg.from_user.id
    state = admin_sessions[uid]

    if state == "pass":
        if msg.text == ADMIN_PASSWORD:
            kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
            kb.add("Изменить", "Баланс")

            admin_sessions[uid] = "menu"
            await msg.answer("Админ панель", reply_markup=kb)
        else:
            await msg.answer("❌ Неверно")

    elif state == "menu":
        if msg.text == "Изменить":
            admin_sessions[uid] = "edit"
            await msg.answer("ID СУММА")

        elif msg.text == "Баланс":
            admin_sessions[uid] = "check"
            await msg.answer("ID")

    elif state == "edit":
        try:
            u, a = msg.text.split()
            u, a = int(u), int(a)

            users[u] = users.get(u, 0) + a
            await msg.answer(f"✅ {users[u]}")
            admin_sessions[uid] = "menu"
        except:
            await msg.answer("Ошибка")

    elif state == "check":
        try:
            u = int(msg.text)
            await msg.answer(f"💰 {users.get(u,0)}")
            admin_sessions[uid] = "menu"
        except:
            await msg.answer("Ошибка")

executor.start_polling(dp)
