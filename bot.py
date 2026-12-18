# -*- coding: utf-8 -*-
"""Telegram 自助下单机器人 —— 单文件部署版（适用于 Railway）

配置全部通过环境变量提供（BOT_TOKEN / ADMIN_IDS / USDT_ADDRESS / DB_PATH）。
"""

# -*- coding: utf-8 -*-
"""配置文件：优先读取环境变量（Railway 等平台），未设置时使用本地默认值。"""
import os
import json


def _parse_ids(raw):
    return [int(x.strip()) for x in raw.split(",") if x.strip().isdigit()]


# ============================================================
# 配置说明：环境变量优先；未设置时使用下方内置默认值，保证开箱即用。
# 这样即使 Railway 上的环境变量丢失，机器人也能正常启动。
# ============================================================

# 1. Telegram Bot Token
BOT_TOKEN = os.environ.get("BOT_TOKEN", "9218978695:AAFpekvT8wUDVIdcStTFba2nw7P0rO5SWes")

# 2. 管理员 Telegram 数字 ID（多个用逗号分隔）
ADMIN_IDS = _parse_ids(os.environ.get("ADMIN_IDS", "8795837520"))

# 3. 客服联系方式（客户点击「📞 联系客服」时看到的内容）
CUSTOMER_SERVICE_TEXT = os.environ.get(
    "CUSTOMER_SERVICE_TEXT",
    "📞 客服联系方式\n\n"
    "Telegram：@xiaous888\n"
    "服务时间：09:00 - 22:00\n\n"
    "下单/充值遇到问题，请把订单号或充值单号发给客服。"
)

# 4. USDT 充值设置
USDT_NETWORK = os.environ.get("USDT_NETWORK", "TRC20（波场）")
USDT_ADDRESS = os.environ.get("USDT_ADDRESS", "TAHsA7jRc7NvN3Bx5zUYAwDDMW88888888")
MIN_RECHARGE = float(os.environ.get("MIN_RECHARGE", "1.0"))
RECHARGE_TIP = os.environ.get(
    "RECHARGE_TIP",
    "转账后请粘贴交易哈希（TXID）或发送付款截图，管理员核对后余额自动到账。",
)
LOW_STOCK_THRESHOLD = int(os.environ.get("LOW_STOCK_THRESHOLD", "5"))

# 5. 数据库文件路径
#    固定用相对路径，避免 /data 目录在无持久化卷时不可写导致崩溃。
#    注意：平台重启后此文件可能重置，如需持久化请后续配置 Volume 并改回 /data/shop.db。
DB_PATH = "shop.db"

# 7. 频道自动同步：机器人设为频道管理员后，频道里发商品清单会自动更新价格表
#    CHANNEL_USERNAME 限定只同步该频道（留空则同步机器人所在的所有频道）
#    AUTO_SYNC_CHANNEL=0 可关闭自动同步
CHANNEL_USERNAME = os.environ.get("CHANNEL_USERNAME", "@xiaovape888")
AUTO_SYNC_CHANNEL = os.environ.get("AUTO_SYNC_CHANNEL", "1") != "0"

# 6. 首次启动写入的示例商品（之后以数据库为准，可用管理员命令修改）
#    可用环境变量 SEED_PRODUCTS 传 JSON 数组覆盖；或用 /import 命令导入真实商品
_seed_raw = os.environ.get("SEED_PRODUCTS")
if _seed_raw:
    try:
        SEED_PRODUCTS = json.loads(_seed_raw)
    except (ValueError, TypeError):
        SEED_PRODUCTS = []
else:
    SEED_PRODUCTS = [
        {"name": "示例商品 A", "spec": "规格示例 / 5%", "price": 25.0, "stock": 50, "category": "示例分类一"},
        {"name": "示例商品 B", "spec": "规格示例 / 3%", "price": 22.0, "stock": 30, "category": "示例分类一"},
        {"name": "示例商品 C", "spec": "规格示例 / 套装", "price": 60.0, "stock": 10, "category": "示例分类二"},
    ]


# -*- coding: utf-8 -*-
"""SQLite 数据层：用户余额、商品库存、充值记录、订单。"""
import json
import os
import sqlite3
import threading
from contextlib import contextmanager


_lock = threading.Lock()


@contextmanager
def _conn():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False, timeout=10)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db():
    # 确保数据库所在目录存在（Railway Volume 挂载点等场景）
    parent = os.path.dirname(os.path.abspath(DB_PATH))
    if parent:
        os.makedirs(parent, exist_ok=True)
    with _conn() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            user_id     INTEGER PRIMARY KEY,
            username    TEXT,
            balance     REAL NOT NULL DEFAULT 0,
            created_at  TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS products (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT NOT NULL,
            spec        TEXT DEFAULT '',
            price       REAL NOT NULL,
            stock       INTEGER NOT NULL DEFAULT 0,
            category    TEXT DEFAULT '默认',
            active      INTEGER NOT NULL DEFAULT 1,
            created_at  TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS recharge_requests (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id       INTEGER NOT NULL,
            amount        REAL NOT NULL,
            txid          TEXT DEFAULT '',
            proof_file_id TEXT,
            status        TEXT NOT NULL DEFAULT 'pending',
            created_at    TEXT DEFAULT CURRENT_TIMESTAMP,
            reviewed_by   INTEGER,
            reviewed_at   TEXT
        );
        CREATE TABLE IF NOT EXISTS orders (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id     INTEGER NOT NULL,
            items       TEXT NOT NULL,
            total       REAL NOT NULL,
            shipping    TEXT NOT NULL,
            status      TEXT NOT NULL DEFAULT 'pending',
            created_at  TEXT DEFAULT CURRENT_TIMESTAMP
        );
        """)
        # 兼容旧库：订单表增加快递单号列
        cols = {r["name"] for r in c.execute("PRAGMA table_info(orders)").fetchall()}
        if "tracking_no" not in cols:
            c.execute("ALTER TABLE orders ADD COLUMN tracking_no TEXT DEFAULT ''")
        count = c.execute("SELECT COUNT(*) FROM products").fetchone()[0]
        if count == 0 and SEED_PRODUCTS:
            for p in SEED_PRODUCTS:
                c.execute(
                    "INSERT INTO products(name,spec,price,stock,category) VALUES(?,?,?,?,?)",
                    (p["name"], p.get("spec", ""), p["price"], p.get("stock", 0), p.get("category", "默认")),
                )


# ---------- 用户 ----------
def ensure_user(user_id, username=""):
    with _conn() as c:
        c.execute("INSERT OR IGNORE INTO users(user_id,username) VALUES(?,?)", (user_id, username))


def get_user(user_id):
    with _conn() as c:
        r = c.execute("SELECT * FROM users WHERE user_id=?", (user_id,)).fetchone()
        return dict(r) if r else None


def get_balance(user_id):
    u = get_user(user_id)
    return u["balance"] if u else 0.0


# ---------- 商品 ----------
def get_products(active_only=True):
    with _conn() as c:
        sql = "SELECT * FROM products"
        if active_only:
            sql += " WHERE active=1"
        sql += " ORDER BY category, id"
        return [dict(r) for r in c.execute(sql).fetchall()]


def get_product(pid):
    with _conn() as c:
        r = c.execute("SELECT * FROM products WHERE id=?", (pid,)).fetchone()
        return dict(r) if r else None


def add_product(name, spec, price, stock, category):
    with _conn() as c:
        cur = c.execute(
            "INSERT INTO products(name,spec,price,stock,category) VALUES(?,?,?,?,?)",
            (name, spec, price, stock, category),
        )
        return cur.lastrowid


def set_stock(pid, stock):
    with _conn() as c:
        c.execute("UPDATE products SET stock=? WHERE id=?", (stock, pid))


def set_price(pid, price):
    with _conn() as c:
        c.execute("UPDATE products SET price=? WHERE id=?", (price, pid))


def toggle_product(pid):
    with _conn() as c:
        c.execute("UPDATE products SET active = 1 - active WHERE id=?", (pid,))


# ---------- 充值 ----------
def create_recharge(user_id, amount, txid, proof_file_id=None):
    with _conn() as c:
        cur = c.execute(
            "INSERT INTO recharge_requests(user_id,amount,txid,proof_file_id) VALUES(?,?,?,?)",
            (user_id, amount, txid, proof_file_id),
        )
        return cur.lastrowid


def get_recharge(rid):
    with _conn() as c:
        r = c.execute("SELECT * FROM recharge_requests WHERE id=?", (rid,)).fetchone()
        return dict(r) if r else None


def pending_recharges():
    with _conn() as c:
        return [dict(r) for r in c.execute(
            "SELECT * FROM recharge_requests WHERE status='pending' ORDER BY id"
        ).fetchall()]


def decide_recharge(rid, decision, admin_id):
    """decision: approved / rejected。返回该充值记录，若已处理则返回 None。"""
    with _lock, _conn() as c:
        r = c.execute("SELECT * FROM recharge_requests WHERE id=?", (rid,)).fetchone()
        if not r or r["status"] != "pending":
            return None
        if decision == "approved":
            c.execute("UPDATE users SET balance=balance+? WHERE user_id=?", (r["amount"], r["user_id"]))
        c.execute(
            "UPDATE recharge_requests SET status=?, reviewed_by=?, reviewed_at=CURRENT_TIMESTAMP WHERE id=?",
            (decision, admin_id, rid),
        )
        updated = c.execute("SELECT * FROM recharge_requests WHERE id=?", (rid,)).fetchone()
        return dict(updated)


# ---------- 订单 ----------
def place_order(user_id, pid, qty, shipping):
    """原子操作：校验余额和库存 -> 扣款 -> 减库存 -> 生成订单。"""
    with _lock, _conn() as c:
        p = c.execute("SELECT * FROM products WHERE id=? AND active=1", (pid,)).fetchone()
        if not p:
            return False, "商品不存在或已下架"
        total = round(p["price"] * qty, 2)
        u = c.execute("SELECT balance FROM users WHERE user_id=?", (user_id,)).fetchone()
        if not u:
            return False, "用户数据异常，请先发送 /start"
        if p["stock"] < qty:
            return False, f"库存不足，当前仅剩 {p['stock']} 件"
        if u["balance"] + 1e-9 < total:
            return False, f"余额不足：需 {total:.2f} USDT，当前 {u['balance']:.2f} USDT"
        c.execute("UPDATE users SET balance=balance-? WHERE user_id=?", (total, user_id))
        c.execute("UPDATE products SET stock=stock-? WHERE id=?", (qty, pid))
        items = [{
            "id": p["id"], "name": p["name"], "spec": p["spec"],
            "price": p["price"], "qty": qty,
        }]
        cur = c.execute(
            "INSERT INTO orders(user_id,items,total,shipping) VALUES(?,?,?,?)",
            (user_id, json.dumps(items, ensure_ascii=False), total, shipping),
        )
        return True, cur.lastrowid


def recent_orders(limit=20):
    with _conn() as c:
        return [dict(r) for r in c.execute(
            "SELECT * FROM orders ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()]


def get_order(oid):
    with _conn() as c:
        r = c.execute("SELECT * FROM orders WHERE id=?", (oid,)).fetchone()
        return dict(r) if r else None


def user_orders(user_id, limit=20):
    with _conn() as c:
        return [dict(r) for r in c.execute(
            "SELECT * FROM orders WHERE user_id=? ORDER BY id DESC LIMIT ?", (user_id, limit)
        ).fetchall()]


STATE_CN = {"pending": "待发货", "shipped": "已发货", "completed": "已完成", "cancelled": "已取消"}


def update_order(oid, status=None, tracking_no=None):
    """更新订单状态/单号。status=cancelled 时自动退款并回补库存。返回 (是否成功, 提示)。"""
    with _lock, _conn() as c:
        o = c.execute("SELECT * FROM orders WHERE id=?", (oid,)).fetchone()
        if not o:
            return False, "订单不存在"
        if o["status"] in ("completed", "cancelled"):
            return False, "订单已结束，不能修改"

        if status == "cancelled":
            c.execute("UPDATE users SET balance=balance+? WHERE user_id=?", (o["total"], o["user_id"]))
            for item in json.loads(o["items"]):
                c.execute("UPDATE products SET stock=stock+? WHERE id=?", (item["qty"], item["id"]))
            c.execute("UPDATE orders SET status='cancelled' WHERE id=?", (oid,))
            return True, f"订单 #{oid} 已取消，{o['total']:.2f} USDT 已退回余额，库存已恢复"

        if status == "shipped" and o["status"] != "shipped":
            tno = tracking_no if tracking_no is not None else o["tracking_no"]
            c.execute("UPDATE orders SET status='shipped', tracking_no=? WHERE id=?", (tno, oid))
            return True, f"订单 #{oid} 已标记为已发货"
        if status == "completed" and o["status"] != "completed":
            c.execute("UPDATE orders SET status='completed' WHERE id=?", (oid,))
            return True, f"订单 #{oid} 已完成"
        if tracking_no is not None and status is None:
            c.execute("UPDATE orders SET tracking_no=? WHERE id=?", (tracking_no, oid))
            return True, f"订单 #{oid} 快递单号已更新"
        return False, "状态未变化或无效"


def import_products(rows, replace=False):
    """批量导入商品。rows 为 (名称,规格,价格,库存,分类) 元组列表。"""
    ok, errors = 0, []
    with _lock, _conn() as c:
        if replace:
            c.execute("DELETE FROM products")
        for i, row in enumerate(rows, 1):
            try:
                name, spec, price, stock, category = row
                c.execute(
                    "INSERT INTO products(name,spec,price,stock,category) VALUES(?,?,?,?,?)",
                    (name.strip(), spec.strip(), float(price), int(stock), (category or "默认").strip()),
                )
                ok += 1
            except Exception as exc:
                errors.append(f"第 {i} 行：{exc}")
    return ok, errors


def upsert_products(rows, category=None):
    """按名称同步商品：同名则更新价格/规格/库存并重新上架，新名则插入。
    rows 为 (名称,规格,价格,库存[,分类]) 元组。返回 (新增数, 更新数)。"""
    added = updated = 0
    with _lock, _conn() as c:
        for row in rows:
            name, spec, price, stock = row[0], row[1], row[2], row[3]
            cat = row[4] if len(row) > 4 else (category or "默认")
            name = str(name).strip()
            if not name:
                continue
            existing = c.execute(
                "SELECT id FROM products WHERE name=?", (name,)
            ).fetchone()
            if existing:
                c.execute(
                    "UPDATE products SET spec=?,price=?,stock=?,category=?,active=1 WHERE id=?",
                    (str(spec).strip(), float(price), int(stock), str(cat).strip(), existing["id"]),
                )
                updated += 1
            else:
                c.execute(
                    "INSERT INTO products(name,spec,price,stock,category,active) VALUES(?,?,?,?,?,1)",
                    (name, str(spec).strip(), float(price), int(stock), str(cat).strip()),
                )
                added += 1
    return added, updated


def low_stock(threshold=5):
    with _conn() as c:
        return [dict(r) for r in c.execute(
            "SELECT * FROM products WHERE active=1 AND stock<=? ORDER BY stock,id", (threshold,)
        ).fetchall()]


# -*- coding: utf-8 -*-
"""Telegram 自助下单机器人（USDT 充值 + 余额 + 管理员审核）

入口：python3 bot.py
"""
import json
import logging
import re

from telegram import (Update, InlineKeyboardButton, InlineKeyboardMarkup,
                      ReplyKeyboardMarkup)
from telegram.ext import (Application, ApplicationBuilder, CommandHandler,
                          CallbackQueryHandler, MessageHandler,
                          ConversationHandler, ContextTypes, filters)


logging.basicConfig(
    format="%(asctime)s %(levelname)s %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

# 会话状态
(RECHARGE_AMOUNT, RECHARGE_TXID,
 ORDER_PRODUCT, ORDER_QTY, ORDER_INFO, ORDER_CONFIRM) = range(6)

# 主菜单按钮文字
M_PRICE = "💰 价格查询"
M_STOCK = "📦 库存查询"
M_CONTACT = "📞 联系客服"
M_RECHARGE = "💵 充值"
M_ORDER = "🛒 立即下单"
MENU_LABELS = {M_PRICE, M_STOCK, M_CONTACT, M_RECHARGE, M_ORDER}


def is_admin(uid: int) -> bool:
    return uid in ADMIN_IDS


def main_menu() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        [[M_PRICE, M_STOCK], [M_RECHARGE, M_ORDER], [M_CONTACT]],
        resize_keyboard=True,
    )


def msg(update: Update):
    return update.message or update.effective_message


async def notify_admins(context: ContextTypes.DEFAULT_TYPE, text: str, markup=None):
    for aid in ADMIN_IDS:
        try:
            await context.bot.send_message(aid, text, reply_markup=markup)
        except Exception as exc:
            logger.warning("通知管理员 %s 失败: %s", aid, exc)


async def notify_user(context: ContextTypes.DEFAULT_TYPE, uid: int, text: str):
    try:
        await context.bot.send_message(uid, text, reply_markup=main_menu())
    except Exception as exc:
        logger.warning("通知用户 %s 失败: %s", uid, exc)


# ============================================================
# 基础命令 / 主菜单
# ============================================================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    u = update.effective_user
    ensure_user(u.id, u.username or u.first_name)
    bal = get_balance(u.id)
    text = (
        f"你好，{u.first_name}！欢迎光临。\n\n"
        f"当前余额：{bal:.2f} USDT\n\n"
        "请选择下方功能："
    )
    await update.message.reply_text(text, reply_markup=main_menu())


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "使用说明：\n\n"
        "1. 点击「💵 充值」获取 USDT 收款地址，转账后提交交易哈希或付款截图。\n"
        "2. 管理员审核通过后，余额自动到账。\n"
        "3. 点击「🛒 立即下单」选择商品、填写数量和收货信息，确认后扣款下单。\n"
        "4. 余额不足时会提示先充值。\n\n"
        "查询自己的订单：/myorders\n\n"
        "管理员命令：/admin /addproduct /import /stock /price /orders /ship /recharges /lowstock\n"
        "取消当前操作：/cancel"
    )
    await update.message.reply_text(text, reply_markup=main_menu())


async def balance_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    ensure_user(update.effective_user.id, update.effective_user.username or "")
    bal = get_balance(update.effective_user.id)
    await update.message.reply_text(
        f"你的余额：{bal:.2f} USDT", reply_markup=main_menu()
    )


async def myorders_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    orders = user_orders(update.effective_user.id, 20)
    if not orders:
        await update.message.reply_text("你还没有订单。", reply_markup=main_menu())
        return
    lines = ["📋 我的订单", ""]
    for o in orders:
        items = "、".join(f"{i['name']} x{i['qty']}" for i in json.loads(o["items"]))
        lines.append(
            f"#{o['id']} [{STATE_CN.get(o['status'], o['status'])}] "
            f"{o['total']:.2f} USDT · {o['created_at']}\n"
            f"  {items}\n"
            f"  收货：{o['shipping']}"
        )
        if o["tracking_no"]:
            lines.append(f"  快递单号：{o['tracking_no']}")
        lines.append("")
    await update.message.reply_text("\n".join(lines), reply_markup=main_menu())


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await msg(update).reply_text("已取消当前操作。", reply_markup=main_menu())
    return ConversationHandler.END


async def on_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """非会话状态下的主菜单文字分发。"""
    text = update.message.text.strip()
    if text == M_PRICE:
        await show_prices(update)
    elif text == M_STOCK:
        await show_stock(update)
    elif text == M_CONTACT:
        await update.message.reply_text(CUSTOMER_SERVICE_TEXT, reply_markup=main_menu())
    else:
        await update.message.reply_text(
            "请点击下方按钮操作，或发送 /help 查看说明。", reply_markup=main_menu()
        )


# ------------------------------------------------------------
# 频道自动同步：解析频道里发的商品清单
# ------------------------------------------------------------
# 匹配形如「品名  数字/单位」的商品行，价格支持小数，单位后允许括号备注
_CHANNEL_ITEM_RE = re.compile(
    r"^\s*(?P<name>.+?)\s{1,}(?P<price>\d+(?:\.\d+)?)\s*/\s*(?P<unit>[支颗盒瓶个条罐])\s*(?P<note>[（(].*)?$"
)
# 匹配分类标题行，如「彩虹仓：韵达7」「卡卡仓: 京东12」
_CHANNEL_CAT_RE = re.compile(r"^\s*(?P<cat>[^\s:：]{1,10}[仓柜库区])\s*[:：]")


def parse_channel_text(text):
    """从频道文本解析商品，返回 [(名称,规格,价格,库存,分类), ...]。"""
    rows = []
    category = "频道商品"
    for line in (text or "").splitlines():
        line = line.rstrip()
        if not line.strip():
            continue
        cm = _CHANNEL_CAT_RE.match(line)
        if cm:
            category = cm.group("cat").strip()
            continue
        m = _CHANNEL_ITEM_RE.match(line)
        if not m:
            continue
        name = m.group("name").strip()
        # 跳过明显是说明/网址/纯符号的行
        if not name or name.startswith(("http", "@", "⚠", "❗", "禁区", "快递")):
            continue
        price = float(m.group("price"))
        unit = m.group("unit")
        note = (m.group("note") or "").strip()
        spec = f"{unit}{note}" if note else unit
        rows.append((name, spec, price, 9999, category))
    return rows


async def on_channel_post(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """频道新消息：自动解析商品清单并同步到价格表。"""
    if not AUTO_SYNC_CHANNEL:
        return
    chat = update.effective_chat
    # 限定频道：只处理指定频道（按 @用户名 或数字 id 匹配）
    if CHANNEL_USERNAME:
        want = str(CHANNEL_USERNAME).lstrip("@").lower()
        got = (getattr(chat, "username", "") or "").lower()
        if got and got != want:
            return
    text = None
    if update.channel_post:
        text = update.channel_post.text or update.channel_post.caption
    elif update.edited_channel_post:
        text = update.edited_channel_post.text or update.edited_channel_post.caption
    if not text:
        return
    rows = parse_channel_text(text)
    if not rows:
        return
    added, updated = upsert_products(rows)
    logger.info("频道同步：新增 %d，更新 %d", added, updated)
    await notify_admins(
        context,
        f"📥 已从频道同步商品清单：\n新增 {added} 件，更新 {updated} 件。\n"
        f"客户现在查询价格即可看到最新商品。",
    )


async def sync_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """管理员手动触发：把「名称 价格/单位」文本同步进价格表。"""
    if not is_admin(update.effective_user.id):
        return
    text = update.message.text or ""
    text = text.split(" ", 1)[1].strip() if " " in text else ""
    rows = parse_channel_text(text)
    if not rows:
        await update.message.reply_text(
            "没解析到商品。请用这个格式，每行一个：\n"
            "/sync 名称 价格/单位\n例如：\n"
            "/sync a38 50/支\n冰熊 57/支\n6X蛋 21/颗（三颗起发）"
        )
        return
    added, updated = upsert_products(rows)
    await update.message.reply_text(f"✅ 同步完成：新增 {added} 件，更新 {updated} 件。")


def _group_products(products):
    groups = {}
    for p in products:
        groups.setdefault(p["category"], []).append(p)
    return groups


async def show_prices(update: Update):
    products = get_products(active_only=True)
    if not products:
        await update.message.reply_text("暂时没有上架商品，请联系客服。", reply_markup=main_menu())
        return
    lines = ["💰 价格表", ""]
    for cat, items in _group_products(products).items():
        lines.append(f"【{cat}】")
        for p in items:
            spec = f" | {p['spec']}" if p["spec"] else ""
            lines.append(f"#{p['id']} {p['name']}{spec}")
            lines.append(f"   单价：{p['price']:.2f} USDT")
        lines.append("")
    lines.append("点击「🛒 立即下单」开始选购。")
    await update.message.reply_text("\n".join(lines), reply_markup=main_menu())


async def show_stock(update: Update):
    products = get_products(active_only=True)
    if not products:
        await update.message.reply_text("暂时没有商品库存信息。", reply_markup=main_menu())
        return
    lines = ["📦 仓库库存", ""]
    for cat, items in _group_products(products).items():
        lines.append(f"【{cat}】")
        for p in items:
            state = "有货" if p["stock"] > 0 else "缺货"
            lines.append(f"#{p['id']} {p['name']} — 库存 {p['stock']} 件（{state}）")
        lines.append("")
    await update.message.reply_text("\n".join(lines), reply_markup=main_menu())


# ============================================================
# 充值流程
# ============================================================
async def recharge_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "💵 USDT 充值说明\n\n"
        f"网络：{USDT_NETWORK}\n"
        f"收款地址：\n{USDT_ADDRESS}\n\n"
        f"最低充值：{MIN_RECHARGE:.2f} USDT\n"
        f"{RECHARGE_TIP}\n\n"
        "请输入本次充值金额（USDT）："
    )
    await msg(update).reply_text(text)
    return RECHARGE_AMOUNT


async def recharge_amount(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    if text in MENU_LABELS:
        await update.message.reply_text("请先完成充值填写，或发送 /cancel 取消。")
        return RECHARGE_AMOUNT
    try:
        amount = float(text)
    except ValueError:
        await update.message.reply_text("金额格式不对，请只输入数字，例如 50：")
        return RECHARGE_AMOUNT
    if amount < MIN_RECHARGE:
        await update.message.reply_text(f"最低充值 {MIN_RECHARGE:.2f} USDT，请重新输入：")
        return RECHARGE_AMOUNT
    context.user_data["recharge_amount"] = round(amount, 2)
    await update.message.reply_text(
        "请发送转账哈希（TXID）或备注；也可以直接发送付款截图。\n"
        "发送 /cancel 可取消。"
    )
    return RECHARGE_TXID


async def recharge_txid(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    amount = context.user_data.get("recharge_amount", 0)
    if update.message.photo:
        proof = update.message.photo[-1].file_id
        txid = (update.message.caption or "").strip() or "（用户发送了付款截图）"
    else:
        proof = None
        txid = update.message.text.strip()
        if txid in MENU_LABELS:
            await update.message.reply_text("请发送交易哈希或付款截图，或 /cancel 取消。")
            return RECHARGE_TXID

    rid = create_recharge(uid, amount, txid, proof)
    uname = update.effective_user.username or update.effective_user.first_name
    kb = InlineKeyboardMarkup([[
        InlineKeyboardButton("✅ 通过", callback_data=f"adm_appr:{rid}"),
        InlineKeyboardButton("❌ 拒绝", callback_data=f"adm_rej:{rid}"),
    ]])
    await notify_admins(
        context,
        f"🆕 新充值申请\n单号：#{rid}\n用户：{uname}（{uid}）\n"
        f"金额：{amount:.2f} USDT\n凭证：{txid}",
        markup=kb,
    )
    if proof:
        for aid in ADMIN_IDS:
            try:
                await context.bot.send_photo(aid, proof, caption=f"充值单 #{rid} 的付款截图")
            except Exception:
                pass
    await update.message.reply_text(
        f"✅ 充值申请已提交（单号 #{rid}），请等待管理员审核。\n"
        "审核通过后余额自动到账。",
        reply_markup=main_menu(),
    )
    context.user_data.clear()
    return ConversationHandler.END


# ============================================================
# 下单流程
# ============================================================
async def order_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    products = get_products(active_only=True)
    if not products:
        await msg(update).reply_text("暂时没有商品可下单，请联系客服。", reply_markup=main_menu())
        return ConversationHandler.END
    context.user_data["order"] = {}
    buttons = [
        [InlineKeyboardButton(
            f"#{p['id']} {p['name']}（{p['price']:.2f} USDT）",
            callback_data=f"ord_sel:{p['id']}",
        )]
        for p in products
    ]
    buttons.append([InlineKeyboardButton("❌ 取消", callback_data="ord_cancel")])
    await msg(update).reply_text(
        f"当前余额：{get_balance(update.effective_user.id):.2f} USDT\n\n请选择商品：",
        reply_markup=InlineKeyboardMarkup(buttons),
    )
    return ORDER_PRODUCT


async def order_select(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if q.data == "ord_cancel":
        context.user_data.clear()
        await q.edit_message_text("已取消下单。")
        return ConversationHandler.END
    pid = int(q.data.split(":")[1])
    p = get_product(pid)
    if not p or not p["active"]:
        await q.edit_message_text("该商品已下架，请重新下单。")
        return ConversationHandler.END
    context.user_data["order"]["pid"] = pid
    context.user_data["order"]["product"] = p
    await q.edit_message_text(
        f"已选择：{p['name']} | {p['spec']}\n"
        f"单价：{p['price']:.2f} USDT，库存 {p['stock']} 件。\n\n"
        "请输入购买数量（数字）："
    )
    return ORDER_QTY


async def order_qty(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    if text in MENU_LABELS:
        await update.message.reply_text("请先完成下单，或发送 /cancel 取消。")
        return ORDER_QTY
    try:
        qty = int(text)
    except ValueError:
        await update.message.reply_text("数量必须是整数，请重新输入：")
        return ORDER_QTY
    if qty <= 0:
        await update.message.reply_text("数量必须大于 0，请重新输入：")
        return ORDER_QTY
    p = context.user_data["order"]["product"]
    if qty > p["stock"]:
        await update.message.reply_text(f"库存不足，当前仅剩 {p['stock']} 件，请重新输入：")
        return ORDER_QTY
    context.user_data["order"]["qty"] = qty
    await update.message.reply_text(
        "请填写收货信息（收件人、地址、电话等，可一段话写完）："
    )
    return ORDER_INFO


async def order_info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    shipping = update.message.text.strip()
    if shipping in MENU_LABELS:
        await update.message.reply_text("请先填写收货信息，或发送 /cancel 取消。")
        return ORDER_INFO
    o = context.user_data["order"]
    o["shipping"] = shipping
    p = o["product"]
    total = round(p["price"] * o["qty"], 2)
    o["total"] = total
    bal = get_balance(update.effective_user.id)
    summary = (
        "📋 订单确认\n\n"
        f"商品：{p['name']} | {p['spec']}\n"
        f"数量：{o['qty']} 件\n"
        f"合计：{total:.2f} USDT\n"
        f"当前余额：{bal:.2f} USDT\n"
        f"收货信息：{shipping}\n"
    )
    if bal + 1e-9 < total:
        kb = InlineKeyboardMarkup([[
            InlineKeyboardButton("💵 去充值", callback_data="ord_torecharge"),
            InlineKeyboardButton("❌ 取消", callback_data="ord_cancel"),
        ]])
        await update.message.reply_text(
            summary + f"\n⚠️ 余额不足，还差 {total - bal:.2f} USDT，请先充值。",
            reply_markup=kb,
        )
    else:
        kb = InlineKeyboardMarkup([[
            InlineKeyboardButton("✅ 确认下单", callback_data="ord_confirm"),
            InlineKeyboardButton("❌ 取消", callback_data="ord_cancel"),
        ]])
        await update.message.reply_text(summary + "\n确认无误请点击「确认下单」。", reply_markup=kb)
    return ORDER_CONFIRM


async def order_confirm_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if q.data == "ord_cancel":
        context.user_data.clear()
        await q.edit_message_text("已取消下单。")
        return ConversationHandler.END
    if q.data == "ord_torecharge":
        context.user_data.clear()
        await q.edit_message_text("请先点击「💵 充值」完成充值，再重新下单。")
        return ConversationHandler.END

    o = context.user_data.get("order", {})
    uid = update.effective_user.id
    ok, result = place_order(uid, o.get("pid"), o.get("qty"), o.get("shipping", ""))
    if not ok:
        await q.edit_message_text(f"下单失败：{result}\n请重新下单或先充值。")
        context.user_data.clear()
        return ConversationHandler.END

    oid = result
    uname = update.effective_user.username or update.effective_user.first_name
    await q.edit_message_text(
        f"✅ 下单成功！订单号 #{oid}\n合计 {o['total']:.2f} USDT 已从余额扣除。\n"
        "我们会尽快为你发货，订单状态可联系客服查询。"
    )
    await notify_user(
        context, uid,
        f"✅ 订单 #{oid} 已提交成功！\n商品：{o['product']['name']} x {o['qty']}\n"
        f"合计：{o['total']:.2f} USDT\n收货信息：{o['shipping']}",
    )
    await notify_admins(
        context,
        f"🛒 新订单 #{oid}\n用户：{uname}（{uid}）\n"
        f"商品：{o['product']['name']} x {o['qty']}\n"
        f"合计：{o['total']:.2f} USDT\n收货信息：{o['shipping']}\n"
        f"处理：/ship {oid} 单号（发货）或回复此消息用面板操作",
    )
    low = low_stock(LOW_STOCK_THRESHOLD)
    if low:
        lines = ["⚠️ 低库存提醒，请及时补货：", ""]
        for p in low:
            lines.append(f"#{p['id']} {p['name']} — 仅剩 {p['stock']} 件")
        await notify_admins(context, "\n".join(lines))
    context.user_data.clear()
    return ConversationHandler.END


# ============================================================
# 管理员
# ============================================================
def admin_kb():
    pending = len(pending_recharges())
    low = len(low_stock(LOW_STOCK_THRESHOLD))
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(f"💰 审核充值（{pending} 条待审）", callback_data="adm_recharges")],
        [InlineKeyboardButton("📋 订单管理（点订单可发货/完成/退款）", callback_data="adm_orders")],
        [InlineKeyboardButton(f"📦 商品管理（{low} 种低库存）", callback_data="adm_products")],
        [InlineKeyboardButton("❌ 关闭面板", callback_data="adm_close")],
    ])


async def admin_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("无权限。")
        return
    await update.message.reply_text("管理员面板：", reply_markup=admin_kb())


async def admin_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if not is_admin(q.from_user.id):
        await q.answer("无权限", show_alert=True)
        return
    data = q.data

    if data == "adm_close":
        await q.edit_message_text("管理员面板已关闭。")
        return

    if data == "adm_recharges":
        pending = pending_recharges()
        if not pending:
            await q.edit_message_text("没有待审核的充值记录。", reply_markup=admin_kb())
            return
        lines = ["待审核充值：", ""]
        buttons = []
        for r in pending:
            lines.append(
                f"#{r['id']} 用户 {r['user_id']} | {r['amount']:.2f} USDT | {r['txid']}"
            )
            buttons.append([
                InlineKeyboardButton(f"✅ 通过 #{r['id']}", callback_data=f"adm_appr:{r['id']}"),
                InlineKeyboardButton(f"❌ 拒绝 #{r['id']}", callback_data=f"adm_rej:{r['id']}"),
            ])
        buttons.append([InlineKeyboardButton("🔙 返回", callback_data="adm_back")])
        await q.edit_message_text("\n".join(lines), reply_markup=InlineKeyboardMarkup(buttons))
        return

    if data.startswith("adm_appr:") or data.startswith("adm_rej:"):
        action = "approved" if data.startswith("adm_appr:") else "rejected"
        rid = int(data.split(":")[1])
        record = decide_recharge(rid, action, q.from_user.id)
        if not record:
            await q.answer("该记录已处理或不存在", show_alert=True)
            return
        label = "已通过" if action == "approved" else "已拒绝"
        await q.edit_message_text(f"充值单 #{rid} {label}。", reply_markup=admin_kb())
        status = "已到账" if action == "approved" else "被拒绝，请核对转账信息后重新提交"
        await notify_user(
            context, record["user_id"],
            f"💵 你的充值单 #{rid} {status}。金额 {record['amount']:.2f} USDT。",
        )
        return

    if data == "adm_orders":
        orders = recent_orders(20)
        if not orders:
            await q.edit_message_text("还没有订单。", reply_markup=admin_kb())
            return
        lines = ["📋 订单管理（点订单可操作）：", ""]
        buttons = []
        for o in orders:
            cn = STATE_CN.get(o["status"], o["status"])
            lines.append(
                f"#{o['id']} [{cn}] 用户 {o['user_id']} | {o['total']:.2f} USDT | {o['created_at']}"
            )
            buttons.append([InlineKeyboardButton(
                f"#{o['id']} {cn} — 查看/处理", callback_data=f"adm_order:{o['id']}"
            )])
        buttons.append([InlineKeyboardButton("🔙 返回", callback_data="adm_back")])
        await q.edit_message_text("\n".join(lines), reply_markup=InlineKeyboardMarkup(buttons))
        return

    if data.startswith("adm_order:"):
        oid = int(data.split(":")[1])
        o = get_order(oid)
        if not o:
            await q.answer("订单不存在", show_alert=True)
            return
        cn = STATE_CN.get(o["status"], o["status"])
        items = "、".join(f"{i['name']} x{i['qty']}" for i in json.loads(o["items"]))
        text = (
            f"📋 订单 #{oid}\n\n"
            f"状态：{cn}\n"
            f"用户：{o['user_id']}\n"
            f"金额：{o['total']:.2f} USDT\n"
            f"商品：{items}\n"
            f"收货：{o['shipping']}\n"
            f"快递单号：{o['tracking_no'] or '（未填写）'}\n"
            f"下单时间：{o['created_at']}"
        )
        if o["status"] in ("completed", "cancelled"):
            kb = InlineKeyboardMarkup([[InlineKeyboardButton("🔙 返回订单列表", callback_data="adm_orders")]])
        else:
            kb = InlineKeyboardMarkup([
                [InlineKeyboardButton("📦 标记发货", callback_data=f"adm_ship:{oid}"),
                 InlineKeyboardButton("✏️ 填快递单号", callback_data=f"adm_track:{oid}")],
                [InlineKeyboardButton("✅ 完成订单", callback_data=f"adm_done:{oid}"),
                 InlineKeyboardButton("❌ 取消并退款", callback_data=f"adm_cancel:{oid}")],
                [InlineKeyboardButton("🔙 返回订单列表", callback_data="adm_orders")],
            ])
        await q.edit_message_text(text, reply_markup=kb)
        return

    if data.startswith(("adm_ship:", "adm_done:", "adm_cancel:", "adm_cancel_yes:")):
        action, oid_str = data.split(":")
        oid = int(oid_str)
        o = get_order(oid)
        if not o:
            await q.answer("订单不存在", show_alert=True)
            return
        if action == "adm_cancel":
            await q.edit_message_text(
                f"⚠️ 确认取消订单 #{oid}？\n将退还 {o['total']:.2f} USDT 给客户并恢复库存。",
                reply_markup=InlineKeyboardMarkup([
                    [InlineKeyboardButton("✅ 确认取消退款", callback_data=f"adm_cancel_yes:{oid}"),
                     InlineKeyboardButton("🔙 返回", callback_data=f"adm_order:{oid}")],
                ]),
            )
            return
        if action == "adm_cancel_yes":
            ok, info = update_order(oid, status="cancelled")
        elif action == "adm_ship":
            ok, info = update_order(oid, status="shipped")
        else:
            ok, info = update_order(oid, status="completed")
        if not ok:
            await q.answer(info, show_alert=True)
            return
        await q.edit_message_text(f"✅ {info}", reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🔙 返回订单列表", callback_data="adm_orders")],
        ]))
        if action == "adm_ship":
            note = f"\n快递单号：{o['tracking_no']}" if o["tracking_no"] else ""
            user_text = f"📦 你的订单 #{oid} 已发货！{note}\n收到后请确认，有问题联系客服。"
        elif action == "adm_done":
            user_text = f"✅ 你的订单 #{oid} 已完成，感谢惠顾！"
        else:
            user_text = f"❌ 你的订单 #{oid} 已取消，{o['total']:.2f} USDT 已退回余额。"
        await notify_user(context, o["user_id"], user_text)
        return

    if data.startswith("adm_track:"):
        oid = data.split(":")[1]
        await q.edit_message_text(
            f"请发送命令填写快递单号：\n/ship {oid} 你的单号\n例如：/ship {oid} SF1234567890"
        )
        return

    if data == "adm_products":
        products = get_products(active_only=False)
        lines = ["商品列表：", ""]
        buttons = []
        for p in products:
            state = "上架" if p["active"] else "下架"
            lines.append(
                f"#{p['id']} {p['name']} | {p['price']:.2f} USDT | "
                f"库存 {p['stock']} | {state}"
            )
            buttons.append([
                InlineKeyboardButton(f"改库存 #{p['id']}", callback_data=f"adm_stock:{p['id']}"),
                InlineKeyboardButton(f"上架/下架 #{p['id']}", callback_data=f"adm_toggle:{p['id']}"),
            ])
        buttons.append([InlineKeyboardButton("🔙 返回", callback_data="adm_back")])
        await q.edit_message_text("\n".join(lines), reply_markup=InlineKeyboardMarkup(buttons))
        return

    if data.startswith("adm_stock:"):
        pid = data.split(":")[1]
        await q.edit_message_text(
            f"请发送命令修改库存：\n/stock {pid} 新库存数量\n例如：/stock {pid} 100"
        )
        return

    if data.startswith("adm_toggle:"):
        pid = int(data.split(":")[1])
        toggle_product(pid)
        await q.answer("已切换上架状态")
        products = get_products(active_only=False)
        lines = ["商品列表：", ""]
        for p in products:
            state = "上架" if p["active"] else "下架"
            lines.append(f"#{p['id']} {p['name']} | {p['price']:.2f} | 库存 {p['stock']} | {state}")
        buttons = []
        for p in products:
            buttons.append([
                InlineKeyboardButton(f"改库存 #{p['id']}", callback_data=f"adm_stock:{p['id']}"),
                InlineKeyboardButton(f"上架/下架 #{p['id']}", callback_data=f"adm_toggle:{p['id']}"),
            ])
        buttons.append([InlineKeyboardButton("🔙 返回", callback_data="adm_back")])
        await q.edit_message_text("\n".join(lines), reply_markup=InlineKeyboardMarkup(buttons))
        return

    if data == "adm_back":
        await q.edit_message_text("管理员面板：", reply_markup=admin_kb())
        return


async def addproduct_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        return
    try:
        raw = update.message.text.split(" ", 1)[1]
        name, spec, price, stock, category = [x.strip() for x in raw.split("|")]
        pid = add_product(name, spec, float(price), int(stock), category)
        await update.message.reply_text(f"✅ 已添加商品 #{pid}：{name}")
    except Exception:
        await update.message.reply_text(
            "格式：/addproduct 名称|规格|价格|库存|分类\n"
            "例如：/addproduct 测试商品|5%|25|50|热门"
        )


async def stock_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        return
    try:
        _, pid, n = update.message.text.split()
        set_stock(int(pid), int(n))
        await update.message.reply_text(f"✅ 商品 #{pid} 库存已改为 {n}")
    except Exception:
        await update.message.reply_text("格式：/stock 商品ID 新库存数量")


async def price_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        return
    try:
        _, pid, p = update.message.text.split()
        set_price(int(pid), float(p))
        await update.message.reply_text(f"✅ 商品 #{pid} 价格已改为 {p} USDT")
    except Exception:
        await update.message.reply_text("格式：/price 商品ID 新价格")


async def orders_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        return
    orders = recent_orders(20)
    if not orders:
        await update.message.reply_text("还没有订单。")
        return
    lines = ["最近订单：", ""]
    for o in orders:
        cn = STATE_CN.get(o["status"], o["status"])
        lines.append(
            f"#{o['id']} [{cn}] 用户 {o['user_id']} | {o['total']:.2f} USDT | "
            f"{o['created_at']}\n  {o['shipping']}"
            + (f"\n  快递单号：{o['tracking_no']}" if o["tracking_no"] else "")
        )
    await update.message.reply_text("\n".join(lines))


async def recharges_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        return
    pending = pending_recharges()
    if not pending:
        await update.message.reply_text("没有待审核的充值记录。")
        return
    lines = ["待审核充值：", ""]
    for r in pending:
        lines.append(f"#{r['id']} 用户 {r['user_id']} | {r['amount']:.2f} USDT | {r['txid']}")
    await update.message.reply_text("\n".join(lines), reply_markup=admin_kb())


async def ship_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """管理员发货：/ship 订单号 快递单号（自动标记已发货并通知客户）"""
    if not is_admin(update.effective_user.id):
        return
    try:
        parts = update.message.text.split(maxsplit=2)
        oid, tno = int(parts[1]), parts[2].strip()
    except Exception:
        await update.message.reply_text("格式：/ship 订单号 快递单号\n例如：/ship 1 SF1234567890")
        return
    o = get_order(oid)
    if not o:
        await update.message.reply_text("订单不存在。")
        return
    if o["status"] in ("completed", "cancelled"):
        await update.message.reply_text("该订单已结束，不能发货。")
        return
    ok, info = update_order(oid, status="shipped", tracking_no=tno)
    if not ok:
        ok, info = update_order(oid, tracking_no=tno)
    await update.message.reply_text(f"✅ {info}，快递单号：{tno}")
    await notify_user(
        context, o["user_id"],
        f"📦 你的订单 #{oid} 已发货！\n快递单号：{tno}\n收到后如有问题联系客服。",
    )


async def import_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """管理员批量导入：每行 名称|规格|价格|库存|分类；开头加 replace 表示先清空旧商品。"""
    if not is_admin(update.effective_user.id):
        return
    try:
        raw = update.message.text.split(" ", 1)[1].strip()
    except Exception:
        await update.message.reply_text(
            "格式：/import [replace]\n名称|规格|价格|库存|分类\n名称|规格|价格|库存|分类\n...\n\n"
            "示例：\n/import replace\n产品A|5%|25|50|热门\n产品B|3%|20|30|常规"
        )
        return
    replace = False
    if raw.lower().startswith("replace"):
        replace = True
        raw = raw[len("replace"):].strip()
    rows, bad = [], []
    for i, line in enumerate(raw.splitlines(), 1):
        line = line.strip()
        if not line:
            continue
        parts = [x.strip() for x in line.split("|")]
        if len(parts) != 5:
            bad.append(f"第 {i} 行字段数不对")
            continue
        try:
            float(parts[2]); int(parts[3])
        except ValueError:
            bad.append(f"第 {i} 行价格/库存不是数字")
            continue
        rows.append(tuple(parts))
    if not rows:
        await update.message.reply_text("没有解析到有效商品。\n" + "\n".join(bad))
        return
    ok, errors = import_products(rows, replace=replace)
    msg_text = f"✅ 成功导入 {ok} 件商品" + ("（已清空旧商品）" if replace else "")
    if bad or errors:
        msg_text += "\n失败项：\n" + "\n".join(bad + errors)
    await update.message.reply_text(msg_text)


async def lowstock_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        return
    low = low_stock(LOW_STOCK_THRESHOLD)
    if not low:
        await update.message.reply_text("库存充足，没有低于预警线的商品。")
        return
    lines = [f"⚠️ 库存 ≤ {LOW_STOCK_THRESHOLD} 的商品：", ""]
    for p in low:
        lines.append(f"#{p['id']} {p['name']} — 仅剩 {p['stock']} 件")
    await update.message.reply_text("\n".join(lines))


# ============================================================
# 组装
# ============================================================
def build_app() -> Application:
    init_db()
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    # 管理员回调放在会话前面，确保管理员按钮优先响应
    app.add_handler(CallbackQueryHandler(admin_callback, pattern=r"^adm_"))

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("balance", balance_cmd))
    app.add_handler(CommandHandler("myorders", myorders_cmd))
    app.add_handler(CommandHandler("admin", admin_cmd))
    app.add_handler(CommandHandler("addproduct", addproduct_cmd))
    app.add_handler(CommandHandler("import", import_cmd))
    app.add_handler(CommandHandler("stock", stock_cmd))
    app.add_handler(CommandHandler("price", price_cmd))
    app.add_handler(CommandHandler("orders", orders_cmd))
    app.add_handler(CommandHandler("ship", ship_cmd))
    app.add_handler(CommandHandler("recharges", recharges_cmd))
    app.add_handler(CommandHandler("lowstock", lowstock_cmd))
    app.add_handler(CommandHandler("sync", sync_cmd))
    # 频道消息监听（需把机器人设为频道管理员），放在普通文本处理器之前
    app.add_handler(MessageHandler(filters.ChatType.CHANNEL, on_channel_post))

    conv = ConversationHandler(
        entry_points=[
            MessageHandler(filters.TEXT & ~filters.COMMAND & filters.Regex(r"^💵 充值$"), recharge_start),
            MessageHandler(filters.TEXT & ~filters.COMMAND & filters.Regex(r"^🛒 立即下单$"), order_start),
            CommandHandler("recharge", recharge_start),
            CommandHandler("order", order_start),
        ],
        states={
            RECHARGE_AMOUNT: [MessageHandler(filters.TEXT & ~filters.COMMAND, recharge_amount)],
            RECHARGE_TXID: [MessageHandler((filters.TEXT | filters.PHOTO) & ~filters.COMMAND, recharge_txid)],
            ORDER_PRODUCT: [CallbackQueryHandler(order_select, pattern=r"^ord_")],
            ORDER_QTY: [MessageHandler(filters.TEXT & ~filters.COMMAND, order_qty)],
            ORDER_INFO: [MessageHandler(filters.TEXT & ~filters.COMMAND, order_info)],
            ORDER_CONFIRM: [CallbackQueryHandler(order_confirm_cb, pattern=r"^ord_")],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
        per_user=True,
        per_chat=True,
    )
    app.add_handler(conv)
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_text))
    return app


if __name__ == "__main__":
    if not BOT_TOKEN or BOT_TOKEN.startswith("在这里填入"):
        raise SystemExit("请通过环境变量 BOT_TOKEN 设置 Bot Token，并配置 ADMIN_IDS")
    application = build_app()
    logger.info("机器人已启动，正在轮询...")
    application.run_polling(drop_pending_updates=True)
