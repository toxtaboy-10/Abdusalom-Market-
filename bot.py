"""Abdussalam Ashshab - Telegram do'kon boti.

O'rnatish:  pip install "aiogram>=3.7,<4"
Sozlash:    pastdagi TOKEN va ADMIN_ID ni yozing
Ishga:      python bot.py
"""
import asyncio
import html
import logging
import os
import sqlite3

from aiogram import Bot, Dispatcher, F, Router
from aiogram.client.default import DefaultBotProperties
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (CallbackQuery, InlineKeyboardButton as Btn,
                           InlineKeyboardMarkup, KeyboardButton, Message,
                           ReplyKeyboardMarkup, ReplyKeyboardRemove)

TOKEN = os.getenv("BOT_TOKEN", "8823037512:AAFxciDKND1l2i3UhrUFSeSkHDZgTq4CQ58")
ADMIN_ID = int(os.getenv("ADMIN_ID", "8883532633"))  # o'z ID raqamingiz (/id orqali bilasiz)
DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "shop.db")

CATS = {"yog": "🫒 Yog‘lar", "giyoh": "🌿 Giyohlar", "kapsula": "💊 Kapsulalar",
        "choy": "🍵 Choylar", "asal": "🍯 Asallar"}
# Demo narxlar, saytdagi bilan bir xil
SEED = [("Zaytun yog‘i", "yog", 95000), ("Kunjut yog‘i", "yog", 85000),
        ("Zig‘ir yog‘i", "yog", 70000), ("Rastoropsha o‘simligi", "giyoh", 60000),
        ("Quritilgan giyohlar", "giyoh", 65000), ("Giyohli choy", "choy", 60000),
        ("Tabiiy asal", "asal", 100000), ("Rastoropsha, 60 kapsula", "kapsula", 80000)]
STATUS = {"ok": "✅ Qabul qilindi", "go": "🚚 Yo‘lda", "done": "🏁 Yetkazildi", "no": "❌ Bekor qilindi"}
MENU = ["🛍 Katalog", "🛒 Savat", "🔎 Qidiruv", "📦 Buyurtmalarim", "📞 Aloqa"]

router = Router()


# ---------- baza ----------
def sql(query, *args):
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    try:
        with con:
            cur = con.execute(query, args)
            return cur.fetchall() if cur.description else cur.lastrowid
    finally:
        con.close()


def init_db():
    new = not os.path.exists(DB)
    sql("CREATE TABLE IF NOT EXISTS products(id INTEGER PRIMARY KEY, name TEXT, cat TEXT, "
        "price INTEGER, disc INTEGER DEFAULT 0, descr TEXT DEFAULT '', photo TEXT, active INTEGER DEFAULT 1)")
    sql("CREATE TABLE IF NOT EXISTS cart(user INTEGER, pid INTEGER, qty INTEGER, PRIMARY KEY(user,pid))")
    sql("CREATE TABLE IF NOT EXISTS orders(id INTEGER PRIMARY KEY, user INTEGER, info TEXT, total INTEGER, "
        "status TEXT DEFAULT 'new', created TEXT DEFAULT (datetime('now','localtime')))")
    if new:
        for name, cat, price in SEED:
            sql("INSERT INTO products(name,cat,price) VALUES(?,?,?)", name, cat, price)


def product(pid):
    rows = sql("SELECT * FROM products WHERE id=? AND active=1", pid)
    return rows[0] if rows else None


def cart_rows(user):
    return sql("SELECT p.*, c.qty FROM cart c JOIN products p ON p.id=c.pid "
               "WHERE c.user=? AND p.active=1", user)


# ---------- yordamchilar ----------
def money(n):
    return f"{n:,}".replace(",", " ") + " so‘m"


def final(p):
    return round(p["price"] * (100 - p["disc"]) / 100)


def kb(*rows):
    return InlineKeyboardMarkup(inline_keyboard=[
        [Btn(text=t, callback_data=d) for t, d in row] for row in rows if row])


def main_kb():
    return ReplyKeyboardMarkup(resize_keyboard=True, keyboard=[
        [KeyboardButton(text=MENU[0]), KeyboardButton(text=MENU[1])],
        [KeyboardButton(text=MENU[2]), KeyboardButton(text=MENU[3])],
        [KeyboardButton(text=MENU[4])]])


def cats_kb():
    return kb(*[[(name, f"c:{key}")] for key, name in CATS.items()])


def list_kb(rows, prefix="p"):
    return [[(f"{p['name']} — {money(final(p))}", f"{prefix}:{p['id']}")] for p in rows]


def cart_view(user):
    rows = cart_rows(user)
    if not rows:
        return "🛒 Savat bo‘sh.", kb([("🛍 Katalog", "cats")]), 0
    total = sum(final(p) * p["qty"] for p in rows)
    lines = [f"• {html.escape(p['name'])}: {p['qty']} × {money(final(p))}" for p in rows]
    buttons = [[("➖", f"q:{p['id']}:-1"), (f"{p['name'][:20]} ({p['qty']})", f"p:{p['id']}"),
                ("➕", f"q:{p['id']}:1")] for p in rows]
    buttons += [[("✅ Buyurtma berish", "order")], [("🗑 Tozalash", "clear")]]
    text = "<b>Savat</b>\n" + "\n".join(lines) + f"\n\n<b>Jami: {money(total)}</b>"
    return text, kb(*buttons), total


class Order(StatesGroup):
    name = State()
    phone = State()
    address = State()
    confirm = State()


class Search(StatesGroup):
    text = State()


class Admin(StatesGroup):
    name = State()
    cat = State()
    price = State()
    descr = State()
    photo = State()
    value = State()


# ---------- mijoz ----------
@router.message(CommandStart())
async def start(m: Message, state: FSMContext):
    await state.clear()
    await m.answer("Assalomu alaykum! <b>Abdussalam Ashshab</b> do‘koniga xush kelibsiz.\n"
                   "Tabiat ne’matlari — siz uchun.", reply_markup=main_kb())


@router.message(Command("id"))
async def my_id(m: Message):
    await m.answer(f"ID: <code>{m.from_user.id}</code>")


@router.message(Command("cancel"))
async def cancel(m: Message, state: FSMContext):
    await state.clear()
    await m.answer("Bekor qilindi.", reply_markup=main_kb())


@router.message(F.text.in_(MENU))
async def menu(m: Message, state: FSMContext):
    await state.clear()
    if m.text == MENU[0]:
        await m.answer("Kategoriyani tanlang:", reply_markup=cats_kb())
    elif m.text == MENU[1]:
        text, markup, _ = cart_view(m.from_user.id)
        await m.answer(text, reply_markup=markup)
    elif m.text == MENU[2]:
        await state.set_state(Search.text)
        await m.answer("Mahsulot nomini yozing:")
    elif m.text == MENU[3]:
        rows = sql("SELECT * FROM orders WHERE user=? ORDER BY id DESC LIMIT 10", m.from_user.id)
        await m.answer("\n".join(
            f"№{o['id']} · {money(o['total'])} · {STATUS.get(o['status'], '🕓 Kutilmoqda')}" for o in rows)
            or "Hozircha buyurtma yo‘q.")
    else:
        await m.answer('Telegram: @abdussalam_ashshab\n'
                       '<a href="https://instagram.com/abdussalam_ashshab">Instagram</a>\n'
                       '<a href="https://youtube.com/@AbdussalamAshshab">YouTube</a>\n'
                       'TikTok va Facebook: Abdussalom A’shab')


@router.message(Search.text, F.text)
async def search(m: Message, state: FSMContext):
    word = m.text.strip().casefold()
    found = [p for p in sql("SELECT * FROM products WHERE active=1") if word in p["name"].casefold()]
    if not found:
        return await m.answer("Topilmadi. Boshqa nom yozing yoki /cancel bosing.")
    await state.clear()
    await m.answer("Natijalar:", reply_markup=kb(*list_kb(found[:20])))


@router.callback_query(F.data == "cats")
async def cats(c: CallbackQuery):
    await c.message.answer("Kategoriyani tanlang:", reply_markup=cats_kb())
    await c.answer()


@router.callback_query(F.data.startswith("c:"))
async def category(c: CallbackQuery):
    key = c.data.split(":")[1]
    rows = sql("SELECT * FROM products WHERE cat=? AND active=1", key)
    await c.message.answer(CATS[key] if rows else "Bu bo‘limda mahsulot yo‘q.",
                           reply_markup=kb(*list_kb(rows), [("⬅️ Kategoriyalar", "cats")]))
    await c.answer()


@router.callback_query(F.data.startswith("p:"))
async def show(c: CallbackQuery):
    p = product(int(c.data.split(":")[1]))
    if not p:
        return await c.answer("Mahsulot topilmadi", show_alert=True)
    price = f"<b>{money(final(p))}</b>"
    if p["disc"]:
        price += f"  <s>{money(p['price'])}</s>  (-{p['disc']}%)"
    text = f"<b>{html.escape(p['name'])}</b>\n{CATS[p['cat']]}\n{price}\n\n{html.escape(p['descr'])}"
    markup = kb([("🛒 Savatga qo‘shish", f"add:{p['id']}")], [("⬅️ Orqaga", f"c:{p['cat']}")])
    if p["photo"]:
        await c.message.answer_photo(p["photo"], caption=text, reply_markup=markup)
    else:
        await c.message.answer(text, reply_markup=markup)
    await c.answer()


@router.callback_query(F.data.startswith("add:"))
async def add(c: CallbackQuery):
    pid = int(c.data.split(":")[1])
    if not product(pid):
        return await c.answer("Mahsulot topilmadi", show_alert=True)
    sql("INSERT INTO cart VALUES(?,?,1) ON CONFLICT(user,pid) DO UPDATE SET qty=qty+1", c.from_user.id, pid)
    await c.answer("Savatga qo‘shildi ✅")


@router.callback_query(F.data.startswith("q:") | (F.data == "clear"))
async def change(c: CallbackQuery):
    user = c.from_user.id
    if c.data == "clear":
        sql("DELETE FROM cart WHERE user=?", user)
    else:
        _, pid, step = c.data.split(":")
        sql("UPDATE cart SET qty=qty+? WHERE user=? AND pid=?", int(step), user, int(pid))
        sql("DELETE FROM cart WHERE qty<1")
    text, markup, _ = cart_view(user)
    await c.message.edit_text(text, reply_markup=markup)
    await c.answer()


# ---------- buyurtma ----------
@router.callback_query(F.data == "order")
async def order_start(c: CallbackQuery, state: FSMContext):
    if not cart_rows(c.from_user.id):
        return await c.answer("Savat bo‘sh", show_alert=True)
    await state.set_state(Order.name)
    await c.message.answer("Ismingizni yozing (/cancel — bekor qilish):")
    await c.answer()


@router.message(Order.name, F.text)
async def order_name(m: Message, state: FSMContext):
    await state.update_data(name=m.text[:60])
    await state.set_state(Order.phone)
    await m.answer("Telefon raqamingiz:", reply_markup=ReplyKeyboardMarkup(
        resize_keyboard=True, keyboard=[[KeyboardButton(text="📱 Raqamni yuborish", request_contact=True)]]))


@router.message(Order.phone, F.contact | F.text)
async def order_phone(m: Message, state: FSMContext):
    phone = m.contact.phone_number if m.contact else m.text.strip()
    if not 9 <= sum(ch.isdigit() for ch in phone) <= 15 or len(phone) > 25:
        return await m.answer("Raqamni to‘g‘ri kiriting, masalan: +998901234567")
    await state.update_data(phone=phone)
    await state.set_state(Order.address)
    await m.answer("Yetkazib berish manzili:", reply_markup=ReplyKeyboardRemove())


@router.message(Order.address, F.text)
async def order_address(m: Message, state: FSMContext):
    await state.update_data(address=m.text[:250])
    await state.set_state(Order.confirm)
    d = await state.get_data()
    text, _, _ = cart_view(m.from_user.id)
    await m.answer(f"{text}\n\n{html.escape(d['name'])}\n{html.escape(d['phone'])}\n"
                   f"{html.escape(d['address'])}", reply_markup=kb([("✅ Tasdiqlash", "yes"), ("❌ Bekor", "cancel")]))


@router.callback_query(F.data == "cancel")
async def order_cancel(c: CallbackQuery, state: FSMContext):
    await state.clear()
    await c.message.answer("Bekor qilindi. Savat saqlanib qoldi.", reply_markup=main_kb())
    await c.answer()


@router.callback_query(Order.confirm, F.data == "yes")
async def order_done(c: CallbackQuery, state: FSMContext, bot: Bot):
    d = await state.get_data()
    await state.clear()
    rows = cart_rows(c.from_user.id)
    if not rows:
        return await c.answer("Savat bo‘sh", show_alert=True)
    total = sum(final(p) * p["qty"] for p in rows)
    info = "\n".join(f"{p['name']} × {p['qty']}" for p in rows)
    info += f"\n{d['name']}, {d['phone']}\n{d['address']}"
    oid = sql("INSERT INTO orders(user,info,total) VALUES(?,?,?)", c.from_user.id, info, total)
    sql("DELETE FROM cart WHERE user=?", c.from_user.id)
    await c.message.edit_reply_markup()
    await c.message.answer(f"Rahmat! Buyurtma №{oid} qabul uchun yuborildi. Tez orada bog‘lanamiz.",
                           reply_markup=main_kb())
    await c.answer()
    try:
        await bot.send_message(ADMIN_ID, f"🆕 <b>Buyurtma №{oid}</b>\n{html.escape(info)}\n"
                                         f"<b>{money(total)}</b>", reply_markup=status_kb(oid))
    except Exception:
        logging.exception("Adminga yuborilmadi (ADMIN_ID ni tekshiring va botga /start bosing)")


def status_kb(oid):
    return kb(*[[(label, f"st:{oid}:{key}")] for key, label in STATUS.items()])


# ---------- admin ----------
admin = Router()
admin.message.filter(F.from_user.id == ADMIN_ID)
admin.callback_query.filter(F.from_user.id == ADMIN_ID)


def admin_kb():
    return kb([("➕ Mahsulot qo‘shish", "a:add")], [("✏️ Mahsulotlar / chegirma", "a:list")],
              [("📦 Buyurtmalar", "a:orders")])


@admin.message(Command("admin"))
async def panel(m: Message, state: FSMContext):
    await state.clear()
    await m.answer("<b>Admin panel</b>", reply_markup=admin_kb())


@admin.callback_query(F.data.startswith("st:"))
async def set_status(c: CallbackQuery, bot: Bot):
    _, oid, key = c.data.split(":")
    sql("UPDATE orders SET status=? WHERE id=?", key, int(oid))
    order = sql("SELECT user FROM orders WHERE id=?", int(oid))[0]
    try:
        await bot.send_message(order["user"], f"Buyurtma №{oid}: {STATUS[key]}")
    except Exception:
        logging.warning("Mijozga xabar yetmadi")
    await c.answer(STATUS[key])


@admin.callback_query(F.data == "a:orders")
async def orders(c: CallbackQuery):
    rows = sql("SELECT * FROM orders ORDER BY id DESC LIMIT 10")
    for o in reversed(rows):
        await c.message.answer(f"<b>№{o['id']}</b> · {STATUS.get(o['status'], '🆕 Yangi')}\n"
                               f"{html.escape(o['info'])}\n{money(o['total'])}", reply_markup=status_kb(o["id"]))
    await c.answer(None if rows else "Buyurtma yo‘q")


@admin.callback_query(F.data == "a:add")
async def new_product(c: CallbackQuery, state: FSMContext):
    await state.set_state(Admin.name)
    await c.message.answer("Mahsulot nomi (/cancel — bekor qilish):")
    await c.answer()


@admin.message(Admin.name, F.text)
async def new_name(m: Message, state: FSMContext):
    await state.update_data(name=m.text[:50])
    await state.set_state(Admin.cat)
    await m.answer("Kategoriya:", reply_markup=kb(*[[(v, f"ac:{k}")] for k, v in CATS.items()]))


@admin.callback_query(Admin.cat, F.data.startswith("ac:"))
async def new_cat(c: CallbackQuery, state: FSMContext):
    await state.update_data(cat=c.data.split(":")[1])
    await state.set_state(Admin.price)
    await c.message.answer("Narxi (so‘mda, faqat raqam):")
    await c.answer()


def number(text):
    text = (text or "").replace(" ", "")
    return int(text) if text.isdecimal() and len(text) <= 9 else None


@admin.message(Admin.price)
async def new_price(m: Message, state: FSMContext):
    price = number(m.text)
    if not price:
        return await m.answer("Faqat raqam yozing, masalan: 75000")
    await state.update_data(price=price)
    await state.set_state(Admin.descr)
    await m.answer("Tavsif yozing (yo‘q bo‘lsa - yuboring):")


@admin.message(Admin.descr, F.text)
async def new_descr(m: Message, state: FSMContext):
    await state.update_data(descr="" if m.text == "-" else m.text[:700])
    await state.set_state(Admin.photo)
    await m.answer("Rasm yuboring (yo‘q bo‘lsa - yuboring):")


@admin.message(Admin.photo, F.photo | (F.text == "-"))
async def new_photo(m: Message, state: FSMContext):
    d = await state.get_data()
    photo = m.photo[-1].file_id if m.photo else None
    if "pid" in d:
        sql("UPDATE products SET photo=? WHERE id=?", photo, d["pid"])
    else:
        sql("INSERT INTO products(name,cat,price,descr,photo) VALUES(?,?,?,?,?)",
            d["name"], d["cat"], d["price"], d["descr"], photo)
    await state.clear()
    await m.answer("Saqlandi ✅", reply_markup=admin_kb())


@admin.callback_query(F.data == "a:list")
async def admin_list(c: CallbackQuery, state: FSMContext):
    await state.clear()
    rows = sql("SELECT * FROM products WHERE active=1")
    await c.message.answer("Mahsulotni tanlang:", reply_markup=kb(*list_kb(rows, "ap")))
    await c.answer()


@admin.callback_query(F.data.startswith("ap:"))
async def admin_product(c: CallbackQuery):
    p = product(int(c.data.split(":")[1]))
    if not p:
        return await c.answer("Mahsulot topilmadi", show_alert=True)
    i = p["id"]
    await c.message.answer(
        f"<b>{html.escape(p['name'])}</b>\nNarx: {money(p['price'])}\nChegirma: {p['disc']}%",
        reply_markup=kb([("🏷 Chegirma", f"ed:disc:{i}"), ("💰 Narx", f"ed:price:{i}")],
                        [("🖼 Rasm", f"ed:photo:{i}"), ("🗑 O‘chirish", f"del:{i}")]))
    await c.answer()


@admin.callback_query(F.data.startswith("ed:"))
async def edit(c: CallbackQuery, state: FSMContext):
    _, field, pid = c.data.split(":")
    await state.clear()
    await state.update_data(field=field, pid=int(pid))
    await state.set_state(Admin.photo if field == "photo" else Admin.value)
    ask = {"disc": "Chegirma foizi (0–90, 0 = bekor qilish):", "price": "Yangi narx:",
           "photo": "Yangi rasm yuboring (- = rasmsiz):"}
    await c.message.answer(ask[field])
    await c.answer()


@admin.message(Admin.value)
async def save_value(m: Message, state: FSMContext):
    d = await state.get_data()
    value = number(m.text)
    if value is None or (d["field"] == "disc" and value > 90) or (d["field"] == "price" and value == 0):
        return await m.answer("Noto‘g‘ri qiymat. Qayta yozing yoki /cancel.")
    column = "disc" if d["field"] == "disc" else "price"
    sql(f"UPDATE products SET {column}=? WHERE id=?", value, d["pid"])
    await state.clear()
    await m.answer("Saqlandi ✅", reply_markup=admin_kb())


@admin.callback_query(F.data.startswith("del:"))
async def delete(c: CallbackQuery):
    sql("UPDATE products SET active=0 WHERE id=?", int(c.data.split(":")[1]))
    await c.message.edit_text("O‘chirildi ✅", reply_markup=admin_kb())
    await c.answer()


async def main():
    logging.basicConfig(level=logging.INFO)
    if TOKEN.startswith("BU_YERGA"):
        raise SystemExit("bot.py ichiga BOTFATHER tokenini yozing")
    init_db()
    bot = Bot(TOKEN, default=DefaultBotProperties(parse_mode="HTML"))
    dp = Dispatcher()
    # admin birinchi: uning holatlari mijoz handlerlaridan oldin tekshiriladi.
    # /cancel, /start va menyu esa har qanday holatda ishlashi kerak.
    common = Router()
    common.message.register(start, CommandStart())
    common.message.register(cancel, Command("cancel"))
    common.message.register(menu, F.text.in_(MENU))
    dp.include_routers(common, admin, router)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
