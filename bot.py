# -*- coding: utf-8 -*-
"""Telegram 自助下单机器人（安全配置版）。

敏感配置仅从环境变量读取；不要将真实 Token、收款地址或管理员 ID 提交到 Git。
"""
import os
from decimal import Decimal, InvalidOperation


def _parse_ids(raw):
    return [int(x.strip()) for x in raw.split(",") if x.strip().isdigit()]


def _env_bool(name, default=False):
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def parse_money(value, minimum=0, maximum=1_000_000):
    """把用户输入转换为有限、保留两位小数的金额。"""
    try:
        amount = Decimal(str(value).strip())
    except (InvalidOperation, ValueError):
        raise ValueError("金额格式不正确")
    if not amount.is_finite():
        raise ValueError("金额格式不正确")
    if amount < Decimal(str(minimum)) or amount > Decimal(str(maximum)):
        raise ValueError(f"金额必须在 {minimum} 到 {maximum} 之间")
    return float(amount.quantize(Decimal("0.01")))


def parse_quantity(value, maximum=10000):
    try:
        qty = int(str(value).strip())
    except (TypeError, ValueError):
        raise ValueError("数量必须是整数")
    if qty <= 0 or qty > maximum:
        raise ValueError(f"数量必须在 1 到 {maximum} 之间")
    return qty


BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
ADMIN_IDS = _parse_ids(os.getenv("ADMIN_IDS", ""))
CUSTOMER_SERVICE_TEXT = os.getenv(
    "CUSTOMER_SERVICE_TEXT",
    "📞 客服联系方式\n\n"
    "Telegram：@xiaous888\n"
    "服务时间：09:00 - 22:00\n\n"
    "下单/充值遇到问题，请把订单号或充值单号发给客服。",
)
# 点「复制客服号」按钮时单独发出的纯文本（便于长按复制）
CUSTOMER_SERVICE_COPY = os.getenv("CUSTOMER_SERVICE_COPY", "@xiaous888")
ORDER_REMINDER = os.getenv(
    "ORDER_REMINDER",
    "⚠️ 下单前请确认商品、数量和收货信息；如有疑问请先联系客服。",
)
USDT_NETWORK = os.getenv("USDT_NETWORK", "TRC20（波场）")
USDT_ADDRESS = os.getenv("USDT_ADDRESS", "").strip()
MIN_RECHARGE = float(os.getenv("MIN_RECHARGE", "1"))
MAX_RECHARGE = float(os.getenv("MAX_RECHARGE", "100000"))
RECHARGE_TIP = os.getenv(
    "RECHARGE_TIP",
    "转账后请提交交易哈希（TXID）或付款截图，管理员核对后到账。",
)
LOW_STOCK_THRESHOLD = int(os.getenv("LOW_STOCK_THRESHOLD", "5"))
# 数据持久化：优先用显式 DB_PATH；否则若 Railway 挂载了 Volume，自动把数据库放进 Volume；
# 都没有才用本地 shop.db（本地文件在 Railway 重新部署后会丢失）。
_db_path_env = os.getenv("DB_PATH", "").strip()
_volume_mount = os.getenv("RAILWAY_VOLUME_MOUNT_PATH", "").strip()
if _db_path_env:
    DB_PATH = _db_path_env
elif _volume_mount:
    DB_PATH = os.path.join(_volume_mount, "shop.db")
else:
    DB_PATH = "shop.db"

AUTO_SYNC_CHANNEL = _env_bool("AUTO_SYNC_CHANNEL", True)
CHANNEL_USERNAME = os.getenv("CHANNEL_USERNAME", "xiaoxiaoUUUUU").strip().lstrip("@") or "xiaoxiaoUUUUU"
ORDER_GROUP_CHAT_ID = os.getenv("ORDER_GROUP_CHAT_ID", "").strip()

# 你的真实仓库清单（频道里发的仓库标题）。机器人按这些名字归类商品。
WAREHOUSES = [
    "宾利仓", "小野仓", "明星仓", "财神仓", "雪茄仓", "果园仓",
    "哈夫克", "哈夫克仓", "轩尼诗", "轩尼诗仓", "极端仓", "A6仓", "香蕉仓",
    "吉仓", "吉仓库", "沃尔玛", "沃尔玛仓", "青玄仓", "韩品仓",
    "A7仓", "A8仓", "卡卡仓", "墨白仓", "九龙仓", "山禾仓", "彩虹仓",
    "活动仓", "精工系列", "老黑仓", "老黑精工", "老白仓", "老白精工",
    "老灰仓", "老灰精工", "老马仓",
    "墨白仓一仓", "墨白仓二仓", "墨白仓三仓", "墨白仓四仓",
    "山禾一仓", "山禾二仓",
]

# 6. 首次启动写入的种子商品（来自频道真实价格；之后以频道同步/数据库为准）
SEED_PRODUCTS = [
    # --- 宾利仓 (14) ---
    {"name": "高维", "spec": "支", "price": 67, "stock": 9999, "category": "宾利仓"},
    {"name": "鸭嘴", "spec": "支", "price": 50, "stock": 9999, "category": "宾利仓"},
    {"name": "鸭X", "spec": "支", "price": 51, "stock": 9999, "category": "宾利仓"},
    {"name": "冰熊", "spec": "支", "price": 55, "stock": 9999, "category": "宾利仓"},
    {"name": "板砖", "spec": "支", "price": 60, "stock": 9999, "category": "宾利仓"},
    {"name": "冰爆", "spec": "支", "price": 67, "stock": 9999, "category": "宾利仓"},
    {"name": "比熊", "spec": "支", "price": 50, "stock": 9999, "category": "宾利仓"},
    {"name": "小野", "spec": "支", "price": 55, "stock": 9999, "category": "宾利仓"},
    {"name": "星空", "spec": "支", "price": 80, "stock": 9999, "category": "宾利仓"},
    {"name": "坦克", "spec": "支", "price": 55, "stock": 9999, "category": "宾利仓"},
    {"name": "菘a38", "spec": "支", "price": 58, "stock": 9999, "category": "宾利仓"},
    {"name": "菘a66", "spec": "支", "price": 60, "stock": 9999, "category": "宾利仓"},
    {"name": "卡比龙", "spec": "支", "price": 63, "stock": 9999, "category": "宾利仓"},
    {"name": "巴博", "spec": "支", "price": 110, "stock": 9999, "category": "宾利仓"},
    # --- 小野仓 (14) ---
    {"name": "小野", "spec": "支", "price": 55, "stock": 9999, "category": "小野仓"},
    {"name": "柚子独角兽", "spec": "支", "price": 50, "stock": 9999, "category": "小野仓"},
    {"name": "高维", "spec": "支", "price": 66, "stock": 9999, "category": "小野仓"},
    {"name": "雪茄大板砖1w", "spec": "支", "price": 60, "stock": 9999, "category": "小野仓"},
    {"name": "冰爆1.2k", "spec": "支", "price": 66, "stock": 9999, "category": "小野仓"},
    {"name": "鸭嘴兽", "spec": "支", "price": 53, "stock": 9999, "category": "小野仓"},
    {"name": "鸭嘴兽X", "spec": "支", "price": 53, "stock": 9999, "category": "小野仓"},
    {"name": "菘A66双响炮", "spec": "支", "price": 66, "stock": 9999, "category": "小野仓"},
    {"name": "冰熊2w", "spec": "支", "price": 58, "stock": 9999, "category": "小野仓"},
    {"name": "崧A29", "spec": "支", "price": 63, "stock": 9999, "category": "小野仓"},
    {"name": "雪茄积木蛋", "spec": "支", "price": 53, "stock": 9999, "category": "小野仓"},
    {"name": "崧A38", "spec": "支", "price": 57, "stock": 9999, "category": "小野仓"},
    {"name": "冰熊2.8w", "spec": "支", "price": 66, "stock": 9999, "category": "小野仓"},
    {"name": "新款雪茄大板砖2w", "spec": "支", "price": 60, "stock": 9999, "category": "小野仓"},
    # --- 明星仓 (26) ---
    {"name": "relxGA4", "spec": "支", "price": 53, "stock": 9999, "category": "明星仓"},
    {"name": "relx小彩条", "spec": "支", "price": 63, "stock": 9999, "category": "明星仓"},
    {"name": "relx1.0大板砖", "spec": "支", "price": 55, "stock": 9999, "category": "明星仓"},
    {"name": "relx2.0大板砖", "spec": "支", "price": 83, "stock": 9999, "category": "明星仓"},
    {"name": "relx ACE", "spec": "支", "price": 85, "stock": 9999, "category": "明星仓"},
    {"name": "relx 1.0套装", "spec": "套", "price": 78, "stock": 9999, "category": "明星仓"},
    {"name": "relx 3.0套装", "spec": "套", "price": 110, "stock": 9999, "category": "明星仓"},
    {"name": "relx 3代积木杆", "spec": "套", "price": 73, "stock": 9999, "category": "明星仓"},
    {"name": "relx 3.5蛋", "spec": "盒", "price": 78, "stock": 9999, "category": "明星仓"},
    {"name": "relx 2.2蛋", "spec": "盒", "price": 75, "stock": 9999, "category": "明星仓"},
    {"name": "relx能量盒杆子", "spec": "根", "price": 85, "stock": 9999, "category": "明星仓"},
    {"name": "relx能量盒蛋", "spec": "盒", "price": 63, "stock": 9999, "category": "明星仓"},
    {"name": "relx 三颗装", "spec": "粒", "price": 63, "stock": 9999, "category": "明星仓"},
    {"name": "relx 单颗", "spec": "粒（3粒起发）", "price": 33, "stock": 9999, "category": "明星仓"},
    {"name": "relx plus杆", "spec": "根", "price": 170, "stock": 9999, "category": "明星仓"},
    {"name": "鸭嘴兽", "spec": "支", "price": 47, "stock": 9999, "category": "明星仓"},
    {"name": "鸭嘴兽X", "spec": "支", "price": 53, "stock": 9999, "category": "明星仓"},
    {"name": "高维1.8", "spec": "支", "price": 65, "stock": 9999, "category": "明星仓"},
    {"name": "莱爆3.0", "spec": "支", "price": 66, "stock": 9999, "category": "明星仓"},
    {"name": "冰熊2w", "spec": "支", "price": 66, "stock": 9999, "category": "明星仓"},
    {"name": "冰爆1.2w", "spec": "支", "price": 77, "stock": 9999, "category": "明星仓"},
    {"name": "A38", "spec": "支", "price": 60, "stock": 9999, "category": "明星仓"},
    {"name": "A66", "spec": "支", "price": 63, "stock": 9999, "category": "明星仓"},
    {"name": "yooz蛋", "spec": "粒（3粒起发）", "price": 19, "stock": 9999, "category": "明星仓"},
    {"name": "刻米杆", "spec": "根", "price": 35, "stock": 9999, "category": "明星仓"},
    {"name": "6p", "spec": "粒（3粒起发）", "price": 21, "stock": 9999, "category": "明星仓"},
    # --- 财神仓 (19) ---
    {"name": "柚子板砖", "spec": "支", "price": 65, "stock": 9999, "category": "财神仓"},
    {"name": "崧a38", "spec": "支", "price": 59, "stock": 9999, "category": "财神仓"},
    {"name": "雪茄大板砖", "spec": "支", "price": 67, "stock": 9999, "category": "财神仓"},
    {"name": "冰爆12000口", "spec": "支", "price": 70, "stock": 9999, "category": "财神仓"},
    {"name": "冰熊传奇10k", "spec": "支", "price": 51, "stock": 9999, "category": "财神仓"},
    {"name": "冰熊20000口", "spec": "支", "price": 70, "stock": 9999, "category": "财神仓"},
    {"name": "鸭嘴2代", "spec": "支", "price": 60, "stock": 9999, "category": "财神仓"},
    {"name": "独角兽", "spec": "支", "price": 61, "stock": 9999, "category": "财神仓"},
    {"name": "小火箭", "spec": "支", "price": 57, "stock": 9999, "category": "财神仓"},
    {"name": "悦刻ACE 30k", "spec": "支", "price": 95, "stock": 9999, "category": "财神仓"},
    {"name": "悦刻积木3.5口", "spec": "支", "price": 80, "stock": 9999, "category": "财神仓"},
    {"name": "正品高维1.8口", "spec": "支", "price": 70, "stock": 9999, "category": "财神仓"},
    {"name": "正品比熊SOLO", "spec": "支", "price": 59, "stock": 9999, "category": "财神仓"},
    {"name": "悦刻板砖", "spec": "支", "price": 85, "stock": 9999, "category": "财神仓"},
    {"name": "冰熊弹6.0S", "spec": "粒（3粒起发）", "price": 21, "stock": 9999, "category": "财神仓"},
    {"name": "冰熊弹6pIus", "spec": "粒（3粒起发）", "price": 21, "stock": 9999, "category": "财神仓"},
    {"name": "Gowif高维弹", "spec": "粒（3粒起发）", "price": 19, "stock": 9999, "category": "财神仓"},
    {"name": "悦刻外贸弹", "spec": "粒（3粒起发）", "price": 30, "stock": 9999, "category": "财神仓"},
    {"name": "柚子六代蛋", "spec": "粒（3粒起发）", "price": 21, "stock": 9999, "category": "财神仓"},
    # --- 雪茄仓 (20) ---
    {"name": "A38", "spec": "支", "price": 53, "stock": 9999, "category": "雪茄仓"},
    {"name": "X鸭嘴", "spec": "支", "price": 53, "stock": 9999, "category": "雪茄仓"},
    {"name": "鸭嘴", "spec": "支", "price": 53, "stock": 9999, "category": "雪茄仓"},
    {"name": "板砖", "spec": "支", "price": 63, "stock": 9999, "category": "雪茄仓"},
    {"name": "新板砖", "spec": "支", "price": 63, "stock": 9999, "category": "雪茄仓"},
    {"name": "冰爆", "spec": "支", "price": 65, "stock": 9999, "category": "雪茄仓"},
    {"name": "米鹿", "spec": "支", "price": 58, "stock": 9999, "category": "雪茄仓"},
    {"name": "高维", "spec": "支", "price": 61, "stock": 9999, "category": "雪茄仓"},
    {"name": "冰熊传奇", "spec": "支", "price": 55, "stock": 9999, "category": "雪茄仓"},
    {"name": "冰熊两万", "spec": "支", "price": 61, "stock": 9999, "category": "雪茄仓"},
    {"name": "冰熊2.8万", "spec": "支", "price": 65, "stock": 9999, "category": "雪茄仓"},
    {"name": "柚子乐高", "spec": "支", "price": 43, "stock": 9999, "category": "雪茄仓"},
    {"name": "冰熊12K", "spec": "支", "price": 57, "stock": 9999, "category": "雪茄仓"},
    {"name": "柚子独角兽", "spec": "支", "price": 59, "stock": 9999, "category": "雪茄仓"},
    {"name": "柚子六代蛋", "spec": "粒（3粒起发）", "price": 21, "stock": 9999, "category": "雪茄仓"},
    {"name": "冰熊6.0puls蛋", "spec": "粒（3粒起发）", "price": 21, "stock": 9999, "category": "雪茄仓"},
    {"name": "bubb巴博", "spec": "套", "price": 130, "stock": 9999, "category": "雪茄仓"},
    {"name": "雪加积木", "spec": "套", "price": 58, "stock": 9999, "category": "雪茄仓"},
    {"name": "雪茄积木蛋", "spec": "套", "price": 43, "stock": 9999, "category": "雪茄仓"},
    {"name": "正品悦刻海外杆6puls", "spec": "支", "price": 198, "stock": 9999, "category": "雪茄仓"},
    # --- 果园仓 (14) ---
    {"name": "a29", "spec": "支", "price": 62, "stock": 9999, "category": "果园仓"},
    {"name": "米鹿", "spec": "支", "price": 29, "stock": 9999, "category": "果园仓"},
    {"name": "乐高", "spec": "支", "price": 29, "stock": 9999, "category": "果园仓"},
    {"name": "冰爆", "spec": "支", "price": 63, "stock": 9999, "category": "果园仓"},
    {"name": "板砖", "spec": "支", "price": 58, "stock": 9999, "category": "果园仓"},
    {"name": "老鸭嘴", "spec": "支", "price": 45, "stock": 9999, "category": "果园仓"},
    {"name": "悦克积木蛋", "spec": "盒", "price": 38, "stock": 9999, "category": "果园仓"},
    {"name": "悦克积木套", "spec": "套", "price": 50, "stock": 9999, "category": "果园仓"},
    {"name": "小野双吸", "spec": "支", "price": 60, "stock": 9999, "category": "果园仓"},
    {"name": "冰熊两万口", "spec": "支", "price": 45, "stock": 9999, "category": "果园仓"},
    {"name": "冰熊12k", "spec": "支", "price": 45, "stock": 9999, "category": "果园仓"},
    {"name": "巴博三代蛋", "spec": "盒", "price": 69, "stock": 9999, "category": "果园仓"},
    {"name": "巴博三代杆", "spec": "支", "price": 59, "stock": 9999, "category": "果园仓"},
    {"name": "冰熊6P", "spec": "粒（3粒起发）", "price": 21, "stock": 9999, "category": "果园仓"},
    # --- 哈夫克 (8) ---
    {"name": "A29", "spec": "支", "price": 61, "stock": 9999, "category": "哈夫克"},
    {"name": "大板砖", "spec": "支", "price": 60, "stock": 9999, "category": "哈夫克"},
    {"name": "鸭嘴", "spec": "支", "price": 50, "stock": 9999, "category": "哈夫克"},
    {"name": "冰熊两万", "spec": "支", "price": 60, "stock": 9999, "category": "哈夫克"},
    {"name": "冰熊12K", "spec": "支", "price": 57, "stock": 9999, "category": "哈夫克"},
    {"name": "巴博", "spec": "支", "price": 120, "stock": 9999, "category": "哈夫克"},
    {"name": "积木套装", "spec": "套", "price": 55, "stock": 9999, "category": "哈夫克"},
    {"name": "积木蛋", "spec": "盒", "price": 40, "stock": 9999, "category": "哈夫克"},
    # --- 轩尼诗 (21) ---
    {"name": "小火箭", "spec": "支", "price": 50, "stock": 9999, "category": "轩尼诗"},
    {"name": "冰熊20k", "spec": "支", "price": 53, "stock": 9999, "category": "轩尼诗"},
    {"name": "冰熊28k", "spec": "支", "price": 60, "stock": 9999, "category": "轩尼诗"},
    {"name": "冰爆1.2w", "spec": "支", "price": 62, "stock": 9999, "category": "轩尼诗"},
    {"name": "崧A29", "spec": "支", "price": 56, "stock": 9999, "category": "轩尼诗"},
    {"name": "崧A38", "spec": "支", "price": 52, "stock": 9999, "category": "轩尼诗"},
    {"name": "崧A55", "spec": "支", "price": 56, "stock": 9999, "category": "轩尼诗"},
    {"name": "崧盒（新版）", "spec": "支", "price": 44, "stock": 9999, "category": "轩尼诗"},
    {"name": "麋鹿", "spec": "支", "price": 38, "stock": 9999, "category": "轩尼诗"},
    {"name": "雪茄鸭嘴兽", "spec": "支", "price": 42, "stock": 9999, "category": "轩尼诗"},
    {"name": "悦刻Ace", "spec": "支", "price": 80, "stock": 9999, "category": "轩尼诗"},
    {"name": "悦刻彩条", "spec": "支", "price": 53, "stock": 9999, "category": "轩尼诗"},
    {"name": "悦刻Maxgo", "spec": "支", "price": 38, "stock": 9999, "category": "轩尼诗"},
    {"name": "柚子独角兽", "spec": "支", "price": 49, "stock": 9999, "category": "轩尼诗"},
    {"name": "小野外星人", "spec": "支", "price": 50, "stock": 9999, "category": "轩尼诗"},
    {"name": "乐米", "spec": "支", "price": 53, "stock": 9999, "category": "轩尼诗"},
    {"name": "莱米爆", "spec": "支", "price": 54, "stock": 9999, "category": "轩尼诗"},
    {"name": "鸭嘴X", "spec": "支", "price": 50, "stock": 9999, "category": "轩尼诗"},
    {"name": "悦刻ace杆子", "spec": "支", "price": 100, "stock": 9999, "category": "轩尼诗"},
    {"name": "悦刻Ace蛋", "spec": "盒", "price": 60, "stock": 9999, "category": "轩尼诗"},
    {"name": "雪茄大板砖二代", "spec": "支", "price": 53, "stock": 9999, "category": "轩尼诗"},
    # --- 极端仓 (11) ---
    {"name": "冰爆", "spec": "支", "price": 65, "stock": 9999, "category": "极端仓"},
    {"name": "板砖", "spec": "支", "price": 63, "stock": 9999, "category": "极端仓"},
    {"name": "高维", "spec": "支", "price": 65, "stock": 9999, "category": "极端仓"},
    {"name": "米粒", "spec": "支", "price": 32, "stock": 9999, "category": "极端仓"},
    {"name": "VTV爆", "spec": "支", "price": 53, "stock": 9999, "category": "极端仓"},
    {"name": "悦刻12000", "spec": "支", "price": 56, "stock": 9999, "category": "极端仓"},
    {"name": "悦刻16000杆", "spec": "支", "price": 75, "stock": 9999, "category": "极端仓"},
    {"name": "悦刻板砖两万口", "spec": "支", "price": 75, "stock": 9999, "category": "极端仓"},
    {"name": "冰熊两万口", "spec": "支", "price": 58, "stock": 9999, "category": "极端仓"},
    {"name": "悦刻单颗", "spec": "粒（3粒起发）", "price": 31, "stock": 9999, "category": "极端仓"},
    {"name": "小S通配单颗", "spec": "粒（3粒起发）", "price": 16, "stock": 9999, "category": "极端仓"},
    # --- A6仓 (25) ---
    {"name": "冰爆", "spec": "支", "price": 68, "stock": 9999, "category": "A6仓"},
    {"name": "高维", "spec": "支", "price": 70, "stock": 9999, "category": "A6仓"},
    {"name": "PP爆", "spec": "支", "price": 55, "stock": 9999, "category": "A6仓"},
    {"name": "崧A55", "spec": "支", "price": 63, "stock": 9999, "category": "A6仓"},
    {"name": "悦刻ACE", "spec": "支", "price": 90, "stock": 9999, "category": "A6仓"},
    {"name": "冰熊2W", "spec": "支", "price": 61, "stock": 9999, "category": "A6仓"},
    {"name": "冰熊冰钻", "spec": "支", "price": 65, "stock": 9999, "category": "A6仓"},
    {"name": "小野3w", "spec": "支", "price": 73, "stock": 9999, "category": "A6仓"},
    {"name": "柚子板砖", "spec": "支", "price": 65, "stock": 9999, "category": "A6仓"},
    {"name": "VTV爆", "spec": "支", "price": 47, "stock": 9999, "category": "A6仓"},
    {"name": "崧A38", "spec": "支", "price": 55, "stock": 9999, "category": "A6仓"},
    {"name": "鸭嘴兽", "spec": "支", "price": 53, "stock": 9999, "category": "A6仓"},
    {"name": "鸭嘴兽X", "spec": "支", "price": 55, "stock": 9999, "category": "A6仓"},
    {"name": "柚子独角兽", "spec": "支", "price": 56, "stock": 9999, "category": "A6仓"},
    {"name": "雪加板砖二代", "spec": "支", "price": 65, "stock": 9999, "category": "A6仓"},
    {"name": "雪茄板砖一代", "spec": "支", "price": 63, "stock": 9999, "category": "A6仓"},
    {"name": "莱米小胖丁", "spec": "支", "price": 81, "stock": 9999, "category": "A6仓"},
    {"name": "悦刻Lumi", "spec": "支", "price": 78, "stock": 9999, "category": "A6仓"},
    {"name": "悦刻ACE弹", "spec": "粒", "price": 65, "stock": 9999, "category": "A6仓"},
    {"name": "悦刻ACE杆", "spec": "支", "price": 120, "stock": 9999, "category": "A6仓"},
    {"name": "冰熊6P", "spec": "粒（3粒起发）", "price": 22, "stock": 9999, "category": "A6仓"},
    {"name": "UFO", "spec": "粒（3粒起发）", "price": 31, "stock": 9999, "category": "A6仓"},
    {"name": "悦刻单颗", "spec": "粒（3粒起发）", "price": 31, "stock": 9999, "category": "A6仓"},
    {"name": "冰熊通用杆", "spec": "支", "price": 40, "stock": 9999, "category": "A6仓"},
    {"name": "悦刻PLUS杆", "spec": "支", "price": 155, "stock": 9999, "category": "A6仓"},
    # --- 香蕉仓 (9) ---
    {"name": "鸭嘴兽", "spec": "支", "price": 55, "stock": 9999, "category": "香蕉仓"},
    {"name": "冰爆", "spec": "支", "price": 85, "stock": 9999, "category": "香蕉仓"},
    {"name": "莱爆", "spec": "支", "price": 65, "stock": 9999, "category": "香蕉仓"},
    {"name": "大板砖", "spec": "支", "price": 70, "stock": 9999, "category": "香蕉仓"},
    {"name": "冰熊2w", "spec": "支", "price": 65, "stock": 9999, "category": "香蕉仓"},
    {"name": "冰熊传奇", "spec": "支", "price": 53, "stock": 9999, "category": "香蕉仓"},
    {"name": "悦刻蛋", "spec": "颗（3颗起发）", "price": 31, "stock": 9999, "category": "香蕉仓"},
    {"name": "冰熊6.0s", "spec": "颗（3颗起发）", "price": 23, "stock": 9999, "category": "香蕉仓"},
    {"name": "冰熊6.0puls", "spec": "颗（3颗起发）", "price": 24, "stock": 9999, "category": "香蕉仓"},
    # --- 吉仓库 (26) ---
    {"name": "克罗心", "spec": "支", "price": 125, "stock": 9999, "category": "吉仓库"},
    {"name": "牛头板砖", "spec": "支", "price": 30, "stock": 9999, "category": "吉仓库"},
    {"name": "徕鸭", "spec": "支", "price": 33, "stock": 9999, "category": "吉仓库"},
    {"name": "崧A66", "spec": "支", "price": 65, "stock": 9999, "category": "吉仓库"},
    {"name": "崧A38", "spec": "支", "price": 56, "stock": 9999, "category": "吉仓库"},
    {"name": "鸭嘴兽", "spec": "支", "price": 53, "stock": 9999, "category": "吉仓库"},
    {"name": "鸭嘴兽X", "spec": "支", "price": 53, "stock": 9999, "category": "吉仓库"},
    {"name": "小野双吸", "spec": "支", "price": 65, "stock": 9999, "category": "吉仓库"},
    {"name": "冰熊2W", "spec": "支", "price": 60, "stock": 9999, "category": "吉仓库"},
    {"name": "徕米冰爆", "spec": "支", "price": 60, "stock": 9999, "category": "吉仓库"},
    {"name": "冰爆1.2", "spec": "支", "price": 64, "stock": 9999, "category": "吉仓库"},
    {"name": "冰爆4000", "spec": "支", "price": 42, "stock": 9999, "category": "吉仓库"},
    {"name": "徕米大冰盒", "spec": "支", "price": 77, "stock": 9999, "category": "吉仓库"},
    {"name": "雪加板砖2W", "spec": "支", "price": 62, "stock": 9999, "category": "吉仓库"},
    {"name": "YOOZ独角兽", "spec": "支", "price": 53, "stock": 9999, "category": "吉仓库"},
    {"name": "悦刻积木弹", "spec": "支", "price": 45, "stock": 9999, "category": "吉仓库"},
    {"name": "悦刻5w", "spec": "支", "price": 87, "stock": 9999, "category": "吉仓库"},
    {"name": "悦刻lumi", "spec": "支", "price": 70, "stock": 9999, "category": "吉仓库"},
    {"name": "雪加板砖", "spec": "支", "price": 60, "stock": 9999, "category": "吉仓库"},
    {"name": "GOLEX双吸", "spec": "支", "price": 57, "stock": 9999, "category": "吉仓库"},
    {"name": "悦刻三颗", "spec": "颗", "price": 50, "stock": 9999, "category": "吉仓库"},
    {"name": "悦刻单颗", "spec": "颗（3颗起发）", "price": 26, "stock": 9999, "category": "吉仓库"},
    {"name": "悦刻GA", "spec": "支", "price": 50, "stock": 9999, "category": "吉仓库"},
    {"name": "冰熊mini杆", "spec": "支", "price": 33, "stock": 9999, "category": "吉仓库"},
    {"name": "悦刻plus杆", "spec": "支", "price": 185, "stock": 9999, "category": "吉仓库"},
    {"name": "悦刻革调", "spec": "支", "price": 195, "stock": 9999, "category": "吉仓库"},
    # --- 沃尔玛 (37) ---
    {"name": "冰熊杆", "spec": "支", "price": 32, "stock": 9999, "category": "沃尔玛"},
    {"name": "卡比龙", "spec": "支", "price": 79, "stock": 9999, "category": "沃尔玛"},
    {"name": "冰爆", "spec": "支", "price": 84, "stock": 9999, "category": "沃尔玛"},
    {"name": "独角兽", "spec": "支", "price": 54, "stock": 9999, "category": "沃尔玛"},
    {"name": "鸭嘴X", "spec": "支", "price": 65, "stock": 9999, "category": "沃尔玛"},
    {"name": "新板砖", "spec": "支", "price": 62, "stock": 9999, "category": "沃尔玛"},
    {"name": "A38", "spec": "支", "price": 59, "stock": 9999, "category": "沃尔玛"},
    {"name": "A66", "spec": "支", "price": 64, "stock": 9999, "category": "沃尔玛"},
    {"name": "A01B", "spec": "支", "price": 38, "stock": 9999, "category": "沃尔玛"},
    {"name": "A29", "spec": "支", "price": 63, "stock": 9999, "category": "沃尔玛"},
    {"name": "鸭嘴", "spec": "支", "price": 66, "stock": 9999, "category": "沃尔玛"},
    {"name": "板砖", "spec": "支", "price": 62, "stock": 9999, "category": "沃尔玛"},
    {"name": "牛头", "spec": "支", "price": 53, "stock": 9999, "category": "沃尔玛"},
    {"name": "Lumi", "spec": "支", "price": 66, "stock": 9999, "category": "沃尔玛"},
    {"name": "ACE", "spec": "支", "price": 91, "stock": 9999, "category": "沃尔玛"},
    {"name": "雪茄积木套装", "spec": "支", "price": 40, "stock": 9999, "category": "沃尔玛"},
    {"name": "雪茄积木蛋", "spec": "支", "price": 48, "stock": 9999, "category": "沃尔玛"},
    {"name": "阿尔法赫蛋", "spec": "支", "price": 40, "stock": 9999, "category": "沃尔玛"},
    {"name": "阿尔法赫换弹", "spec": "支", "price": 77, "stock": 9999, "category": "沃尔玛"},
    {"name": "悦刻单颗", "spec": "支", "price": 32, "stock": 9999, "category": "沃尔玛"},
    {"name": "柚子单颗", "spec": "支", "price": 23, "stock": 9999, "category": "沃尔玛"},
    {"name": "duck积木", "spec": "支", "price": 39, "stock": 9999, "category": "沃尔玛"},
    {"name": "高维", "spec": "支", "price": 65, "stock": 9999, "category": "沃尔玛"},
    {"name": "零度积木蛋", "spec": "支", "price": 40, "stock": 9999, "category": "沃尔玛"},
    {"name": "悦刻12K彩条", "spec": "支", "price": 57, "stock": 9999, "category": "沃尔玛"},
    {"name": "悦刻Maxgo", "spec": "支", "price": 50, "stock": 9999, "category": "沃尔玛"},
    {"name": "克罗心", "spec": "支", "price": 117, "stock": 9999, "category": "沃尔玛"},
    {"name": "悦刻通用杆子", "spec": "支", "price": 35, "stock": 9999, "category": "沃尔玛"},
    {"name": "雪茄ACE杆", "spec": "支", "price": 130, "stock": 9999, "category": "沃尔玛"},
    {"name": "雪茄ACE蛋", "spec": "支", "price": 44, "stock": 9999, "category": "沃尔玛"},
    {"name": "悦刻一代积木杆", "spec": "支", "price": 57, "stock": 9999, "category": "沃尔玛"},
    {"name": "悦刻GA8000", "spec": "支", "price": 57, "stock": 9999, "category": "沃尔玛"},
    {"name": "悦刻积木2.5", "spec": "支", "price": 70, "stock": 9999, "category": "沃尔玛"},
    {"name": "悦刻五万", "spec": "支", "price": 87, "stock": 9999, "category": "沃尔玛"},
    {"name": "雪茄ufo", "spec": "支", "price": 31, "stock": 9999, "category": "沃尔玛"},
    {"name": "崧蛋", "spec": "颗（3颗起发）", "price": 40, "stock": 9999, "category": "沃尔玛"},
    {"name": "崧杆", "spec": "支", "price": 77, "stock": 9999, "category": "沃尔玛"},
    # --- 青玄仓 (18) ---
    {"name": "悦刻Pro杆", "spec": "支", "price": 165, "stock": 9999, "category": "青玄仓"},
    {"name": "悦刻ACE", "spec": "支", "price": 88, "stock": 9999, "category": "青玄仓"},
    {"name": "悦刻大板砖", "spec": "支", "price": 80, "stock": 9999, "category": "青玄仓"},
    {"name": "悦刻LUMI", "spec": "支", "price": 73, "stock": 9999, "category": "青玄仓"},
    {"name": "冰爆12000", "spec": "支", "price": 67, "stock": 9999, "category": "青玄仓"},
    {"name": "高维", "spec": "支", "price": 65, "stock": 9999, "category": "青玄仓"},
    {"name": "悦刻积木杆3.0", "spec": "支", "price": 82, "stock": 9999, "category": "青玄仓"},
    {"name": "悦刻透明积木弹", "spec": "支", "price": 75, "stock": 9999, "category": "青玄仓"},
    {"name": "悦刻能量匣杆", "spec": "支", "price": 70, "stock": 9999, "category": "青玄仓"},
    {"name": "悦刻能量匣弹", "spec": "支", "price": 55, "stock": 9999, "category": "青玄仓"},
    {"name": "雪茄大板砖", "spec": "支", "price": 63, "stock": 9999, "category": "青玄仓"},
    {"name": "雪茄新版板砖", "spec": "支", "price": 63, "stock": 9999, "category": "青玄仓"},
    {"name": "比熊SOLO", "spec": "支", "price": 58, "stock": 9999, "category": "青玄仓"},
    {"name": "鸭嘴兽X", "spec": "支", "price": 68, "stock": 9999, "category": "青玄仓"},
    {"name": "鸭嘴兽", "spec": "支", "price": 54, "stock": 9999, "category": "青玄仓"},
    {"name": "雪茄UFO", "spec": "支", "price": 30, "stock": 9999, "category": "青玄仓"},
    {"name": "高维七代杆", "spec": "支", "price": 36, "stock": 9999, "category": "青玄仓"},
    {"name": "高维七代弹", "spec": "支", "price": 19, "stock": 9999, "category": "青玄仓"},
    # --- 韩品仓 (23) ---
    {"name": "炫彩一代", "spec": "支", "price": 166, "stock": 9999, "category": "韩品仓"},
    {"name": "炫彩二三代套装", "spec": "套", "price": 180, "stock": 9999, "category": "韩品仓"},
    {"name": "炫彩一体机", "spec": "支", "price": 175, "stock": 9999, "category": "韩品仓"},
    {"name": "炫彩二三代替换蛋", "spec": "支", "price": 100, "stock": 9999, "category": "韩品仓"},
    {"name": "炫彩四蛋一机", "spec": "支", "price": 416, "stock": 9999, "category": "韩品仓"},
    {"name": "炫彩五蛋", "spec": "支", "price": 396, "stock": 9999, "category": "韩品仓"},
    {"name": "炫彩四代机器", "spec": "套", "price": 366, "stock": 9999, "category": "韩品仓"},
    {"name": "巴博四代油", "spec": "盒", "price": 125, "stock": 9999, "category": "韩品仓"},
    {"name": "炫彩四代空仓", "spec": "支", "price": 65, "stock": 9999, "category": "韩品仓"},
    {"name": "冰神elf duke", "spec": "支", "price": 175, "stock": 9999, "category": "韩品仓"},
    {"name": "冰神pro", "spec": "支", "price": 180, "stock": 9999, "category": "韩品仓"},
    {"name": "冰王一代", "spec": "支", "price": 170, "stock": 9999, "category": "韩品仓"},
    {"name": "elf冰王二代积木套装", "spec": "套", "price": 170, "stock": 9999, "category": "韩品仓"},
    {"name": "elf冰王二代积木弹", "spec": "支", "price": 116, "stock": 9999, "category": "韩品仓"},
    {"name": "0.98尼马龙克罗心", "spec": "支", "price": 180, "stock": 9999, "category": "韩品仓"},
    {"name": "jujubar", "spec": "支", "price": 185, "stock": 9999, "category": "韩品仓"},
    {"name": "0尼爱心包", "spec": "支", "price": 180, "stock": 9999, "category": "韩品仓"},
    {"name": "香水包", "spec": "支", "price": 146, "stock": 9999, "category": "韩品仓"},
    {"name": "巴博细支", "spec": "支", "price": 75, "stock": 9999, "category": "韩品仓"},
    {"name": "阿童木", "spec": "支", "price": 205, "stock": 9999, "category": "韩品仓"},
    {"name": "solobar", "spec": "支", "price": 180, "stock": 9999, "category": "韩品仓"},
    {"name": "韩版鸭嘴兽", "spec": "支", "price": 85, "stock": 9999, "category": "韩品仓"},
    {"name": "韩版菘鸭", "spec": "支", "price": 120, "stock": 9999, "category": "韩品仓"},
    # --- 老黑仓 (9) ---
    {"name": "外贸", "spec": "盒", "price": 21, "stock": 9999, "category": "老黑仓"},
    {"name": "ub", "spec": "盒", "price": 20, "stock": 9999, "category": "老黑仓"},
    {"name": "cf6代", "spec": "盒", "price": 21, "stock": 9999, "category": "老黑仓"},
    {"name": "5代", "spec": "支", "price": 29, "stock": 9999, "category": "老黑仓"},
    {"name": "6代", "spec": "支", "price": 33, "stock": 9999, "category": "老黑仓"},
    {"name": "黑条", "spec": "支", "price": 18, "stock": 9999, "category": "老黑仓"},
    {"name": "鸭嘴", "spec": "支", "price": 24, "stock": 9999, "category": "老黑仓"},
    {"name": "高维", "spec": "支", "price": 38, "stock": 9999, "category": "老黑仓"},
    {"name": "冰爆", "spec": "支", "price": 28, "stock": 9999, "category": "老黑仓"},
    # --- 老白仓 (31) ---
    {"name": "7ml 小黑条", "spec": "支", "price": 27, "stock": 9999, "category": "老白仓"},
    {"name": "终章鸭嘴", "spec": "支", "price": 33, "stock": 9999, "category": "老白仓"},
    {"name": "PUA冰爆", "spec": "支", "price": 35, "stock": 9999, "category": "老白仓"},
    {"name": "蓝屏 ice冰爆", "spec": "支", "price": 34, "stock": 9999, "category": "老白仓"},
    {"name": "新款冰雹", "spec": "支", "price": 35, "stock": 9999, "category": "老白仓"},
    {"name": "黑条三代", "spec": "支", "price": 38, "stock": 9999, "category": "老白仓"},
    {"name": "复刻巴博", "spec": "支", "price": 58, "stock": 9999, "category": "老白仓"},
    {"name": "正品维基", "spec": "支", "price": 40, "stock": 9999, "category": "老白仓"},
    {"name": "9e冰条", "spec": "支", "price": 20, "stock": 9999, "category": "老白仓"},
    {"name": "冰神", "spec": "支", "price": 45, "stock": 9999, "category": "老白仓"},
    {"name": "高维", "spec": "支", "price": 41, "stock": 9999, "category": "老白仓"},
    {"name": "香水包", "spec": "支", "price": 50, "stock": 9999, "category": "老白仓"},
    {"name": "独角兽", "spec": "支", "price": 41, "stock": 9999, "category": "老白仓"},
    {"name": "雪茄板砖", "spec": "支", "price": 43, "stock": 9999, "category": "老白仓"},
    {"name": "正品克莱尔", "spec": "支", "price": 60, "stock": 9999, "category": "老白仓"},
    {"name": "冰熊 2W", "spec": "支", "price": 45, "stock": 9999, "category": "老白仓"},
    {"name": "OM 弹", "spec": "支", "price": 18, "stock": 9999, "category": "老白仓"},
    {"name": "五代ub", "spec": "支", "price": 25, "stock": 9999, "category": "老白仓"},
    {"name": "外贸六代", "spec": "支", "price": 28, "stock": 9999, "category": "老白仓"},
    {"name": "cf六代", "spec": "支", "price": 28, "stock": 9999, "category": "老白仓"},
    {"name": "冰熊六代", "spec": "支", "price": 28, "stock": 9999, "category": "老白仓"},
    {"name": "马里奥", "spec": "支", "price": 33, "stock": 9999, "category": "老白仓"},
    {"name": "砖石冰熊", "spec": "支", "price": 33, "stock": 9999, "category": "老白仓"},
    {"name": "高精 song", "spec": "支", "price": 33, "stock": 9999, "category": "老白仓"},
    {"name": "冰熊 2.5", "spec": "支", "price": 35, "stock": 9999, "category": "老白仓"},
    {"name": "五代全码杆", "spec": "支", "price": 35, "stock": 9999, "category": "老白仓"},
    {"name": "艺术家", "spec": "盒", "price": 41, "stock": 9999, "category": "老白仓"},
    {"name": "六代无logo杆", "spec": "支", "price": 41, "stock": 9999, "category": "老白仓"},
    {"name": "六代 pro 杆", "spec": "支", "price": 47, "stock": 9999, "category": "老白仓"},
    {"name": "六代 puls 杆", "spec": "支", "price": 70, "stock": 9999, "category": "老白仓"},
    {"name": "七代格调杆", "spec": "支", "price": 60, "stock": 9999, "category": "老白仓"},
    # --- 老灰仓 (14) ---
    {"name": "黑条", "spec": "支", "price": 22, "stock": 9999, "category": "老灰仓"},
    {"name": "冰爆", "spec": "支", "price": 32, "stock": 9999, "category": "老灰仓"},
    {"name": "大板砖", "spec": "支", "price": 45, "stock": 9999, "category": "老灰仓"},
    {"name": "思摩尔鸭嘴", "spec": "支", "price": 30, "stock": 9999, "category": "老灰仓"},
    {"name": "巴博炫彩", "spec": "支", "price": 55, "stock": 9999, "category": "老灰仓"},
    {"name": "原油高维", "spec": "支", "price": 45, "stock": 9999, "category": "老灰仓"},
    {"name": "阿尔法1.5调冰", "spec": "支", "price": 63, "stock": 9999, "category": "老灰仓"},
    {"name": "UB", "spec": "支", "price": 21, "stock": 9999, "category": "老灰仓"},
    {"name": "外贸3颗", "spec": "支", "price": 25, "stock": 9999, "category": "老灰仓"},
    {"name": "马里奥6代", "spec": "支", "price": 30, "stock": 9999, "category": "老灰仓"},
    {"name": "6代plus套盒", "spec": "支", "price": 46, "stock": 9999, "category": "老灰仓"},
    {"name": "艺术家", "spec": "支", "price": 58, "stock": 9999, "category": "老灰仓"},
    {"name": "艺术家二代显频", "spec": "支", "price": 38, "stock": 9999, "category": "老灰仓"},
    {"name": "7代皮革显频杆", "spec": "支", "price": 53, "stock": 9999, "category": "老灰仓"},
    # --- A7仓 (10) ---
    {"name": "冰爆", "spec": "支", "price": 65, "stock": 9999, "category": "A7仓"},
    {"name": "冰爆4k", "spec": "支", "price": 40, "stock": 9999, "category": "A7仓"},
    {"name": "鸭嘴", "spec": "支", "price": 51, "stock": 9999, "category": "A7仓"},
    {"name": "A55", "spec": "支", "price": 61, "stock": 9999, "category": "A7仓"},
    {"name": "悦客板砖", "spec": "支", "price": 72, "stock": 9999, "category": "A7仓"},
    {"name": "大板砖", "spec": "支", "price": 45, "stock": 9999, "category": "A7仓"},
    {"name": "冰钻", "spec": "支", "price": 68, "stock": 9999, "category": "A7仓"},
    {"name": "冰熊2w", "spec": "支", "price": 59, "stock": 9999, "category": "A7仓"},
    {"name": "柚子板砖", "spec": "支", "price": 57, "stock": 9999, "category": "A7仓"},
    {"name": "A38", "spec": "支", "price": 59, "stock": 9999, "category": "A7仓"},
    # --- A8仓 (28) ---
    {"name": "悦刻板砖2W", "spec": "支", "price": 79, "stock": 9999, "category": "A8仓"},
    {"name": "悦刻ACE", "spec": "支", "price": 85, "stock": 9999, "category": "A8仓"},
    {"name": "悦刻小彩条", "spec": "支", "price": 57, "stock": 9999, "category": "A8仓"},
    {"name": "冰熊2万", "spec": "支", "price": 59, "stock": 9999, "category": "A8仓"},
    {"name": "悦刻4000", "spec": "支", "price": 35, "stock": 9999, "category": "A8仓"},
    {"name": "悦刻积木杆", "spec": "支", "price": 78, "stock": 9999, "category": "A8仓"},
    {"name": "悦刻七代杆子", "spec": "支", "price": 150, "stock": 9999, "category": "A8仓"},
    {"name": "牛头板砖", "spec": "支", "price": 40, "stock": 9999, "category": "A8仓"},
    {"name": "SONG/A38", "spec": "支", "price": 56, "stock": 9999, "category": "A8仓"},
    {"name": "YOOZV3杆子", "spec": "支", "price": 40, "stock": 9999, "category": "A8仓"},
    {"name": "YOOZ独角兽", "spec": "支", "price": 55, "stock": 9999, "category": "A8仓"},
    {"name": "雪茄鸭嘴兽", "spec": "支", "price": 51, "stock": 9999, "category": "A8仓"},
    {"name": "鸭嘴兽X", "spec": "支", "price": 51, "stock": 9999, "category": "A8仓"},
    {"name": "徕爆", "spec": "支", "price": 60, "stock": 9999, "category": "A8仓"},
    {"name": "徠鸭", "spec": "支", "price": 35, "stock": 9999, "category": "A8仓"},
    {"name": "小野双响炮", "spec": "支", "price": 68, "stock": 9999, "category": "A8仓"},
    {"name": "俄DUKE", "spec": "支", "price": 160, "stock": 9999, "category": "A8仓"},
    {"name": "韩冰雹", "spec": "支", "price": 63, "stock": 9999, "category": "A8仓"},
    {"name": "韩版克罗心", "spec": "支", "price": 145, "stock": 9999, "category": "A8仓"},
    {"name": "baGolex", "spec": "支", "price": 60, "stock": 9999, "category": "A8仓"},
    {"name": "莱米冰盒", "spec": "支", "price": 80, "stock": 9999, "category": "A8仓"},
    {"name": "Holo甜甜圈", "spec": "支", "price": 83, "stock": 9999, "category": "A8仓"},
    {"name": "悦刻蛋", "spec": "颗（三颗起发）", "price": 28, "stock": 9999, "category": "A8仓"},
    {"name": "UFO弹", "spec": "颗（三颗起发）", "price": 26, "stock": 9999, "category": "A8仓"},
    {"name": "YOOZ单颗弹", "spec": "颗（三颗起发）", "price": 20, "stock": 9999, "category": "A8仓"},
    {"name": "YOOZ双颗弹", "spec": "颗", "price": 44, "stock": 9999, "category": "A8仓"},
    {"name": "冰熊6S蛋", "spec": "颗（三颗起发）", "price": 21, "stock": 9999, "category": "A8仓"},
    {"name": "小野V7弹", "spec": "颗（三颗起发）", "price": 30, "stock": 9999, "category": "A8仓"},
    # --- 卡卡仓 (26) ---
    {"name": "莱爆", "spec": "支", "price": 62, "stock": 9999, "category": "卡卡仓"},
    {"name": "高维", "spec": "支", "price": 64, "stock": 9999, "category": "卡卡仓"},
    {"name": "冰爆", "spec": "支", "price": 71, "stock": 9999, "category": "卡卡仓"},
    {"name": "比熊solo", "spec": "支", "price": 61, "stock": 9999, "category": "卡卡仓"},
    {"name": "独角兽", "spec": "支", "price": 51, "stock": 9999, "category": "卡卡仓"},
    {"name": "鸭嘴兽", "spec": "支", "price": 61, "stock": 9999, "category": "卡卡仓"},
    {"name": "鸭嘴兽X", "spec": "支", "price": 55, "stock": 9999, "category": "卡卡仓"},
    {"name": "大板砖1.0", "spec": "支", "price": 61, "stock": 9999, "category": "卡卡仓"},
    {"name": "大板砖2.0", "spec": "支", "price": 65, "stock": 9999, "category": "卡卡仓"},
    {"name": "悦刻lumi", "spec": "支", "price": 81, "stock": 9999, "category": "卡卡仓"},
    {"name": "柚子板砖", "spec": "支", "price": 69, "stock": 9999, "category": "卡卡仓"},
    {"name": "柚子soul", "spec": "支", "price": 25, "stock": 9999, "category": "卡卡仓"},
    {"name": "悦刻4000", "spec": "支", "price": 56, "stock": 9999, "category": "卡卡仓"},
    {"name": "悦刻彩条", "spec": "支", "price": 61, "stock": 9999, "category": "卡卡仓"},
    {"name": "悦刻大板砖", "spec": "支", "price": 75, "stock": 9999, "category": "卡卡仓"},
    {"name": "冰熊20000", "spec": "支", "price": 61, "stock": 9999, "category": "卡卡仓"},
    {"name": "小野双吸", "spec": "支", "price": 68, "stock": 9999, "category": "卡卡仓"},
    {"name": "冰熊30k", "spec": "支", "price": 66, "stock": 9999, "category": "卡卡仓"},
    {"name": "冰熊元气弹", "spec": "颗", "price": 45, "stock": 9999, "category": "卡卡仓"},
    {"name": "柚子Pro蛋", "spec": "颗", "price": 44, "stock": 9999, "category": "卡卡仓"},
    {"name": "ufo", "spec": "颗（三颗起发）", "price": 31, "stock": 9999, "category": "卡卡仓"},
    {"name": "悦刻单颗装", "spec": "颗（三颗起发）", "price": 29, "stock": 9999, "category": "卡卡仓"},
    {"name": "冰熊6.0", "spec": "颗（三颗起发）", "price": 21, "stock": 9999, "category": "卡卡仓"},
    {"name": "冰熊ProX", "spec": "支", "price": 92, "stock": 9999, "category": "卡卡仓"},
    {"name": "悦刻杆", "spec": "支", "price": 152, "stock": 9999, "category": "卡卡仓"},
    {"name": "流光杆", "spec": "支", "price": 56, "stock": 9999, "category": "卡卡仓"},
    # --- 彩虹仓 (12) ---
    {"name": "a38", "spec": "支", "price": 50, "stock": 9999, "category": "彩虹仓"},
    {"name": "冰熊", "spec": "支", "price": 57, "stock": 9999, "category": "彩虹仓"},
    {"name": "高维", "spec": "支", "price": 63, "stock": 9999, "category": "彩虹仓"},
    {"name": "冰爆", "spec": "支", "price": 62, "stock": 9999, "category": "彩虹仓"},
    {"name": "板砖", "spec": "支", "price": 58, "stock": 9999, "category": "彩虹仓"},
    {"name": "A29", "spec": "支", "price": 61, "stock": 9999, "category": "彩虹仓"},
    {"name": "坦克", "spec": "支", "price": 55, "stock": 9999, "category": "彩虹仓"},
    {"name": "6X蛋", "spec": "颗（三颗起发）", "price": 21, "stock": 9999, "category": "彩虹仓"},
    {"name": "sp2s", "spec": "支", "price": 60, "stock": 9999, "category": "彩虹仓"},
    {"name": "独角兽", "spec": "支", "price": 50, "stock": 9999, "category": "彩虹仓"},
    {"name": "小野2w", "spec": "支", "price": 61, "stock": 9999, "category": "彩虹仓"},
    {"name": "雪茄积木蛋", "spec": "颗", "price": 43, "stock": 9999, "category": "彩虹仓"},
    # --- 墨白仓一仓 (5) ---
    {"name": "冰熊2万", "spec": "支", "price": 57, "stock": 9999, "category": "墨白仓一仓"},
    {"name": "崧A29", "spec": "支", "price": 63, "stock": 9999, "category": "墨白仓一仓"},
    {"name": "崧A66", "spec": "支", "price": 61, "stock": 9999, "category": "墨白仓一仓"},
    {"name": "崧盒B01", "spec": "支", "price": 39, "stock": 9999, "category": "墨白仓一仓"},
    {"name": "悦刻ACE", "spec": "支", "price": 90, "stock": 9999, "category": "墨白仓一仓"},
    # --- 墨白仓二仓 (9) ---
    {"name": "gowif高维", "spec": "支", "price": 65, "stock": 9999, "category": "墨白仓二仓"},
    {"name": "冰熊2万", "spec": "支", "price": 57, "stock": 9999, "category": "墨白仓二仓"},
    {"name": "冰爆12000", "spec": "支", "price": 65, "stock": 9999, "category": "墨白仓二仓"},
    {"name": "坦克7z", "spec": "支", "price": 57, "stock": 9999, "category": "墨白仓二仓"},
    {"name": "崧A29", "spec": "支", "price": 63, "stock": 9999, "category": "墨白仓二仓"},
    {"name": "悦刻2万", "spec": "支", "price": 74, "stock": 9999, "category": "墨白仓二仓"},
    {"name": "悦刻ACE", "spec": "支", "price": 94, "stock": 9999, "category": "墨白仓二仓"},
    {"name": "悦刻lumi1.8万", "spec": "支", "price": 66, "stock": 9999, "category": "墨白仓二仓"},
    {"name": "新版鸭嘴X", "spec": "支", "price": 56, "stock": 9999, "category": "墨白仓二仓"},
    # --- 墨白仓三仓 (11) ---
    {"name": "yooz大板砖", "spec": "支", "price": 61, "stock": 9999, "category": "墨白仓三仓"},
    {"name": "yooz独角兽", "spec": "支", "price": 54, "stock": 9999, "category": "墨白仓三仓"},
    {"name": "冰熊3w超新星", "spec": "支", "price": 60, "stock": 9999, "category": "墨白仓三仓"},
    {"name": "冰爆4000", "spec": "支", "price": 38, "stock": 9999, "category": "墨白仓三仓"},
    {"name": "小狗防尘塞", "spec": "支", "price": 20, "stock": 9999, "category": "墨白仓三仓"},
    {"name": "小野3万vvild", "spec": "支", "price": 68, "stock": 9999, "category": "墨白仓三仓"},
    {"name": "小野外星人", "spec": "支", "price": 57, "stock": 9999, "category": "墨白仓三仓"},
    {"name": "悦刻ACE", "spec": "支", "price": 90, "stock": 9999, "category": "墨白仓三仓"},
    {"name": "比熊四代solo", "spec": "支", "price": 55, "stock": 9999, "category": "墨白仓三仓"},
    {"name": "莱米2万", "spec": "支", "price": 58, "stock": 9999, "category": "墨白仓三仓"},
    {"name": "雪茄大板砖", "spec": "支", "price": 59, "stock": 9999, "category": "墨白仓三仓"},
    # --- 墨白仓四仓 (9) ---
    {"name": "冰熊元气三颗装", "spec": "颗", "price": 41, "stock": 9999, "category": "墨白仓四仓"},
    {"name": "冰熊单颗6.0p", "spec": "颗（三颗起发）", "price": 20, "stock": 9999, "category": "墨白仓四仓"},
    {"name": "冰熊单颗6.0s", "spec": "颗（三颗起发）", "price": 21, "stock": 9999, "category": "墨白仓四仓"},
    {"name": "冰熊流光杆", "spec": "支", "price": 66, "stock": 9999, "category": "墨白仓四仓"},
    {"name": "崧A29", "spec": "支", "price": 63, "stock": 9999, "category": "墨白仓四仓"},
    {"name": "崧A38", "spec": "支", "price": 53, "stock": 9999, "category": "墨白仓四仓"},
    {"name": "崧盒B01", "spec": "支", "price": 39, "stock": 9999, "category": "墨白仓四仓"},
    {"name": "悦刻lumi1.8万", "spec": "支", "price": 66, "stock": 9999, "category": "墨白仓四仓"},
    {"name": "悦刻lumi2.5万", "spec": "支", "price": 71, "stock": 9999, "category": "墨白仓四仓"},
    # --- 九龙仓 (27) ---
    {"name": "鸭嘴兽", "spec": "支", "price": 45, "stock": 9999, "category": "九龙仓"},
    {"name": "二代鸭嘴兽X", "spec": "支", "price": 57, "stock": 9999, "category": "九龙仓"},
    {"name": "独角兽", "spec": "支", "price": 55, "stock": 9999, "category": "九龙仓"},
    {"name": "柚子板砖", "spec": "支", "price": 61, "stock": 9999, "category": "九龙仓"},
    {"name": "雪茄板砖", "spec": "支", "price": 63, "stock": 9999, "category": "九龙仓"},
    {"name": "冰爆12000口", "spec": "支", "price": 65, "stock": 9999, "category": "九龙仓"},
    {"name": "冰爆4000口", "spec": "支", "price": 57, "stock": 9999, "category": "九龙仓"},
    {"name": "冰熊传奇10k", "spec": "支", "price": 53, "stock": 9999, "category": "九龙仓"},
    {"name": "冰熊20000口", "spec": "支", "price": 57, "stock": 9999, "category": "九龙仓"},
    {"name": "小野20000口", "spec": "支", "price": 57, "stock": 9999, "category": "九龙仓"},
    {"name": "小火箭", "spec": "支", "price": 56, "stock": 9999, "category": "九龙仓"},
    {"name": "悦刻板砖", "spec": "支", "price": 80, "stock": 9999, "category": "九龙仓"},
    {"name": "悦刻GA4000", "spec": "支", "price": 50, "stock": 9999, "category": "九龙仓"},
    {"name": "悦刻ACE 30k", "spec": "支", "price": 90, "stock": 9999, "category": "九龙仓"},
    {"name": "悦刻Lumi1.8口", "spec": "支", "price": 75, "stock": 9999, "category": "九龙仓"},
    {"name": "悦刻vojo3.0口", "spec": "支", "price": 85, "stock": 9999, "category": "九龙仓"},
    {"name": "正品高维1.8口", "spec": "支", "price": 63, "stock": 9999, "category": "九龙仓"},
    {"name": "正品比熊SOLO", "spec": "支", "price": 57, "stock": 9999, "category": "九龙仓"},
    {"name": "悦刻积木杆", "spec": "支", "price": 70, "stock": 9999, "category": "九龙仓"},
    {"name": "悦刻积木3.5口", "spec": "支", "price": 75, "stock": 9999, "category": "九龙仓"},
    {"name": "悦刻积木3.5透明仓", "spec": "支", "price": 80, "stock": 9999, "category": "九龙仓"},
    {"name": "悦刻积木套装30K", "spec": "套", "price": 105, "stock": 9999, "category": "九龙仓"},
    {"name": "冰熊弹6.0S", "spec": "颗（3粒起发）", "price": 21, "stock": 9999, "category": "九龙仓"},
    {"name": "冰熊弹6pIus", "spec": "颗（3粒起发）", "price": 21, "stock": 9999, "category": "九龙仓"},
    {"name": "Gowif高维弹", "spec": "颗（3粒起发）", "price": 19, "stock": 9999, "category": "九龙仓"},
    {"name": "Gowif高维杆", "spec": "支", "price": 36, "stock": 9999, "category": "九龙仓"},
    {"name": "悦刻外贸弹", "spec": "颗（3粒起发）", "price": 30, "stock": 9999, "category": "九龙仓"},
    # --- 山禾一仓 (9) ---
    {"name": "高维", "spec": "支", "price": 65, "stock": 9999, "category": "山禾一仓"},
    {"name": "冰熊2w", "spec": "支", "price": 57, "stock": 9999, "category": "山禾一仓"},
    {"name": "崧a38", "spec": "支", "price": 57, "stock": 9999, "category": "山禾一仓"},
    {"name": "鸭嘴兽", "spec": "支", "price": 55, "stock": 9999, "category": "山禾一仓"},
    {"name": "比熊solo", "spec": "支", "price": 55, "stock": 9999, "category": "山禾一仓"},
    {"name": "独角兽", "spec": "支", "price": 50, "stock": 9999, "category": "山禾一仓"},
    {"name": "冰熊6s", "spec": "颗（三颗起发）", "price": 20, "stock": 9999, "category": "山禾一仓"},
    {"name": "高维蛋", "spec": "颗（三颗起发）", "price": 21, "stock": 9999, "category": "山禾一仓"},
    {"name": "雪茄一代板砖", "spec": "支", "price": 52, "stock": 9999, "category": "山禾一仓"},
    # --- 山禾二仓 (11) ---
    {"name": "克莱尔", "spec": "支", "price": 55, "stock": 9999, "category": "山禾二仓"},
    {"name": "冰雹", "spec": "支", "price": 65, "stock": 9999, "category": "山禾二仓"},
    {"name": "悦刻ace", "spec": "支", "price": 88, "stock": 9999, "category": "山禾二仓"},
    {"name": "悦刻板砖", "spec": "支", "price": 78, "stock": 9999, "category": "山禾二仓"},
    {"name": "冰熊6p", "spec": "颗（三颗起发）", "price": 20, "stock": 9999, "category": "山禾二仓"},
    {"name": "魔笛单颗", "spec": "颗（三颗起发）", "price": 20, "stock": 9999, "category": "山禾二仓"},
    {"name": "悦刻积木2.2w", "spec": "支", "price": 70, "stock": 9999, "category": "山禾二仓"},
    {"name": "悦刻积木3.5w", "spec": "支", "price": 75, "stock": 9999, "category": "山禾二仓"},
    {"name": "雪茄二代板砖", "spec": "支", "price": 57, "stock": 9999, "category": "山禾二仓"},
    {"name": "雪茄鸭嘴兽x", "spec": "支", "price": 52, "stock": 9999, "category": "山禾二仓"},
    {"name": "悦刻lnfinity2plus", "spec": "支", "price": 175, "stock": 9999, "category": "山禾二仓"},
    # --- 老马仓 (7) ---
    {"name": "黑条", "spec": "支", "price": 20, "stock": 9999, "category": "老马仓"},
    {"name": "鸭嘴兽", "spec": "支", "price": 27, "stock": 9999, "category": "老马仓"},
    {"name": "冰爆", "spec": "支", "price": 30, "stock": 9999, "category": "老马仓"},
    {"name": "ub", "spec": "支", "price": 21, "stock": 9999, "category": "老马仓"},
    {"name": "6代", "spec": "支", "price": 39, "stock": 9999, "category": "老马仓"},
    {"name": "高纬", "spec": "支", "price": 45, "stock": 9999, "category": "老马仓"},
    {"name": "冰熊2w", "spec": "支", "price": 46, "stock": 9999, "category": "老马仓"},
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
    conn.execute("PRAGMA busy_timeout=10000")
    conn.execute("PRAGMA foreign_keys=ON")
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
        c.execute("PRAGMA journal_mode=WAL")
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
        # 仅首次空库写入种子商品；升级代码绝不删除已有商品、库存或订单。
        c.execute("CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT)")
        SEED_VERSION = "20251218-channel-all-warehouses-v4"
        c.execute("INSERT OR IGNORE INTO meta(key,value) VALUES('seed_version',?)", (SEED_VERSION,))
        count = c.execute("SELECT COUNT(*) FROM products").fetchone()[0]
        if count == 0 and SEED_PRODUCTS:
            for p in SEED_PRODUCTS:
                c.execute(
                    "INSERT INTO products(name,spec,price,stock,category) VALUES(?,?,?,?,?)",
                    (p["name"], p.get("spec", ""), p["price"], p.get("stock", 0), p.get("category", "默认")),
                )


# ---------- meta / 实时库存 ----------
def get_meta(key, default=None):
    with _conn() as c:
        r = c.execute("SELECT value FROM meta WHERE key=?", (key,)).fetchone()
        return r["value"] if r else default


def set_meta(key, value):
    with _conn() as c:
        c.execute("INSERT OR REPLACE INTO meta(key,value) VALUES(?,?)", (key, str(value)))


def now_cn():
    """北京时间字符串（Railway 服务器是 UTC）。"""
    return (datetime.utcnow() + timedelta(hours=8)).strftime("%Y-%m-%d %H:%M")


def display_user(user, uid=None):
    """统一显示用户名：有用户名就带 @，否则用名字或数字 ID。"""
    uid = uid if uid is not None else getattr(user, "id", "")
    username = (getattr(user, "username", "") or "").strip()
    if username:
        return f"@{username.lstrip('@')}（{uid}）"
    name = (getattr(user, "first_name", "") or "").strip()
    return f"{name or uid}（{uid}）"


def mark_out_of_stock_except(category, keep_names):
    """整仓同步时：该仓库本次清单里没出现的商品标记为缺货（stock=0）。"""
    keep = set(keep_names)
    with _lock, _conn() as c:
        rows = c.execute(
            "SELECT id,name FROM products WHERE category=? AND active=1", (category,)
        ).fetchall()
        n = 0
        for r in rows:
            if r["name"] not in keep:
                c.execute("UPDATE products SET stock=0 WHERE id=?", (r["id"],))
                n += 1
        return n


# ---------- 用户 ----------
def ensure_user(user_id, username=""):
    with _conn() as c:
        c.execute("INSERT OR IGNORE INTO users(user_id,username) VALUES(?,?)", (user_id, username))
        if username:
            c.execute("UPDATE users SET username=? WHERE user_id=?", (username, user_id))


def get_user(user_id):
    with _conn() as c:
        r = c.execute("SELECT * FROM users WHERE user_id=?", (user_id,)).fetchone()
        return dict(r) if r else None


async def resolve_user_ref(ref, context):
    """把用户标识解析为 Telegram 数字 ID：支持 @用户名、用户名和数字 ID。"""
    raw = (ref or "").strip()
    if not raw:
        return None, "用户不能为空"
    if re.fullmatch(r"-?\d+", raw):
        return int(raw), None
    uname = raw.lstrip("@").lower()
    if not uname:
        return None, "用户名不能为空"
    with _conn() as c:
        rows = c.execute(
            "SELECT user_id, username FROM users WHERE lower(username)=?", (uname,)
        ).fetchall()
    if len(rows) == 1:
        return rows[0]["user_id"], None
    if len(rows) > 1:
        return None, f"用户名 @{uname} 对应多个账号，请改用数字 ID"
    try:
        chat = await context.bot.get_chat(f"@{uname}")
        return chat.id, None
    except Exception:
        return None, f"找不到用户 @{uname}。请让对方私聊机器人发送 /start 或 /id，然后用数字 ID 加积分。"


def get_balance(user_id):
    u = get_user(user_id)
    return u["balance"] if u else 0.0


def add_balance(user_id, amount):
    """管理员给用户加/减积分（余额）。不足扣减时返回 (None, 当前余额)。"""
    with _lock, _conn() as c:
        c.execute("INSERT OR IGNORE INTO users(user_id) VALUES(?)", (user_id,))
        row = c.execute("SELECT balance FROM users WHERE user_id=?", (user_id,)).fetchone()
        old = row["balance"] if row else 0.0
        new = round(old + amount, 2)
        if new < 0:
            return None, old
        c.execute("UPDATE users SET balance=? WHERE user_id=?", (new, user_id))
        return new, old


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
    amount = parse_money(amount, minimum=MIN_RECHARGE, maximum=MAX_RECHARGE)
    txid = (txid or "").strip()
    if not txid:
        raise ValueError("请填写交易哈希或发送付款截图")
    if len(txid) > 256:
        raise ValueError("凭证过长，请控制在 256 个字符以内")
    with _lock, _conn() as c:
        c.execute("INSERT OR IGNORE INTO users(user_id) VALUES(?)", (user_id,))
        if txid != "（用户发送了付款截图）":
            duplicate = c.execute(
                "SELECT id FROM recharge_requests WHERE txid=? AND status='pending'", (txid,)
            ).fetchone()
            if duplicate:
                raise ValueError(f"该交易哈希已提交过（充值单 #{duplicate['id']}）")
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
        c.execute("INSERT OR IGNORE INTO users(user_id) VALUES(?)", (r["user_id"],))
        if decision == "approved":
            c.execute("UPDATE users SET balance=balance+? WHERE user_id=?", (r["amount"], r["user_id"]))
        c.execute(
            "UPDATE recharge_requests SET status=?, reviewed_by=?, reviewed_at=CURRENT_TIMESTAMP WHERE id=?",
            (decision, admin_id, rid),
        )
        updated = c.execute("SELECT * FROM recharge_requests WHERE id=?", (rid,)).fetchone()
        return dict(updated)


# ---------- 订单 ----------
def place_order(user_id, pid, qty, shipping, flavor=""):
    """原子操作：校验余额和库存 -> 扣款 -> 减库存 -> 生成订单。"""
    try:
        qty = parse_quantity(qty)
    except ValueError as exc:
        return False, str(exc)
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
            return False, f"余额不足：需 {total:.2f} RMB，当前 {u['balance']:.2f} RMB"
        c.execute("UPDATE users SET balance=balance-? WHERE user_id=?", (total, user_id))
        c.execute("UPDATE products SET stock=stock-? WHERE id=?", (qty, pid))
        items = [{
            "id": p["id"], "name": p["name"], "spec": p["spec"],
            "price": p["price"], "qty": qty,
        }]
        if flavor:
            items[0]["flavor"] = flavor
        cur = c.execute(
            "INSERT INTO orders(user_id,items,total,shipping) VALUES(?,?,?,?)",
            (user_id, json.dumps(items, ensure_ascii=False), total, shipping),
        )
        return True, cur.lastrowid


def _rule_list(key):
    try:
        raw = get_meta(key) or "[]"
        val = json.loads(raw)
        return [str(x).strip() for x in val if str(x).strip()]
    except Exception:
        return []


def _rule_map(key):
    try:
        raw = get_meta(key) or "{}"
        val = json.loads(raw)
        return {str(k).strip(): float(v) for k, v in val.items() if str(k).strip()}
    except Exception:
        return {}


def shipping_rules(lines, shipping):
    """返回 (运费, 错误)。禁区拒单；偏远地区按关键词加费；仓库超包裹上限拒单。"""
    addr = shipping or ""
    banned = _rule_list("shipping_banned")
    for kw in banned:
        if kw and kw in addr:
            return 0.0, f"该地区暂不配送：{kw}。请更换收货地址或联系客服。"

    remote = _rule_map("shipping_remote")
    fee = 0.0
    matched = []
    for kw, amount in remote.items():
        if kw and kw in addr:
            fee += amount
            matched.append(kw)

    limits = _rule_map("warehouse_limits")
    try:
        default_limit = float(get_meta("warehouse_default_limit") or 0)
    except (TypeError, ValueError):
        default_limit = 0.0
    totals = {}
    for ln in lines:
        cat = (ln.get("category") or "").strip()
        if not cat:
            continue
        totals[cat] = totals.get(cat, 0) + int(ln.get("qty") or 0)
    for cat, qty in totals.items():
        limit = limits.get(cat, default_limit)
        if limit > 0 and qty > limit:
            return 0.0, f"【{cat}】一个包裹最多 {int(limit)} 件，当前 {qty} 件。请拆单或联系客服。"

    return round(fee, 2), None


def place_order_multi(user_id, lines, shipping):
    """原子操作：校验全部商品库存/余额 -> 一次扣款 -> 逐个减库存 -> 生成一个订单。
    lines: [{pid, name, spec, price, qty, flavor}]，同一商品(同口味)会合并。
    返回 (成功?, oid 或 错误信息 dict)。
    """
    if not lines:
        return False, {"error": "没有商品"}
    try:
        for ln in lines:
            ln["qty"] = parse_quantity(ln.get("qty"))
    except ValueError as exc:
        return False, {"error": str(exc)}
    with _lock, _conn() as c:
        merged = {}
        for ln in lines:
            key = (ln["pid"], ln.get("flavor", ""))
            if key in merged:
                merged[key]["qty"] += ln["qty"]
            else:
                merged[key] = dict(ln)
        final = list(merged.values())
        total = 0.0
        for ln in final:
            p = c.execute("SELECT * FROM products WHERE id=? AND active=1", (ln["pid"],)).fetchone()
            if not p:
                return False, {"error": f"商品「{ln.get('name','')}」不存在或已下架"}
            if p["stock"] < ln["qty"]:
                return False, {"error": f"库存不足：「{p['name']}」当前仅剩 {p['stock']} 件"}
            ln["price"] = p["price"]
            ln["name"] = p["name"]
            ln["spec"] = p["spec"]
            ln["category"] = p["category"]
            total += round(p["price"] * ln["qty"], 2)
        ship_fee, ship_err = shipping_rules(final, shipping)
        if ship_err:
            return False, {"error": ship_err}
        total = round(total + ship_fee, 2)
        u = c.execute("SELECT balance FROM users WHERE user_id=?", (user_id,)).fetchone()
        if not u:
            return False, {"error": "用户数据异常，请先发送 /start"}
        if u["balance"] + 1e-9 < total:
            return False, {"error": f"余额不足：需 {total:.2f} RMB，当前 {u['balance']:.2f} RMB"}
        c.execute("UPDATE users SET balance=balance-? WHERE user_id=?", (total, user_id))
        items = []
        for ln in final:
            c.execute("UPDATE products SET stock=stock-? WHERE id=?", (ln["qty"], ln["pid"]))
            item = {"id": ln["pid"], "name": ln["name"], "spec": ln["spec"],
                    "price": ln["price"], "qty": ln["qty"]}
            if ln.get("flavor"):
                item["flavor"] = ln["flavor"]
            items.append(item)
        cur = c.execute(
            "INSERT INTO orders(user_id,items,total,shipping) VALUES(?,?,?,?)",
            (user_id, json.dumps(items, ensure_ascii=False), total, shipping),
        )
        return True, {"oid": cur.lastrowid, "total": total, "items": items, "shipping_fee": ship_fee}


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
            return True, f"订单 #{oid} 已取消，{o['total']:.2f} RMB 已退回余额，库存已恢复"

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
    """按「名称+分类」同步商品：同一仓库内同名则更新，不同仓库各自独立。
    rows 为 (名称,规格,价格,库存[,分类]) 元组。返回 (新增数, 更新数)。"""
    added = updated = 0
    with _lock, _conn() as c:
        for row in rows:
            name, spec, price, stock = row[0], row[1], row[2], row[3]
            cat = str(row[4]).strip() if len(row) > 4 and str(row[4]).strip() else (category or "默认")
            name = str(name).strip()
            if not name:
                continue
            existing = c.execute(
                "SELECT id FROM products WHERE name=? AND category=?", (name, cat)
            ).fetchone()
            if existing:
                c.execute(
                    "UPDATE products SET spec=?,price=?,stock=?,active=1 WHERE id=?",
                    (str(spec).strip(), float(price), int(stock), existing["id"]),
                )
                updated += 1
            else:
                c.execute(
                    "INSERT INTO products(name,spec,price,stock,category,active) VALUES(?,?,?,?,?,1)",
                    (name, str(spec).strip(), float(price), int(stock), cat),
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
import io
import json
import logging
import re
from datetime import datetime, timedelta

from telegram import (Update, InlineKeyboardButton, InlineKeyboardMarkup,
                      ReplyKeyboardMarkup, CopyTextButton)
from telegram.ext import (Application, ApplicationBuilder, CommandHandler,
                          CallbackQueryHandler, ChatMemberHandler,
                          MessageHandler, ConversationHandler, ContextTypes,
                          filters)


logging.basicConfig(
    format="%(asctime)s %(levelname)s %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

# 会话状态
(RECHARGE_AMOUNT, RECHARGE_TXID,
 ORDER_PRODUCT, ORDER_QTY, ORDER_INFO, ORDER_CONFIRM) = range(6)

# 主菜单按钮文字
M_PRICE = "💰 价格查询"
M_STOCK = "📦 实时库存"
M_CONTACT = "📞 联系客服"
M_RECHARGE = "💵 充值"
M_ORDER = "🛒 快捷下单"
M_QR = "🔍 查件二维码"
M_BALANCE = "💳 我的积分"
MENU_LABELS = {M_PRICE, M_STOCK, M_CONTACT, M_RECHARGE, M_ORDER, M_QR, M_BALANCE}


def is_admin(uid: int) -> bool:
    return uid in ADMIN_IDS


def main_menu() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        [[M_PRICE, M_STOCK], [M_RECHARGE, M_ORDER], [M_QR, M_CONTACT], [M_BALANCE]],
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


def get_order_group_id():
    """下单群 chat_id：优先用 /setordergroup 绑定的，其次用配置常量。"""
    gid = (get_meta("order_group_id") or ORDER_GROUP_CHAT_ID or "").strip()
    return gid or None


def order_copy_markup(copy_text: str):
    """给订单消息加一个「点击复制收货信息」按钮，一键复制整段文字。"""
    copy_text = (copy_text or "").strip()
    if not copy_text:
        return None
    return InlineKeyboardMarkup([[
        InlineKeyboardButton(
            "📋 点击复制收货信息",
            copy_text=CopyTextButton(copy_text),
        )
    ]])


async def send_to_order_group(context: ContextTypes.DEFAULT_TYPE, text: str,
                              copy_text: str = "") -> bool:
    """把订单消息发到下单群。未绑定或发送失败返回 False，并提醒管理员。
    copy_text 非空时，消息底部附一个「点击复制收货信息」按钮。"""
    gid = get_order_group_id()
    if not gid:
        logger.warning("尚未绑定下单群，订单消息未转发")
        try:
            await notify_admins(
                context,
                "⚠️ 有客人下单了，但还没绑定下单群，订单没有发到群。\n"
                "请进入下单群发送 /setordergroup 完成绑定。",
            )
        except Exception:
            pass
        return False
    try:
        chat_id = int(gid) if gid.lstrip("-").isdigit() else gid
        markup = order_copy_markup(copy_text)
        await context.bot.send_message(chat_id, text, reply_markup=markup)
        return True
    except Exception as exc:
        logger.warning("发送下单群失败: %s", exc)
        try:
            await notify_admins(
                context,
                f"⚠️ 订单转发到下单群失败：{exc}\n"
                f"请确认机器人已在下单群（群ID：{gid}）且有发消息权限。",
            )
        except Exception:
            pass
        return False


async def on_my_chat_member(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """机器人被拉进/移出群时：自动把该群绑定为下单群（或解除）。"""
    cmu = update.my_chat_member
    if not cmu:
        return
    chat = cmu.chat
    if chat.type not in ("group", "supergroup"):
        return
    status = getattr(cmu.new_chat_member, "status", "")
    if status in ("member", "administrator"):
        if get_meta("order_group_id") == str(chat.id):
            return
        set_meta("order_group_id", str(chat.id))
        set_meta("order_group_title", chat.title or "")
        await notify_admins(
            context,
            f"✅ 已绑定下单群：{chat.title}（{chat.id}）\n"
            "以后客人下单会自动把订单发到这个群。\n"
            "如需改绑，在新群里发 /setordergroup 即可。",
        )
    elif status in ("left", "kicked"):
        if get_meta("order_group_id") == str(chat.id):
            with _conn() as c:
                c.execute("DELETE FROM meta WHERE key IN ('order_group_id','order_group_title')")
            await notify_admins(context, f"⚠️ 机器人已被移出下单群：{chat.title}（{chat.id}），订单将不再发到群里。")


# ============================================================
# 基础命令 / 主菜单
# ============================================================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    u = update.effective_user
    ensure_user(u.id, u.username or u.first_name)
    bal = get_balance(u.id)
    text = (
        f"你好，{u.first_name}！欢迎光临。\n\n"
        f"当前余额：{bal:.2f} RMB\n\n"
        "请选择下方功能："
    )
    await update.message.reply_text(text, reply_markup=main_menu())


async def id_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """让客人查看自己的 Telegram 数字 ID，便于管理员加积分。"""
    u = update.effective_user
    ensure_user(u.id, u.username or u.first_name)
    uname = f"@{u.username}" if u.username else "未设置用户名"
    await update.message.reply_text(
        f"🆔 你的 Telegram 信息：\n用户名：{uname}\n数字 ID：{u.id}\n\n"
        "把这个数字 ID 发给管理员，管理员即可为你加积分。",
        reply_markup=main_menu(),
    )


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "使用说明：\n\n"
        "1. 点击「💵 充值」获取 USDT 收款地址，转账后提交交易哈希或付款截图。\n"
        "2. 管理员审核通过后，余额自动到账。\n"
        "3. 点击「🛒 快捷下单」后，直接按下面格式发送订单即可：\n"
        "   姓名 手机号\n"
        "   收货地址\n"
        "   商品名：口味×数量\n"
        "   仓库名\n"
        "   例如：\n"
        "   张三 13800138000\n"
        "   北京市朝阳区建国路88号\n"
        "   冰爆：草莓×1\n"
        "   冰熊：原味×2\n"
        "   高维：葡萄×1\n"
        "   宾利仓\n"
        "4. 机器人会先显示订单确认，点「确认下单」后扣款。\n"
        "5. 余额不足时会提示先充值。\n\n"
        "查询自己的订单：/myorders\n"
        "查看自己的数字 ID：/id\n\n"
        "管理员命令：/admin /addproduct /addbalance /getbalance /setban /setremote /setlimit /shiprules /import /stock /price /orders /ship /recharges /lowstock /setqr /delqr /setordergroup\n"
        "取消当前操作：/cancel"
    )
    await update.message.reply_text(text, reply_markup=main_menu())


async def balance_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await show_my_balance(update)


async def show_my_balance(update: Update):
    """客人查看自己的积分/余额（1 积分 = 1 RMB）。"""
    uid = update.effective_user.id
    ensure_user(uid, update.effective_user.username or "")
    bal = get_balance(uid)
    await update.message.reply_text(
        f"💳 我的积分\n\n"
        f"当前积分：{bal:.2f}\n"
        f"可用余额：{bal:.2f} RMB\n\n"
        "（1 积分 = 1 RMB，可用于下单抵扣）",
        reply_markup=main_menu(),
    )


async def myorders_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    orders = user_orders(update.effective_user.id, 20)
    if not orders:
        await update.message.reply_text("你还没有订单。", reply_markup=main_menu())
        return
    lines = ["📋 我的订单", ""]
    for o in orders:
        items = "、".join(
            f"{i['name']}{('（' + i['flavor'] + '）') if i.get('flavor') else ''} x{i['qty']}"
            for i in json.loads(o["items"])
        )
        lines.append(
            f"#{o['id']} [{STATE_CN.get(o['status'], o['status'])}] "
            f"{o['total']:.2f} RMB · {o['created_at']}\n"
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
    """非会话状态下的主菜单文字分发（仅私聊，避免在群里误触发）。"""
    if update.effective_chat and update.effective_chat.type != "private":
        return
    text = update.message.text.strip()
    if text == M_PRICE:
        await show_prices(update)
    elif text == M_STOCK:
        await show_stock(update)
    elif text == M_CONTACT:
        contact_kb = InlineKeyboardMarkup([[
            InlineKeyboardButton("📋 点击复制客服号", callback_data="cs_copy")
        ]])
        await update.message.reply_text(CUSTOMER_SERVICE_TEXT, reply_markup=contact_kb)
    elif text == M_BALANCE:
        await show_my_balance(update)
    elif text == M_QR:
        await show_qr_menu(update)
    else:
        if await quick_order(update, context):
            return
        await update.message.reply_text(
            "请点击下方按钮操作，或发送 /help 查看说明。", reply_markup=main_menu()
        )


# ------------------------------------------------------------
# 频道自动同步：解析频道里发的商品清单
# ------------------------------------------------------------
# 匹配形如「品名  数字/单位」的商品行，价格支持小数，单位后允许括号备注
_CHANNEL_ITEM_RE = re.compile(
    r"^\s*(?P<name>.+?)\s{1,}(?P<price>\d+(?:\.\d+)?)\s*/?\s*"
    r"(?P<unit>支|颗|盒|瓶|个|条|罐|套|靠|粒|只|包)\s*(?P<note>.*)?$"
)
# 明显是说明/公告的行，不当作商品
_CHANNEL_SKIP_PREFIX = ("http", "@", "⚠", "❗", "❕", "🔈", "禁区", "快递", "偏远",
                        "备注", "如发现", "各位老板", "正品", "扫码", "结u", "库存", "下单", "代理", "限")
# 匹配「品名  数字/单位」的商品行（见下方 _CHANNEL_ITEM_RE）

# 去除行首的 emoji / 空白 / 装饰符号，用于识别仓库标题
_EMOJI_STRIP_RE = re.compile(
    "[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u2B00-\u2BFF\u2190-\u21FF"
    "\u3000\s\[\]【】※·•\-—_=+*#]+"
)


def _match_warehouse(line):
    """判断一行是否为仓库标题，返回规范化仓库名；否则返回 None。
    支持：😉宾利仓、😴哈夫克、彩虹仓：韵达7、【彩虹仓】 等多种写法。
    """
    cleaned = _EMOJI_STRIP_RE.sub("", line)
    cleaned = re.sub(r"[:：].*$", "", cleaned).strip()  # 去掉冒号后的快递说明
    if not cleaned or len(cleaned) > 18:
        return None
    # 1) 精确匹配内置仓库名
    for w in WAREHOUSES:
        if cleaned == w or cleaned.replace(" ", "") == w.replace(" ", ""):
            return w
    # 2) 内置仓库名出现在行里（如「宾利仓 韵达7」）
    for w in WAREHOUSES:
        if w in cleaned:
            return w
    # 3) 通用兜底：任意以 仓/库/柜/区/系列 结尾的短标题
    if re.search(r"(仓|库|柜|区|系列)\d*$", cleaned) and len(cleaned) <= 16:
        return cleaned
    return None


def parse_channel_text(text, default_category="频道商品"):
    """从频道文本解析商品，返回 [(名称,规格,价格,库存,分类), ...]。"""
    rows = []
    category = default_category
    for line in (text or "").splitlines():
        line = line.rstrip()
        if not line.strip():
            continue
        # 商品行优先（含「数字/单位」），避免把「a38 50/支」误判为标题
        m = _CHANNEL_ITEM_RE.match(line)
        if m:
            name = m.group("name").strip()
            if not name or name.startswith(_CHANNEL_SKIP_PREFIX):
                continue
            price = float(m.group("price"))
            unit = m.group("unit")
            note = (m.group("note") or "").strip()
            # 库存状态：文字标「缺货/无货/断货/售罄」→ 0；「库存N/剩N/余N」→ N；默认有货
            stock = 9999
            if any(k in (note + name) for k in ("缺货", "无货", "断货", "售罄", "没货")):
                stock = 0
            else:
                sm = re.search(r"(?:库存|剩|余)\s*(\d+)", note)
                if sm:
                    stock = int(sm.group(1))
            # 规格里去掉库存状态字样
            note_clean = re.sub(r"[（(]?(?:缺货|无货|断货|售罄|没货)[）)]?", "", note)
            note_clean = re.sub(r"[（(]?(?:库存|剩|余)\s*\d+[）)]?", "", note_clean).strip()
            spec = f"{unit}{note_clean}" if note_clean else unit
            rows.append((name, spec, price, stock, category))
            continue
        # 非商品行：尝试当作仓库标题
        wh = _match_warehouse(line)
        if wh:
            category = wh
    return rows


async def on_channel_post(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """频道新消息：自动解析商品清单并同步到价格表。

    一条消息里用「彩虹仓：」「卡卡仓：」等标题行区分多个仓库；
    若没有标题行，则用频道名作为默认仓库。同名商品在不同仓库各自独立。
    """
    if not AUTO_SYNC_CHANNEL:
        return
    chat = update.effective_chat
    # 限定频道：只处理指定频道（按 @用户名 或数字 id 匹配）
    if CHANNEL_USERNAME:
        want = str(CHANNEL_USERNAME).lstrip("@").lower()
        got = (getattr(chat, "username", "") or "").lower()
        cid = str(getattr(chat, "id", ""))
        if got and got != want and cid != want:
            return
    # 无标题行时的默认仓库名
    warehouse = (
        getattr(chat, "title", "")
        or ("@" + getattr(chat, "username", "") if getattr(chat, "username", "") else "")
        or "频道商品"
    ).strip()

    post = update.channel_post or update.edited_channel_post
    if not post:
        return
    text = post.text or post.caption

    # 频道发来的图片：保存为「频道库存原图」，客人可直接查看你发的原图
    if post.photo:
        fid = post.photo[-1].file_id
        caption = (post.caption or "").strip()
        set_meta("channel_stock_image", fid)
        set_meta("channel_stock_caption", caption)
        set_meta("channel_stock_at", now_cn())
        whs = []
        for line in caption.splitlines():
            wh = _match_warehouse(line)
            if wh and wh not in whs:
                whs.append(wh)
        # 记住频道消息与仓库的对应关系。每天编辑同一条旧消息换图时，
        # 即使配文不变或没写仓库名，也沿用第一次建立的映射。
        message_id = getattr(post, "message_id", None)
        mapping_key = f"stock_message_cats_{message_id}" if message_id is not None else ""
        if not whs and mapping_key:
            mapped = get_meta(mapping_key) or ""
            whs = [w for w in mapped.split("|") if w]
        # 首次收到无仓库名图片时，仅在最近同步只有一个仓库时自动关联。
        if not whs:
            last = get_meta("last_sync_cats") or ""
            last_cats = [w for w in last.split("|") if w]
            if len(last_cats) == 1:
                whs = last_cats
        if mapping_key and whs:
            set_meta(mapping_key, "|".join(whs))
        for wh in whs:
            set_meta(f"stock_image_{wh}", fid)
            set_meta(f"stock_image_at_{wh}", now_cn())
        is_edit = bool(getattr(update, "edited_channel_post", None))
        logger.info("频道库存原图已保存：%s，涉及仓库 %s（%s）", fid[:12], whs, "编辑" if is_edit else "新发")
        await notify_admins(
            context,
            f"🖼 已保存频道库存原图（{now_cn()}，{'编辑换图' if is_edit else '新消息'}）\n"
            + (f"识别仓库：{'、'.join(whs)}\n" if whs else "⚠️ 未识别到仓库名：请在图片配文写仓库名，或用 /setstock 指定。\n")
            + "客人点「📦 实时库存 → 对应仓库」即可查看。",
        )

    if not text:
        return
    rows = parse_channel_text(text, default_category=warehouse)
    if not rows:
        return
    added, updated = upsert_products(rows)
    cats = sorted({r[4] for r in rows})
    # 整仓清单（该仓 ≥3 个商品视为完整库存表）：本次清单没出现的商品 → 缺货
    out_marked = 0
    for cat in cats:
        names = [r[0] for r in rows if r[4] == cat]
        if len(names) >= 3:
            out_marked += mark_out_of_stock_except(cat, names)
    # 文字清单更新后，旧频道图片不再代表最新库存；若本条消息本身带图则保留新图。
    if not post.photo:
        clear_stock_image_cache(cats)
    set_meta("stock_synced_at", now_cn())
    # 只记录本次同步的仓库，避免历史仓库被错误关联到后续新图片。
    set_meta("last_sync_cats", "|".join(cats))
    logger.info("频道同步：新增 %d，更新 %d，缺货 %d，仓库 %s", added, updated, out_marked, cats)
    await notify_admins(
        context,
        f"📥 已从频道同步商品清单：\n新增 {added} 件，更新 {updated} 件，标记缺货 {out_marked} 件。\n"
        f"涉及仓库：{'、'.join(cats)}\n🕒 实时库存已更新（{now_cn()}），客户查询即可看到最新价格与库存。",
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
    cats = sorted({r[4] for r in rows})
    out_marked = 0
    for cat in cats:
        names = [r[0] for r in rows if r[4] == cat]
        if len(names) >= 3:
            out_marked += mark_out_of_stock_except(cat, names)
    set_meta("stock_synced_at", now_cn())
    await update.message.reply_text(
        f"✅ 同步完成：新增 {added} 件，更新 {updated} 件，缺货 {out_marked} 件。\n🕒 实时库存已更新（{now_cn()}）。"
    )


def _group_products(products):
    groups = {}
    for p in products:
        groups.setdefault(p["category"], []).append(p)
    return groups


async def reply_long(update: Update, text: str, markup=None):
    """把长文本按 Telegram 单条上限（约 4096 字符）切成多条发送。
    优先在仓库标题【...】处断开，保证每条尽量完整。"""
    MAX = 3800
    lines = text.split("\n")
    chunks = []
    buf = []
    size = 0
    current_cat = ""  # 当前仓库标题，用于被切断时在新段开头补上
    for line in lines:
        add = len(line) + 1
        if line.startswith("【"):
            current_cat = line
            # 遇到新仓库标题且已有内容，先结算上一段（尽量不拆散仓库）
            if buf and size + add > MAX * 0.75:
                chunks.append("\n".join(buf).rstrip())
                buf, size = [], 0
        # 单段超长被迫切开：若切断处属于某仓库，新段开头补上仓库标题
        if size + add > MAX and buf:
            chunks.append("\n".join(buf).rstrip())
            buf, size = [], 0
            if current_cat:
                buf.append(current_cat)
                size += len(current_cat) + 1
        buf.append(line)
        size += add
    if buf:
        chunks.append("\n".join(buf).rstrip())
    target = msg(update)
    for i, chunk in enumerate(chunks):
        try:
            if i == len(chunks) - 1 and markup is not None:
                await target.reply_text(chunk, reply_markup=markup)
            else:
                await target.reply_text(chunk)
        except Exception as exc:
            logger.warning("分批发送第 %d 段失败: %s", i + 1, exc)


def warehouse_menu():
    """生成仓库选择的内联键盘（每行 2 个仓库 + 全部仓库）。"""
    products = get_products(active_only=True)
    cats = list(_group_products(products).keys())
    buttons = []
    row = []
    for cat in cats:
        row.append(InlineKeyboardButton(cat, callback_data=f"wh_{cat}"))
        if len(row) == 2:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)
    buttons.append([InlineKeyboardButton("📋 查看全部仓库", callback_data="wh_ALL")])
    return InlineKeyboardMarkup(buttons)


async def show_prices(update: Update, context: ContextTypes.DEFAULT_TYPE = None):
    """点「价格查询」：先显示仓库选择列表。"""
    products = get_products(active_only=True)
    if not products:
        await msg(update).reply_text("暂时没有上架商品，请联系客服。", reply_markup=main_menu())
        return
    await msg(update).reply_text(
        f"💰 请选择仓库查看价格（共 {len(_group_products(products))} 个仓库）：",
        reply_markup=warehouse_menu(),
    )


async def price_warehouse_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """客人点某个仓库 / 全部仓库 / 返回列表。"""
    q = update.callback_query
    await q.answer()
    data = q.data or ""
    if not data.startswith("wh_"):
        return
    cat = data[3:]

    # 返回仓库列表
    if cat == "BACK":
        try:
            await q.edit_message_text("💰 请选择仓库查看价格：", reply_markup=warehouse_menu())
        except Exception:
            await q.message.reply_text("💰 请选择仓库查看价格：", reply_markup=warehouse_menu())
        return

    products = get_products(active_only=True)
    back_kb = InlineKeyboardMarkup([[InlineKeyboardButton("🔙 返回仓库列表", callback_data="wh_BACK")]])

    if cat == "ALL":
        # 全部仓库：沿用原有的分批发送，避免超过 4096
        lines = ["💰 全部仓库价格表", ""]
        for c, items in _group_products(products).items():
            lines.append(f"【{c}】")
            for p in items:
                spec = f" | {p['spec']}" if p["spec"] else ""
                out = "（缺货）" if p["stock"] <= 0 else ""
                lines.append(f"{p['name']}{spec}{out}")
                lines.append(f"   单价：{p['price']:.2f} RMB")
            lines.append("")
        lines.append("点击「🛒 立即下单」开始选购。")
        try:
            await q.edit_message_text("正在发送全部仓库价格，请稍候…")
        except Exception:
            pass
        await reply_long(update, "\n".join(lines), markup=back_kb)
        return

    # 单个仓库
    items = [p for p in products if p["category"] == cat]
    if not items:
        try:
            await q.edit_message_text("该仓库暂无商品。", reply_markup=back_kb)
        except Exception:
            await q.message.reply_text("该仓库暂无商品。", reply_markup=back_kb)
        return
    lines = [f"💰 【{cat}】价格（{len(items)} 件）", ""]
    for p in items:
        spec = f" | {p['spec']}" if p["spec"] else ""
        out = "（缺货）" if p["stock"] <= 0 else ""
        lines.append(f"{p['name']}{spec}{out}")
        lines.append(f"   单价：{p['price']:.2f} RMB")
    lines.append("")
    lines.append("点击「🛒 立即下单」开始选购。")
    text = "\n".join(lines)
    # 单仓库一般较短，直接编辑；若超长则分批发送
    if len(text) <= 3800:
        try:
            await q.edit_message_text(text, reply_markup=back_kb)
        except Exception:
            await q.message.reply_text(text, reply_markup=back_kb)
    else:
        try:
            await q.edit_message_text("该仓库商品较多，正在分批发送…")
        except Exception:
            pass
        await reply_long(update, text, markup=back_kb)


# ============================================================
# 查件二维码：客人选哪个仓库，就发哪个仓库的二维码
# 默认用频道里该仓库的帖子链接生成二维码（扫码直达该仓库最新库存）；
# 管理员可用 /setqr 仓库名 链接 或 发二维码图片配文「/setqr 仓库名」自定义
# ============================================================
CHANNEL_POST_IDS = {
    "宾利仓": 20, "小野仓": 22, "明星仓": 25, "财神仓": 28, "雪茄仓": 30,
    "果园仓": 33, "哈夫克": 35, "轩尼诗": 36, "极端仓": 39, "A6仓": 40,
    "香蕉仓": 43, "吉仓库": 46, "沃尔玛": 48, "青玄仓": 52, "韩品仓": 55,
    "老黑仓": 57, "老白仓": 59, "老灰仓": 70, "A7仓": 71, "活动仓": 75,
    "A8仓": 95, "卡卡仓": 113, "墨白仓": 137, "九龙仓": 138, "山禾仓": 143,
    "老马仓": 146, "彩虹仓": 154,
}


def _channel_post_id(cat):
    """仓库对应的频道消息 ID。墨白仓一仓/山禾一仓 等子仓归到主仓。"""
    pid = CHANNEL_POST_IDS.get(cat)
    if pid:
        return pid
    base = cat
    for suffix in ("一仓", "二仓", "三仓", "四仓"):
        if base.endswith(suffix):
            base = base[:-len(suffix)]
            if not base.endswith("仓"):
                base += "仓"
            break
    return CHANNEL_POST_IDS.get(base)


def _channel_post_url(cat):
    """仓库对应的频道帖子链接。"""
    pid = _channel_post_id(cat)
    if not pid:
        return None
    return f"https://t.me/{CHANNEL_USERNAME.lstrip('@')}/{pid}"


def get_qr_config(cat):
    raw = get_meta(f"qr:{cat}")
    if not raw:
        return None
    try:
        return json.loads(raw)
    except Exception:
        return None


def set_qr_config(cat, typ, value):
    set_meta(f"qr:{cat}", json.dumps({"type": typ, "value": value}, ensure_ascii=False))


def del_qr_config(cat):
    with _conn() as c:
        c.execute("DELETE FROM meta WHERE key=?", (f"qr:{cat}",))


def clear_stock_image_cache(categories):
    """文字库存更新后清除旧图缓存，避免客人继续看到上一次的图片。"""
    with _conn() as c:
        for cat in categories:
            c.execute("DELETE FROM meta WHERE key=?", (f"stock_image_{cat}",))
            c.execute("DELETE FROM meta WHERE key=?", (f"stock_image_at_{cat}",))


def make_qr_png(data: str):
    """把文本/链接生成二维码 PNG（内存），用于直接发送。"""
    import qrcode
    qr = qrcode.QRCode(border=2, box_size=9)
    qr.add_data(data)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    buf.name = "qr.png"
    return buf


def qr_warehouse_menu():
    cats = list(_group_products(get_products(active_only=True)).keys())
    buttons, row = [], []
    for cat in cats:
        row.append(InlineKeyboardButton(cat, callback_data=f"qr_{cat}"))
        if len(row) == 2:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)
    return InlineKeyboardMarkup(buttons)


async def show_qr_menu(update: Update):
    if not get_products(active_only=True):
        await msg(update).reply_text("暂时没有仓库信息。", reply_markup=main_menu())
        return
    await msg(update).reply_text(
        "🔍 请选择仓库，查看该仓库的查件二维码：",
        reply_markup=qr_warehouse_menu(),
    )


async def cs_copy_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """点「复制客服号」：单独发一条纯文本客服号，客人长按即可复制。"""
    q = update.callback_query
    await q.answer()
    chat_id = q.message.chat_id
    # 用代码块包裹，避免 Telegram 把 @用户名 渲染成可点击跳转，方便长按全选复制
    await context.bot.send_message(
        chat_id,
        f"👇 长按复制客服号：\n`{CUSTOMER_SERVICE_COPY}`",
        parse_mode="Markdown",
        reply_markup=main_menu(),
    )


async def qr_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    data = q.data or ""
    if not data.startswith("qr_"):
        return
    cat = data[3:]
    chat_id = q.message.chat_id
    cfg = get_qr_config(cat)
    caption = f"🔍 【{cat}】查件二维码"
    if cfg and cfg.get("type") == "image":
        await context.bot.send_photo(
            chat_id, photo=cfg["value"],
            caption=caption + "\n长按保存，或扫码使用。",
        )
        return
    link = None
    if cfg and cfg.get("type") == "link":
        link = cfg["value"]
    if not link:
        link = _channel_post_url(cat)
    if not link:
        await context.bot.send_message(
            chat_id, f"【{cat}】暂未设置查件二维码，请联系客服。"
        )
        return
    await context.bot.send_photo(
        chat_id, photo=make_qr_png(link),
        caption=caption + f"\n扫码打开：{link}",
    )


async def setstock_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """管理员设置库存原图：
    发图片配文 /setstock 仓库名 → 该仓库客人看到你发的原图
    发图片配文 /setstock all    → 设为「频道库存原图」
    """
    if not is_admin(update.effective_user.id):
        return
    m = update.message
    text = (m.text or m.caption or "").strip()
    parts = text.split(maxsplit=1)
    if len(parts) < 2:
        await m.reply_text(
            "用法：\n① 发库存图片，配文 /setstock 仓库名\n② 发库存图片，配文 /setstock all（频道原图）"
        )
        return
    key = parts[1].strip()
    photo = m.photo or (m.reply_to_message.photo if m.reply_to_message else None)
    if not photo:
        await m.reply_text("请发送一张库存图片，并在配文里写 /setstock 仓库名。")
        return
    fid = photo[-1].file_id
    if key.lower() in ("all", "全部", "频道"):
        set_meta("channel_stock_image", fid)
        set_meta("channel_stock_caption", m.caption or "")
        set_meta("channel_stock_at", now_cn())
        await m.reply_text("✅ 已设为「频道库存原图」，客人点「实时库存 → 频道库存原图」即可看到。")
        return
    wh = _match_warehouse(key) or key
    set_meta(f"stock_image_{wh}", fid)
    set_meta("channel_stock_at", now_cn())
    await m.reply_text(f"✅ 已把这张图设为【{wh}】的库存原图，客人点该仓库即可看到。")


async def setqr_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """管理员设置某仓库的查件二维码：
    /setqr 仓库名 链接   → 用链接生成二维码
    发二维码图片配文 /setqr 仓库名 → 直接使用该图片
    """
    if not is_admin(update.effective_user.id):
        return
    msg_obj = update.message
    text = msg_obj.text or msg_obj.caption or ""
    parts = text.split(maxsplit=2)
    if len(parts) < 2:
        await msg_obj.reply_text(
            "用法：\n① /setqr 仓库名 链接\n② 直接发二维码图片，配文：/setqr 仓库名\n"
            "例如：/setqr 宾利仓 https://example.com/query\n"
            "恢复默认：/delqr 仓库名"
        )
        return
    cat = parts[1].strip()
    cats = list(_group_products(get_products(active_only=True)).keys())
    if cat not in cats:
        await msg_obj.reply_text("未找到该仓库。可用仓库：\n" + "、".join(cats))
        return
    if msg_obj.photo:
        file_id = msg_obj.photo[-1].file_id
        set_qr_config(cat, "image", file_id)
        await msg_obj.reply_text(f"✅ 已设置【{cat}】查件二维码图片。")
        return
    if len(parts) < 3 or not parts[2].strip().startswith(("http://", "https://")):
        await msg_obj.reply_text(
            "请补充链接（需以 http:// 或 https:// 开头）：\n"
            "/setqr 仓库名 https://..."
        )
        return
    link = parts[2].strip()
    set_qr_config(cat, "link", link)
    await msg_obj.reply_text(f"✅ 已设置【{cat}】查件二维码链接：\n{link}\n客人点该仓库时会收到对应二维码。")


async def setordergroup_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """管理员绑定下单群：
    - 在群里发 /setordergroup → 把本群设为下单群
    - 或私聊发 /setordergroup -1001234567890 手动指定群 id
    """
    if not is_admin(update.effective_user.id):
        return
    chat = update.effective_chat
    text = update.message.text or ""
    parts = text.split(maxsplit=1)
    if chat.type in ("group", "supergroup"):
        gid = str(chat.id)
        title = chat.title or ""
    elif len(parts) > 1 and parts[1].strip():
        gid = parts[1].strip()
        title = ""
    else:
        cur = get_order_group_id()
        await update.message.reply_text(
            f"当前下单群：{cur or '未绑定'}\n\n"
            "绑定方法（任选其一）：\n"
            "① 把机器人拉进「下单群」，会自动绑定；\n"
            "② 在下单群里发送 /setordergroup；\n"
            "③ 私聊发送 /setordergroup -1001234567890（群 id）。"
        )
        return
    try:
        chat_id = int(gid) if gid.lstrip("-").isdigit() else gid
    except Exception:
        await update.message.reply_text("群 id 格式不对，应为 -100 开头的数字。")
        return
    set_meta("order_group_id", str(gid))
    set_meta("order_group_title", title)
    test_ok = True
    try:
        await context.bot.send_message(
            chat_id,
            "✅ 本群已绑定为下单群！\n以后客人下单，订单会自动发到这里。",
        )
    except Exception as exc:
        test_ok = False
        logger.warning("绑定下单群测试发送失败: %s", exc)
    if chat.type in ("group", "supergroup"):
        if test_ok:
            await update.message.reply_text("✅ 已把本群设为下单群。")
    else:
        await update.message.reply_text(
            f"✅ 已设置下单群：{gid}\n" + ("" if test_ok else "⚠️ 但测试发送失败，请确认机器人已在该群里。")
        )


async def delqr_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        return
    text = update.message.text or ""
    parts = text.split(maxsplit=1)
    if len(parts) < 2:
        await update.message.reply_text("用法：/delqr 仓库名")
        return
    cat = parts[1].strip()
    del_qr_config(cat)
    await update.message.reply_text(f"✅ 已恢复【{cat}】默认二维码。")


# ---------- 实时库存图片 ----------
from functools import lru_cache

_STOCK_FONT_CANDIDATES = [
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "stock_font.otf"),
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
]


@lru_cache(maxsize=16)
def _stock_font(size):
    """加载中文字体；找不到时明确报错，避免生成中文方框图片。"""
    from PIL import ImageFont
    for path in _STOCK_FONT_CANDIDATES:
        try:
            if path.lower().endswith(".ttc"):
                return ImageFont.truetype(path, size, index=2)
            return ImageFont.truetype(path, size)
        except Exception:
            continue
    raise RuntimeError(
        "未找到中文字体，请确认 stock_font.otf 与 bot.py 在同一目录"
    )


def render_stock_image(cat, items, synced=""):
    """把某个仓库的实时库存画成一张 PNG 图片，返回 BytesIO。"""
    from PIL import Image, ImageDraw

    W = 1000
    PAD = 44
    ROW_H = 64
    TOP_H = 128
    FOOT_H = 96
    n = max(1, len(items))
    H = TOP_H + n * ROW_H + FOOT_H
    img = Image.new("RGB", (W, H), "#F4F7FB")
    d = ImageDraw.Draw(img)

    f_title = _stock_font(48)
    f_sub = _stock_font(27)
    f_name = _stock_font(34)
    f_state = _stock_font(28)
    f_foot = _stock_font(25)

    ok_n = sum(1 for p in items if p["stock"] > 0)
    out_n = len(items) - ok_n

    # 顶部标题栏（仅标题，无副标题）
    d.rectangle([0, 0, W, TOP_H], fill="#1F4E79")
    d.rectangle([0, TOP_H - 8, W, TOP_H], fill="#3B82C4")
    d.text((PAD, 34), f"{cat} · 实时库存", font=f_title, fill="#FFFFFF")

    # 商品列表
    y = TOP_H
    for i, p in enumerate(items):
        bg = "#FFFFFF" if i % 2 == 0 else "#EDF2F8"
        d.rectangle([PAD - 12, y + 4, W - PAD + 12, y + ROW_H - 4], fill=bg)
        stock = p.get("stock", 0)
        if stock <= 0:
            dot, pill_bg, pill_fg, label = "#D93025", "#FDE8E6", "#B3261E", "缺货"
        else:
            dot, pill_bg, pill_fg, label = "#188038", "#E2F3E7", "#126B2E", "有货"

        cy = y + ROW_H // 2
        d.ellipse([PAD + 4, cy - 8, PAD + 20, cy + 8], fill=dot)

        spec = (p.get("spec") or "").strip()
        name = (p.get("name") or "").strip()
        text = f"{name}  {spec}" if spec and spec not in name else name
        # 名字过长时截断，避免压到右侧状态标签
        max_name_w = W - PAD * 2 - 200
        while len(text) > 1 and d.textlength(text, font=f_name) > max_name_w:
            text = text[:-2] + "…"
        d.text((PAD + 38, y + 15), text, font=f_name, fill="#1F2937")

        # 右侧状态胶囊
        tw = d.textlength(label, font=f_state)
        pw = int(tw + 36)
        px2 = W - PAD
        px1 = px2 - pw
        d.rounded_rectangle([px1, cy - 22, px2, cy + 22], radius=22, fill=pill_bg)
        d.text((px1 + (pw - tw) / 2, cy - 17), label, font=f_state, fill=pill_fg)
        y += ROW_H

    # 底部说明
    d.rectangle([0, H - FOOT_H, W, H], fill="#E7EEF6")
    d.text((PAD, H - FOOT_H + 16),
           "数据同步自频道每日更新" + (f" · 最近同步 {synced}" if synced else ""),
           font=f_foot, fill="#4B5563")
    d.text((PAD, H - FOOT_H + 52), "点击「立即下单」开始选购", font=f_foot, fill="#1F4E79")

    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    buf.seek(0)
    buf.name = "stock.png"
    return buf


def stock_warehouse_menu():
    cats = list(_group_products(get_products(active_only=True)).keys())
    buttons = []
    row = []
    for cat in cats:
        row.append(InlineKeyboardButton(cat, callback_data=f"stk_{cat}"))
        if len(row) == 2:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)
    return InlineKeyboardMarkup(buttons)


async def show_stock(update: Update):
    """点「实时库存」：选仓库后只发该仓库频道库存原图。"""
    products = get_products(active_only=True)
    if not products:
        await msg(update).reply_text("暂时没有商品库存信息。", reply_markup=main_menu())
        return
    cats = list(_group_products(products).keys())
    await msg(update).reply_text(
        f"📦 请选择仓库，点击后发送该仓库最新库存图片（共 {len(cats)} 个仓库）：",
        reply_markup=stock_warehouse_menu(),
    )


async def stock_warehouse_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    data = q.data or ""
    if not data.startswith("stk_"):
        return
    cat = data[4:]
    chat_id = q.message.chat_id

    # 频道库存原图（你频道发的那张图，原样转发）
    if cat == "CHANNEL":
        fid = get_meta("channel_stock_image")
        if not fid:
            await context.bot.send_message(
                chat_id, "频道还没有发过库存图片，请在频道发一张库存图后重试。", reply_markup=main_menu()
            )
            return
        cap = (get_meta("channel_stock_caption") or "📦 频道库存原图").strip()
        if len(cap) > 900:
            cap = cap[:900] + "…"
        await context.bot.send_photo(chat_id, photo=fid, caption=cap, reply_markup=main_menu())
        return

    # 优先从频道消息直接复制原图：只发图片，不发说明文字和菜单。
    pid = _channel_post_id(cat)
    if pid:
        try:
            await context.bot.copy_message(
                chat_id=chat_id,
                from_chat_id=f"@{CHANNEL_USERNAME}",
                message_id=pid,
                caption="",
            )
            return
        except Exception as exc:
            logger.warning("复制频道库存原图失败(%s): %s", cat, exc)

    # 兜底：使用机器人已保存的频道原图，仍然只发图片。
    saved = get_meta(f"stock_image_{cat}")
    if saved:
        await context.bot.send_photo(chat_id, photo=saved)
        return

    # 都没有时才生成图片，避免客人收不到任何图片。
    products = get_products(active_only=True)
    items = [p for p in products if p["category"] == cat]
    if not items:
        await context.bot.send_message(chat_id, f"【{cat}】暂无商品库存信息。", reply_markup=main_menu())
        return
    synced = get_meta("stock_synced_at") or ""
    try:
        photo = render_stock_image(cat, items, synced)
    except Exception as exc:
        logger.exception("生成库存图片失败: %s", exc)
        await context.bot.send_message(chat_id, "库存图片生成失败，请稍后再试或联系客服。", reply_markup=main_menu())
        return
    await context.bot.send_photo(chat_id, photo=photo)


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
        amount = parse_money(text, minimum=MIN_RECHARGE, maximum=MAX_RECHARGE)
    except ValueError as exc:
        await update.message.reply_text(f"{exc}，请重新输入：")
        return RECHARGE_AMOUNT
    ensure_user(update.effective_user.id, update.effective_user.username or "")
    context.user_data["recharge_amount"] = amount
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

    try:
        rid = create_recharge(uid, amount, txid, proof)
    except ValueError as exc:
        await update.message.reply_text(f"提交失败：{exc}")
        return RECHARGE_TXID
    uname = display_user(update.effective_user, update.effective_user.id)
    kb = InlineKeyboardMarkup([[
        InlineKeyboardButton("✅ 通过", callback_data=f"adm_appr:{rid}"),
        InlineKeyboardButton("❌ 拒绝", callback_data=f"adm_rej:{rid}"),
    ]])
    await notify_admins(
        context,
        f"🆕 新充值申请\n单号：#{rid}\n用户：{uname}\n"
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
def _order_categories_view(uid):
    products = get_products(active_only=True)
    categories = sorted({p["category"] for p in products})
    buttons = [
        [InlineKeyboardButton(cat, callback_data=f"ord_cat:{idx}:0")]
        for idx, cat in enumerate(categories)
    ]
    buttons.append([InlineKeyboardButton("❌ 取消", callback_data="ord_cancel")])
    return (
        f"当前余额：{get_balance(uid):.2f} RMB\n\n请选择仓库/分类：",
        InlineKeyboardMarkup(buttons),
    )


async def order_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """快捷下单入口：提示客人按固定格式发送订单文本。"""
    products = get_products(active_only=True)
    if not products:
        await msg(update).reply_text("暂时没有商品可下单，请联系客服。", reply_markup=main_menu())
        return ConversationHandler.END
    context.user_data.pop("order", None)
    await msg(update).reply_text(
        "🛒 快捷下单\n\n"
        "请直接按下面格式发送订单：\n"
        "姓名 手机号\n"
        "收货地址\n"
        "商品名：口味×数量\n"
        "仓库名\n\n"
        "例如：\n"
        "张三 13800138000\n"
        "北京市朝阳区建国路88号\n"
        "冰爆：草莓×1\n"
        "冰熊：原味×2\n"
        "高维：葡萄×1\n"
        "宾利仓\n\n"
        "发送后机器人会自动核对商品、库存和余额，并显示订单确认。",
        reply_markup=main_menu(),
    )
    return ConversationHandler.END


async def order_select(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if q.data == "ord_cancel":
        context.user_data.clear()
        await q.edit_message_text("已取消下单。")
        return ConversationHandler.END
    if q.data == "ord_cats":
        text, markup = _order_categories_view(update.effective_user.id)
        await q.edit_message_text(text, reply_markup=markup)
        return ORDER_PRODUCT
    if q.data.startswith("ord_cat:"):
        try:
            _, cat_idx_raw, page_raw = q.data.split(":", 2)
            cat_idx, page = int(cat_idx_raw), int(page_raw)
        except (ValueError, TypeError):
            await q.answer("分类参数无效", show_alert=True)
            return ORDER_PRODUCT
        categories = sorted({p["category"] for p in get_products(active_only=True)})
        if cat_idx < 0 or cat_idx >= len(categories):
            await q.answer("分类不存在", show_alert=True)
            return ORDER_PRODUCT
        category = categories[cat_idx]
        products = [p for p in get_products(active_only=True) if p["category"] == category]
        page_size = 20
        pages = max(1, (len(products) + page_size - 1) // page_size)
        page = max(0, min(page, pages - 1))
        chunk = products[page * page_size:(page + 1) * page_size]
        buttons = [[InlineKeyboardButton(
            f"{p['name']}（{p['price']:.2f} RMB）", callback_data=f"ord_sel:{p['id']}"
        )] for p in chunk]
        nav = []
        if page > 0:
            nav.append(InlineKeyboardButton("⬅️ 上一页", callback_data=f"ord_cat:{cat_idx}:{page-1}"))
        if page + 1 < pages:
            nav.append(InlineKeyboardButton("下一页 ➡️", callback_data=f"ord_cat:{cat_idx}:{page+1}"))
        if nav:
            buttons.append(nav)
        buttons.append([InlineKeyboardButton("🔙 返回分类", callback_data="ord_cats")])
        buttons.append([InlineKeyboardButton("❌ 取消", callback_data="ord_cancel")])
        await q.edit_message_text(
            f"【{category}】共 {len(products)} 种，第 {page + 1}/{pages} 页\n请选择商品：",
            reply_markup=InlineKeyboardMarkup(buttons),
        )
        return ORDER_PRODUCT
    pid = int(q.data.split(":")[1])
    p = get_product(pid)
    if not p or not p["active"]:
        await q.edit_message_text("该商品已下架，请重新下单。")
        return ConversationHandler.END
    context.user_data["order"]["pid"] = pid
    context.user_data["order"]["product"] = p
    await q.edit_message_text(
        f"已选择：{p['name']} | {p['spec']}\n"
        f"单价：{p['price']:.2f} RMB，库存 {p['stock']} 件。\n\n"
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
        f"合计：{total:.2f} RMB\n"
        f"当前余额：{bal:.2f} RMB\n"
        f"收货信息：{shipping}\n\n"
        f"{ORDER_REMINDER}\n"
    )
    if bal + 1e-9 < total:
        kb = InlineKeyboardMarkup([[
            InlineKeyboardButton("💵 去充值", callback_data="ord_torecharge"),
            InlineKeyboardButton("❌ 取消", callback_data="ord_cancel"),
        ]])
        await update.message.reply_text(
            summary + f"\n⚠️ 余额不足，还差 {total - bal:.2f} RMB，请先充值。",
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
    uname = display_user(update.effective_user, update.effective_user.id)
    await q.edit_message_text(
        f"✅ 下单成功！订单号 #{oid}\n合计 {o['total']:.2f} RMB 已从余额扣除。\n"
        "我们会尽快为你发货，订单状态可联系客服查询。\n\n"
        + ORDER_REMINDER
    )
    await notify_user(
        context, uid,
        f"✅ 订单 #{oid} 已提交成功！\n商品：{o['product']['name']} x {o['qty']}\n"
        f"合计：{o['total']:.2f} RMB\n收货信息：{o['shipping']}",
    )
    spec = f" {o['product'].get('spec')}" if o['product'].get("spec") else ""
    copy_info = (
        f"📦 商品：{o['product'].get('category', '')}｜{o['product']['name']}{spec}\n"
        f"🔢 数量：{o['qty']} 件\n"
        f"📍 收货信息：\n{o['shipping']}"
    )
    await send_to_order_group(
        context,
        f"🛒 新订单 #{oid}\n"
        f"👤 客户：{uname}\n"
        f"📦 商品：{o['product'].get('category', '')}｜{o['product']['name']}{spec}\n"
        f"🔢 数量：{o['qty']} 件\n"
        f"💰 合计：{o['total']:.2f} RMB（已从余额扣除）\n"
        f"📍 收货信息：\n{o['shipping']}\n"
        f"🕒 下单时间：{now_cn()}\n"
        f"🚚 发货后标记：/ship {oid} 快递单号",
        copy_text=copy_info,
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
# 快捷下单：客人直接发送「收货信息 + 商品[：口味]×数量 + 仓库」消息即可下单
# 格式示例：
#   张三 13800138000
#   北京市朝阳区建国路88号
#   冰爆：草莓×1          ← 商品名：口味×数量（口味可省略）
#   宾利仓                ← 仓库名（也可省略）
# 也兼容：宾利仓：冰爆×1 / 品类：宾利仓 冰爆×1 / 冰爆×1 宾利仓
# ============================================================
_QUICK_ITEM_COLON_RE = re.compile(
    r"^(.+?)\s*[：:]\s*(.+?)\s*[×xX*]\s*(\d+)\s*(?:件|个|支|盒|瓶|套)?$"
)
_QUICK_ITEM_NOCOLON_RE = re.compile(
    r"^(.+?)\s*[×xX*]\s*(\d+)\s*(?:件|个|支|盒|瓶|套)?$"
)
# 商品行前的标签词（如「品类：口味×1」里的「品类：」），不是仓库名
_QUICK_LABEL_PREFIX_RE = re.compile(
    r"^(?:品类|商品|品名|货品|商品名称|产品|口味|名称)\s*[：:]\s*"
)
_QUICK_GENERIC_A = {"品类", "商品", "品名", "货品", "商品名称", "产品", "名称", "口味", "下单"}

_QUICK_WH_CACHE = {"names": set(), "ts": 0.0}


def _quick_warehouse_names():
    """所有可用仓库名（内置 + 数据库实际分类），缓存 5 分钟。"""
    import time as _time
    now = _time.time()
    if _QUICK_WH_CACHE["names"] and now - _QUICK_WH_CACHE["ts"] < 300:
        return _QUICK_WH_CACHE["names"]
    names = set(WAREHOUSES)
    try:
        for p in get_products(active_only=False):
            if p.get("category"):
                names.add(p["category"])
    except Exception:
        pass
    _QUICK_WH_CACHE["names"] = names
    _QUICK_WH_CACHE["ts"] = now
    return names


def _quick_warehouse_line(line):
    """判断独立的一行是否为仓库名，是则返回仓库名，否则返回空字符串。"""
    cleaned = _EMOJI_STRIP_RE.sub("", line).strip()
    cleaned = re.sub(r"[：:]\s*$", "", cleaned).strip()
    cleaned = re.sub(r"^(?:仓库|发货仓|仓)\s*[：:]\s*", "", cleaned).strip()
    if not cleaned or len(cleaned) > 18:
        return ""
    for w in _quick_warehouse_names():
        if cleaned == w or cleaned.replace(" ", "") == w.replace(" ", ""):
            return w
    # 兜底：不含数字、以 仓/库/柜/系列 结尾的短名称
    if (re.search(r"(仓|库|柜|系列)$", cleaned)
            and not re.search(r"\d", cleaned) and len(cleaned) <= 16):
        return cleaned
    return ""


def _quick_extract_wh(s):
    """从字符串中找出已知仓库名并剥离出来，返回 (仓库名, 剩余文本)。"""
    for w in sorted(_quick_warehouse_names(), key=len, reverse=True):
        if w and w in s:
            return w, s.replace(w, " ", 1).strip()
    return "", s


def _parse_quick_order(text):
    """识别「收货信息 + 商品：口味×数量 + 仓库名」格式，返回 dict 或 None。
    第一行必须包含电话号码（7 位以上数字），且至少有一行商品×数量。
    每个商品项为 dict：{"warehouse": 仓库名, "product": 商品名, "flavor": 口味, "qty": 数量}
    """
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    if len(lines) < 3:
        return None
    if not re.search(r"\d{7,}", lines[0]):
        return None
    wh_names = _quick_warehouse_names()
    items = []
    shipping_lines = []
    separate_wh = ""
    for ln in lines:
        # 1) 独立一行仓库名（如最后一行「宾利仓」）
        wh = _quick_warehouse_line(ln)
        if wh:
            separate_wh = wh
            continue
        cleaned = _QUICK_LABEL_PREFIX_RE.sub("", ln).strip()
        wh_inline, cleaned_body = _quick_extract_wh(cleaned)
        cleaned_body = re.sub(r"^[\s：:]+", "", cleaned_body).strip()
        m = _QUICK_ITEM_COLON_RE.match(cleaned_body)
        if m:
            left = m.group(1).strip()
            right = m.group(2).strip()
            qty = int(m.group(3))
            # 形如「宾利仓：冰爆：草莓×1」时，right 里还带口味
            flavor = ""
            if re.search(r"[：:]", right):
                rp = re.split(r"[：:]", right, 1)
                right = rp[0].strip()
                flavor = rp[1].strip()
            if left in _QUICK_GENERIC_A:
                left = ""
            if left and left in wh_names:
                # 仓库：商品×数量
                items.append({"warehouse": left, "product": right, "flavor": flavor, "qty": qty})
            elif left and not wh_inline:
                # 商品：口味×数量（口味若其实不存在，匹配时会被忽略）
                items.append({"warehouse": "", "product": left, "flavor": right, "qty": qty})
            else:
                # 有内联仓库前缀，或「品类：商品：口味×数量」
                pf = flavor
                prod = right
                if left:
                    prod = left
                    pf = right
                items.append({"warehouse": wh_inline, "product": prod, "flavor": pf, "qty": qty})
            continue
        m = _QUICK_ITEM_NOCOLON_RE.match(cleaned_body)
        if m:
            items.append({
                "warehouse": wh_inline,
                "product": m.group(1).strip(),
                "flavor": "",
                "qty": int(m.group(2)),
            })
            continue
        # 忽略说明性词语（如「例如」「格式：」），避免混进收货信息
        if re.match(r"^(例如|例：?|比如|格式[:：]?|模板[:：]?|样例[:：]?|示例[:：]?)$", ln.strip()):
            continue
        shipping_lines.append(ln)
    if not items:
        return None
    # 独立仓库行作为仓库名，补到没有仓库的商品项上
    if separate_wh:
        for it in items:
            if not it["warehouse"]:
                it["warehouse"] = separate_wh
    return {"shipping": "\n".join(shipping_lines), "items": items}


def _quick_kw_score(kw, p):
    """关键词与商品（仓库/品名/规格）的匹配分数，0 表示不匹配。"""
    kw = (kw or "").strip().lower()
    if not kw:
        return 0
    cat = (p.get("category") or "").lower()
    name = (p.get("name") or "").lower()
    spec = (p.get("spec") or "").lower()
    best = 0
    if kw == name:
        best = max(best, 100)
    elif kw in name or (name and name in kw):
        best = max(best, 80)
    if kw == cat:
        best = max(best, 95)
    elif kw in cat or (cat and cat in kw):
        best = max(best, 70)
    if kw == spec:
        best = max(best, 78)
    elif kw in spec or (spec and spec in kw):
        best = max(best, 60)
    return best


def _quick_search(a, b):
    """按「A：B」匹配商品：A 可匹配仓库/品名，B 匹配品名/规格/仓库。"""
    products = get_products(active_only=True)
    scored = []
    for p in products:
        if a:
            sa = _quick_kw_score(a, p)
            sb = _quick_kw_score(b, p)
            if sa and sb:
                scored.append((sa + sb, p))
        else:
            sb = _quick_kw_score(b, p)
            if sb:
                scored.append((sb, p))
    if not scored:
        return []
    scored.sort(key=lambda x: (-x[0], x[1]["id"]))
    top = scored[0][0]
    return [p for s, p in scored if s == top]


def _quick_summary(p, qty, shipping, flavor="", shipping_fee=0.0):
    goods_total = round(p["price"] * qty, 2)
    total = round(goods_total + shipping_fee, 2)
    spec = f" | {p['spec']}" if p["spec"] else ""
    flavor_line = f"口味：{flavor}\n" if flavor else ""
    fee_line = f"偏远地区运费：{shipping_fee:.2f} RMB\n" if shipping_fee else ""
    return (
        "📋 订单确认\n\n"
        f"商品：{p['name']}{spec}（{p['category']}）\n"
        f"{flavor_line}"
        f"数量：{qty} 件\n"
        f"单价：{p['price']:.2f} RMB\n"
        f"{fee_line}"
        f"合计：{total:.2f} RMB\n"
        f"收货信息：\n{shipping}\n\n"
        f"{ORDER_REMINDER}\n\n"
        "确认无误请点击「✅ 确认下单」。"
    ), total


def _quick_summary_multi(resolved, shipping, shipping_fee=0.0):
    """多商品订单确认文本。resolved: [{name,spec,category,price,qty,flavor}]"""
    lines = []
    total = 0.0
    for i, r in enumerate(resolved, 1):
        spec = f" | {r['spec']}" if r.get("spec") else ""
        flavor = f"（{r['flavor']}）" if r.get("flavor") else ""
        sub = round(r["price"] * r["qty"], 2)
        total += sub
        lines.append(
            f"{i}. {r['name']}{spec}{flavor}（{r.get('category', '')}）\n"
            f"   {r['qty']} × {r['price']:.2f} = {sub:.2f} RMB"
        )
    goods_total = round(total, 2)
    total = round(goods_total + shipping_fee, 2)
    fee_line = f"偏远地区运费：{shipping_fee:.2f} RMB\n" if shipping_fee else ""
    text = (
        "📋 订单确认\n\n"
        + "\n".join(lines)
        + f"\n\n共 {len(resolved)} 种商品\n"
        + fee_line
        + f"合计：{total:.2f} RMB\n"
        + f"收货信息：\n{shipping}\n\n"
        + f"{ORDER_REMINDER}\n\n"
        + "确认无误请点击「✅ 确认下单」。"
    )
    return text, total


def _prod_short(p):
    spec = f" | {p['spec']}" if p.get("spec") else ""
    return f"{p['name']}{spec}（{p['category']}）"


async def quick_order(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    """处理快捷下单消息。已识别并处理返回 True，否则返回 False。
    支持一次下多种商品；每种商品只取匹配度最高的一个，未匹配的会提示。"""
    text = update.message.text or ""
    parsed = _parse_quick_order(text)
    if not parsed:
        return False
    items = parsed["items"]
    shipping = parsed["shipping"]

    # 逐项匹配商品（仓库+品名+口味），只取分数最高的一个
    resolved = []
    missing = []
    for it in items:
        a, b, qty, flavor = it["warehouse"], it["product"], it["qty"], it.get("flavor", "")
        if qty <= 0:
            await update.message.reply_text("数量必须大于 0，请重新发送。", reply_markup=main_menu())
            return True
        hits = _quick_search(a, b)
        if not hits and flavor:
            hits = _quick_search(a, flavor)
            if hits:
                b, flavor = flavor, b
        if not hits:
            label = f"{a}：{b}" if a else b
            if flavor:
                label += f"（{flavor}）"
            missing.append(label)
            continue
        p = hits[0]
        resolved.append({
            "pid": p["id"], "name": p["name"], "spec": p["spec"],
            "category": p["category"], "price": p["price"],
            "qty": qty, "flavor": flavor, "stock": p["stock"],
        })
    if missing:
        await update.message.reply_text(
            "以下商品未找到，请核对仓库/品名后重发：\n"
            + "\n".join(f"  • {m}" for m in missing)
            + "\n\n格式：\n姓名 电话\n地址\n商品名：口味×数量\n仓库名",
            reply_markup=main_menu(),
        )
        return True
    if not resolved:
        return False

    # 库存检查
    for r in resolved:
        if r["stock"] < r["qty"]:
            await update.message.reply_text(
                f"库存不足：「{_prod_short(r)}」当前仅剩 {r['stock']} 件。",
                reply_markup=main_menu(),
            )
            return True

    # 地区/运费/包裹限制
    ship_fee, ship_err = shipping_rules(resolved, shipping)
    if ship_err:
        await update.message.reply_text(ship_err, reply_markup=main_menu())
        return True

    # 合计与余额
    total = round(sum(round(r["price"] * r["qty"], 2) for r in resolved) + ship_fee, 2)
    bal = get_balance(update.effective_user.id)
    if len(resolved) == 1:
        text_out, total = _quick_summary(
            {"name": resolved[0]["name"], "spec": resolved[0]["spec"],
             "category": resolved[0]["category"], "price": resolved[0]["price"]},
            resolved[0]["qty"], shipping, resolved[0].get("flavor", ""), ship_fee,
        )
    else:
        text_out, total = _quick_summary_multi(resolved, shipping, ship_fee)
    if bal + 1e-9 < total:
        await update.message.reply_text(
            text_out.split("\n\n确认无误")[0]
            + f"\n\n⚠️ 余额不足，还差 {total - bal:.2f} RMB，请先点击「💵 充值」。",
            reply_markup=main_menu(),
        )
        return True

    context.user_data["qo"] = {
        "shipping": shipping, "total": total, "resolved": resolved,
        "shipping_fee": ship_fee, "multi": len(resolved) > 1,
        "raw": (text or "").strip(),  # 客人原始下单文本，发群时原样展示
    }
    kb = InlineKeyboardMarkup([[
        InlineKeyboardButton("✅ 确认下单", callback_data="qo_ok"),
        InlineKeyboardButton("❌ 取消", callback_data="qo_cancel"),
    ]])
    await update.message.reply_text(text_out, reply_markup=kb)
    return True


async def quick_order_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    data = q.data or ""
    if data == "qo_cancel":
        context.user_data.pop("qo", None)
        await q.edit_message_text("已取消下单。")
        return
    qo = context.user_data.get("qo")
    if not qo:
        await q.edit_message_text("下单信息已过期，请重新发送下单消息。")
        return
    uid = update.effective_user.id
    if data.startswith("qo_pick:"):
        pid = int(data.split(":", 1)[1])
        if pid not in qo.get("candidates", []):
            await q.edit_message_text("该商品不在候选中，请重新发送下单消息。")
            return
        p = get_product(pid)
        if not p or not p["active"]:
            await q.edit_message_text("该商品已下架，请重新下单。")
            return
        qty = qo["qty"]
        total = round(p["price"] * qty, 2)
        bal = get_balance(uid)
        if p["stock"] < qty:
            await q.edit_message_text(f"库存不足：「{_prod_short(p)}」当前仅剩 {p['stock']} 件。")
            return
        qo.update({"pid": pid, "total": total})
        text_out, _ = _quick_summary(p, qty, qo["shipping"], qo.get("flavor", ""))
        if bal + 1e-9 < total:
            await q.edit_message_text(
                text_out.split("\n\n确认无误")[0]
                + f"\n\n⚠️ 余额不足，还差 {total - bal:.2f} RMB，请先点击「💵 充值」。"
            )
            return
        kb = InlineKeyboardMarkup([[
            InlineKeyboardButton("✅ 确认下单", callback_data="qo_ok"),
            InlineKeyboardButton("❌ 取消", callback_data="qo_cancel"),
        ]])
        await q.edit_message_text(text_out, reply_markup=kb)
        return
    if data == "qo_ok":
        resolved = qo.get("resolved")
        shipping = qo.get("shipping", "")
        # 兼容旧格式（单商品 pid/qty）
        if not resolved and qo.get("pid"):
            p = get_product(qo["pid"])
            resolved = [{
                "pid": qo["pid"], "name": p["name"], "spec": p["spec"],
                "category": p["category"], "price": p["price"],
                "qty": qo["qty"], "flavor": qo.get("flavor", ""),
            }]

        ok, result = place_order_multi(uid, resolved, shipping)
        if not ok:
            msg = result.get("error", "未知错误") if isinstance(result, dict) else str(result)
            await q.edit_message_text(f"下单失败：{msg}\n请重新下单或先充值。")
            return

        oid = result["oid"]
        total = result["total"]
        items = result["items"]
        ship_fee = result.get("shipping_fee", 0.0)
        fee_line = f"偏远地区运费：{ship_fee:.2f} RMB\n" if ship_fee else ""
        context.user_data.pop("qo", None)

        # 客户成功消息
        item_lines = []
        for it in items:
            fl = f"（{it['flavor']}）" if it.get("flavor") else ""
            item_lines.append(f"  • {it['name']} x {it['qty']}{fl}")
        await q.edit_message_text(
            f"✅ 下单成功！订单号 #{oid}\n"
            + "\n".join(item_lines)
            + ("\n" + fee_line if fee_line else "")
            + f"合计 {total:.2f} RMB 已从余额扣除。\n"
            "我们会尽快为你发货，订单状态可联系客服查询。\n\n"
            + ORDER_REMINDER
        )

        uname = display_user(update.effective_user, update.effective_user.id)
        flavor_line_all = "".join(
            f"\n🍓 {it['name']}｜口味：{it['flavor']}" for it in items if it.get("flavor")
        )
        item_summary = "\n".join(
            f"  • {it['name']} x {it['qty']}" for it in items
        )
        # 群里优先原样展示客人发送的下单文本；没有原文时（如旧格式）回退到整理格式
        raw = (qo.get("raw") or "").strip()
        if raw:
            group_body = raw
        else:
            group_items = "\n".join(
                f"    • {it.get('category','')}｜{it['name']}"
                + (f" {it.get('spec','')}" if it.get("spec") else "")
                + (f"（{it['flavor']}）" if it.get("flavor") else "")
                + f" x {it['qty']}"
                for it in items
            )
            group_body = f"📍 收货信息：\n{shipping}\n📦 商品：\n{group_items}"
        await send_to_order_group(
            context,
            f"🛒 新订单 #{oid}\n"
            f"👤 客户：{uname}\n\n"
            f"{group_body}\n\n"
            f"{fee_line}💰 合计：{total:.2f} RMB（已从余额扣除）\n"
            f"🕒 下单时间：{now_cn()}\n"
            f"🚚 发货后标记：/ship {oid} 快递单号",
            copy_text=group_body,
        )
        low = low_stock(LOW_STOCK_THRESHOLD)
        if low:
            lines = ["⚠️ 低库存提醒，请及时补货：", ""]
            for x in low:
                lines.append(f"#{x['id']} {x['name']} — 仅剩 {x['stock']} 件")
            await notify_admins(context, "\n".join(lines))
        return
    await q.edit_message_text("未知操作，请重新发送下单消息。")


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
        [InlineKeyboardButton("➕ 添加积分（管理员）", callback_data="adm_addbal")],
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
                f"#{o['id']} [{cn}] 用户 {o['user_id']} | {o['total']:.2f} RMB | {o['created_at']}"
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
        items = "、".join(
            f"{i['name']}{('（' + i['flavor'] + '）') if i.get('flavor') else ''} x{i['qty']}"
            for i in json.loads(o["items"])
        )
        text = (
            f"📋 订单 #{oid}\n\n"
            f"状态：{cn}\n"
            f"用户：{o['user_id']}\n"
            f"金额：{o['total']:.2f} RMB\n"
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
                f"⚠️ 确认取消订单 #{oid}？\n将退还 {o['total']:.2f} RMB 给客户并恢复库存。",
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
            user_text = f"❌ 你的订单 #{oid} 已取消，{o['total']:.2f} RMB 已退回余额。"
        await notify_user(context, o["user_id"], user_text)
        return

    if data.startswith("adm_track:"):
        oid = data.split(":")[1]
        await q.edit_message_text(
            f"请发送命令填写快递单号：\n/ship {oid} 你的单号\n例如：/ship {oid} SF1234567890"
        )
        return

    if data == "adm_products" or data.startswith("adm_products:"):
        try:
            page = int(data.split(":", 1)[1]) if ":" in data else 0
        except ValueError:
            page = 0
        products = get_products(active_only=False)
        page_size = 15
        pages = max(1, (len(products) + page_size - 1) // page_size)
        page = max(0, min(page, pages - 1))
        chunk = products[page * page_size:(page + 1) * page_size]
        lines = [f"商品列表（第 {page + 1}/{pages} 页）：", ""]
        buttons = []
        for p in chunk:
            state = "上架" if p["active"] else "下架"
            lines.append(
                f"#{p['id']} {p['name']} | {p['price']:.2f} RMB | "
                f"库存 {p['stock']} | {state}"
            )
            buttons.append([
                InlineKeyboardButton(f"改库存 #{p['id']}", callback_data=f"adm_stock:{p['id']}"),
                InlineKeyboardButton(f"上架/下架 #{p['id']}", callback_data=f"adm_toggle:{p['id']}"),
            ])
        nav = []
        if page > 0:
            nav.append(InlineKeyboardButton("⬅️ 上一页", callback_data=f"adm_products:{page-1}"))
        if page + 1 < pages:
            nav.append(InlineKeyboardButton("下一页 ➡️", callback_data=f"adm_products:{page+1}"))
        if nav:
            buttons.append(nav)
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
        await q.edit_message_text("已切换上架状态。", reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🔙 返回商品列表", callback_data="adm_products:0")]
        ]))
        return

    if data == "adm_addbal":
        await q.edit_message_text(
            "➕ 添加积分（管理员）\n\n"
            "发送命令给指定用户增加余额：\n"
            "/addbalance 用户名 金额 备注\n\n"
            "例如：\n"
            "/addbalance @zhangsan 50 活动赠送\n\n"
            "• 也兼容数字 ID：/addbalance 123456789 50\n"
            "• 金额为负数是扣减积分，不会扣成负数\n"
            "• 可以不加备注\n"
            "• 用户会收到到账通知",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🔙 返回", callback_data="adm_back")]
            ]),
        )
        return

    if data == "adm_back":
        await q.edit_message_text("管理员面板：", reply_markup=admin_kb())
        return


async def getbalance_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """管理员查积分：/getbalance @用户名 或 /getbalance 数字ID；不带参数列出全部。"""
    if not is_admin(update.effective_user.id):
        return
    parts = update.message.text.split(None, 1)
    if len(parts) < 2 or not parts[1].strip():
        with _conn() as c:
            rows = c.execute(
                "SELECT user_id, username, balance FROM users ORDER BY balance DESC"
            ).fetchall()
        if not rows:
            await update.message.reply_text("还没有任何用户记录。")
            return
        lines = ["💳 全体用户积分（按积分从高到低）：", ""]
        for r in rows:
            name = f"@{r['username']}" if r["username"] else "（无用户名）"
            lines.append(f"{name}（{r['user_id']}）：{r['balance']:.2f}")
        await reply_long(update, "\n".join(lines))
        return
    ref = parts[1].strip()
    uid, err = await resolve_user_ref(ref, context)
    if err:
        await update.message.reply_text(f"❌ {err}")
        return
    u = get_user(uid)
    if not u:
        await update.message.reply_text(f"该用户（{uid}）还没有记录，积分为 0。")
        return
    name = f"@{u['username']}" if u.get("username") else "（无用户名）"
    await update.message.reply_text(
        f"💳 用户积分\n\n{name}（{uid}）\n"
        f"当前积分：{u['balance']:.2f}\n可用余额：{u['balance']:.2f} RMB"
    )


async def addbalance_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """管理员给用户添加/扣减积分：/addbalance 用户名或用户ID 金额 [备注]"""
    if not is_admin(update.effective_user.id):
        return
    try:
        parts = update.message.text.split(None, 3)
        ref = parts[1]
        amount = parse_money(parts[2], minimum=-1_000_000, maximum=1_000_000)
        note = parts[3].strip() if len(parts) > 3 else ""
    except Exception:
        await update.message.reply_text(
            "格式：/addbalance 用户名 金额 备注\n"
            "例如：/addbalance @zhangsan 50 活动赠送\n"
            "也可用数字 ID，金额为负数表示扣减积分。"
        )
        return
    uid, err = await resolve_user_ref(ref, context)
    if err:
        await update.message.reply_text(f"❌ {err}")
        return
    if amount == 0:
        await update.message.reply_text("金额不能为 0。")
        return
    new_bal, old_bal = add_balance(uid, amount)
    if new_bal is None:
        await update.message.reply_text(
            f"❌ 扣减失败：该用户当前余额只有 {old_bal:.2f} RMB，不能扣成负数。"
        )
        return
    sign = "＋" if amount > 0 else ""
    text = (
        f"✅ 已给用户 {uid} {'添加' if amount > 0 else '扣减'} "
        f"{abs(amount):.2f} 积分（{sign}{amount:.2f} RMB）\n"
        f"余额：{old_bal:.2f} → {new_bal:.2f} RMB"
    )
    if note:
        text += f"\n备注：{note}"
    await update.message.reply_text(text)
    user_msg = (
        f"🎁 管理员已为你的账户{'添加' if amount > 0 else '扣减'} "
        f"{abs(amount):.2f} 积分（{sign}{amount:.2f} RMB）。\n"
        f"当前余额：{new_bal:.2f} RMB"
    )
    if note:
        user_msg += f"\n备注：{note}"
    await notify_user(context, uid, user_msg)


def _split_rule_items(raw):
    return [x.strip() for x in re.split(r"[,，、]", raw or "") if x.strip()]


def _parse_rule_map(raw):
    out = {}
    for item in _split_rule_items(raw):
        if ":" in item:
            k, v = item.split(":", 1)
        elif "：" in item:
            k, v = item.split("：", 1)
        else:
            continue
        k = k.strip()
        try:
            amount = parse_money(v.strip(), minimum=0, maximum=100000)
        except ValueError:
            continue
        if k:
            out[k] = amount
    return out


async def setban_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """管理员设置禁区：/setban 新疆,西藏；/setban 清空"""
    if not is_admin(update.effective_user.id):
        return
    raw = update.message.text.split(" ", 1)[1].strip() if " " in update.message.text else ""
    if raw in ("清空", "无", "none", "off"):
        set_meta("shipping_banned", "[]")
        await update.message.reply_text("✅ 已清空禁区设置。")
        return
    areas = _split_rule_items(raw)
    if not areas:
        await update.message.reply_text("格式：/setban 新疆,西藏\n清空：/setban 清空")
        return
    set_meta("shipping_banned", json.dumps(areas, ensure_ascii=False))
    await update.message.reply_text("✅ 禁区已设置：" + "、".join(areas))


async def setremote_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """管理员设置偏远地区运费：/setremote 新疆:20,西藏:30"""
    if not is_admin(update.effective_user.id):
        return
    raw = update.message.text.split(" ", 1)[1].strip() if " " in update.message.text else ""
    if raw in ("清空", "无", "none", "off"):
        set_meta("shipping_remote", "{}")
        await update.message.reply_text("✅ 已清空偏远地区运费。")
        return
    rules = _parse_rule_map(raw)
    if not rules:
        await update.message.reply_text("格式：/setremote 新疆:20,西藏:30\n清空：/setremote 清空")
        return
    set_meta("shipping_remote", json.dumps(rules, ensure_ascii=False))
    text = "、".join(f"{k}:{v:.2f}" for k, v in rules.items())
    await update.message.reply_text(f"✅ 偏远地区运费已设置：{text}")


async def setlimit_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """管理员设置仓库包裹上限：/setlimit 宾利仓 10；/setlimit default 10"""
    if not is_admin(update.effective_user.id):
        return
    parts = update.message.text.split()
    if len(parts) != 3:
        await update.message.reply_text("格式：/setlimit 仓库名 件数\n默认：/setlimit default 10")
        return
    cat, raw = parts[1].strip(), parts[2].strip()
    try:
        limit = parse_quantity(raw, maximum=100000)
    except ValueError as exc:
        await update.message.reply_text(f"❌ {exc}")
        return
    if cat.lower() in ("default", "默认", "全部"):
        set_meta("warehouse_default_limit", str(limit))
        await update.message.reply_text(f"✅ 默认包裹上限已设为 {limit} 件。")
        return
    limits = _rule_map("warehouse_limits")
    limits[cat] = limit
    set_meta("warehouse_limits", json.dumps(limits, ensure_ascii=False))
    await update.message.reply_text(f"✅ 【{cat}】包裹上限已设为 {limit} 件。")


async def shiprules_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """查看当前运费与包裹规则。"""
    if not is_admin(update.effective_user.id):
        return
    banned = _rule_list("shipping_banned")
    remote = _rule_map("shipping_remote")
    limits = _rule_map("warehouse_limits")
    default_limit = get_meta("warehouse_default_limit") or "0"
    lines = ["🚚 当前下单规则：", ""]
    lines.append("禁区：" + ("、".join(banned) if banned else "未设置"))
    lines.append("偏远运费：" + ("、".join(f"{k}:{v:.2f}" for k, v in remote.items()) if remote else "未设置"))
    lines.append("默认包裹上限：" + str(default_limit) + " 件")
    lines.append("各仓上限：" + ("、".join(f"{k}:{int(v)}" for k, v in limits.items()) if limits else "未设置"))
    await reply_long(update, "\n".join(lines))


async def addproduct_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        return
    try:
        raw = update.message.text.split(" ", 1)[1]
        name, spec, price, stock, category = [x.strip() for x in raw.split("|")]
        price = parse_money(price, minimum=0.01)
        stock = parse_quantity(stock, maximum=1_000_000)
        pid = add_product(name, spec, price, stock, category)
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
        set_stock(int(pid), parse_quantity(n, maximum=1_000_000))
        await update.message.reply_text(f"✅ 商品 #{pid} 库存已改为 {n}")
    except Exception:
        await update.message.reply_text("格式：/stock 商品ID 新库存数量")


async def price_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        return
    try:
        _, pid, p = update.message.text.split()
        set_price(int(pid), parse_money(p, minimum=0.01))
        await update.message.reply_text(f"✅ 商品 #{pid} 价格已改为 {p} RMB")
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
            f"#{o['id']} [{cn}] 用户 {o['user_id']} | {o['total']:.2f} RMB | "
            f"{o['created_at']}\n  {o['shipping']}"
            + (f"\n  快递单号：{o['tracking_no']}" if o["tracking_no"] else "")
        )
    await reply_long(update, "\n".join(lines))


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
    await reply_long(update, "\n".join(lines))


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
    await reply_long(update, "\n".join(lines))


# ============================================================
# 组装
# ============================================================
async def on_error(update: Update, context: ContextTypes.DEFAULT_TYPE):
    logger.exception("处理更新时发生异常: %s", context.error)


def build_app() -> Application:
    if not BOT_TOKEN:
        raise SystemExit("缺少环境变量 BOT_TOKEN")
    if not ADMIN_IDS:
        raise SystemExit("缺少环境变量 ADMIN_IDS")
    if not USDT_ADDRESS:
        raise SystemExit("缺少环境变量 USDT_ADDRESS")
    init_db()
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_error_handler(on_error)

    # 机器人被拉进群时自动绑定为下单群
    app.add_handler(ChatMemberHandler(on_my_chat_member, ChatMemberHandler.MY_CHAT_MEMBER))
    # 管理员回调放在会话前面，确保管理员按钮优先响应
    app.add_handler(CallbackQueryHandler(admin_callback, pattern=r"^adm_"))
    # 客人选仓库查价格（wh_ 前缀），独立于会话，放在会话前面
    app.add_handler(CallbackQueryHandler(price_warehouse_callback, pattern=r"^wh_"))
    # 客人选仓库看实时库存图片（stk_ 前缀）
    app.add_handler(CallbackQueryHandler(stock_warehouse_callback, pattern=r"^stk_"))
    # 快捷下单按钮（确认/取消/选候选）
    app.add_handler(CallbackQueryHandler(quick_order_cb, pattern=r"^qo_"))
    # 查件二维码：按仓库显示二维码
    app.add_handler(CallbackQueryHandler(qr_callback, pattern=r"^qr_"))
    # 联系客服：点按钮复制客服号
    app.add_handler(CallbackQueryHandler(cs_copy_callback, pattern=r"^cs_copy$"))

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("id", id_cmd))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("balance", balance_cmd))
    app.add_handler(CommandHandler("myorders", myorders_cmd))
    app.add_handler(CommandHandler("admin", admin_cmd))
    app.add_handler(CommandHandler("addproduct", addproduct_cmd))
    app.add_handler(CommandHandler("addbalance", addbalance_cmd))
    app.add_handler(CommandHandler("getbalance", getbalance_cmd))
    app.add_handler(CommandHandler("setban", setban_cmd))
    app.add_handler(CommandHandler("setremote", setremote_cmd))
    app.add_handler(CommandHandler("setlimit", setlimit_cmd))
    app.add_handler(CommandHandler("shiprules", shiprules_cmd))
    app.add_handler(CommandHandler("import", import_cmd))
    app.add_handler(CommandHandler("stock", stock_cmd))
    app.add_handler(CommandHandler("price", price_cmd))
    app.add_handler(CommandHandler("orders", orders_cmd))
    app.add_handler(CommandHandler("ship", ship_cmd))
    app.add_handler(CommandHandler("recharges", recharges_cmd))
    app.add_handler(CommandHandler("lowstock", lowstock_cmd))
    app.add_handler(CommandHandler("sync", sync_cmd))
    app.add_handler(CommandHandler("setstock", setstock_cmd))
    app.add_handler(CommandHandler("setqr", setqr_cmd))
    app.add_handler(CommandHandler("delqr", delqr_cmd))
    app.add_handler(CommandHandler("setordergroup", setordergroup_cmd))
    # 管理员发二维码图片配文「/setqr 仓库名」也能设置
    app.add_handler(MessageHandler(
        filters.PHOTO & filters.CaptionRegex(r"^/setqr(\s|@|$)"), setqr_cmd
    ))
    # 频道消息监听（需把机器人设为频道管理员），放在普通文本处理器之前
    app.add_handler(MessageHandler(filters.ChatType.CHANNEL, on_channel_post))

    conv = ConversationHandler(
        entry_points=[
            MessageHandler(filters.TEXT & ~filters.COMMAND & filters.ChatType.PRIVATE & filters.Regex(r"^💵 充值$"), recharge_start),
            MessageHandler(filters.TEXT & ~filters.COMMAND & filters.ChatType.PRIVATE & filters.Regex(r"^🛒 (立即|快捷)下单$"), order_start),
            CommandHandler("recharge", recharge_start, filters=filters.ChatType.PRIVATE),
            CommandHandler("order", order_start, filters=filters.ChatType.PRIVATE),
        ],
        states={
            RECHARGE_AMOUNT: [MessageHandler(filters.TEXT & ~filters.COMMAND & filters.ChatType.PRIVATE, recharge_amount)],
            RECHARGE_TXID: [MessageHandler((filters.TEXT | filters.PHOTO) & ~filters.COMMAND & filters.ChatType.PRIVATE, recharge_txid)],
            ORDER_PRODUCT: [CallbackQueryHandler(order_select, pattern=r"^ord_")],
            ORDER_QTY: [MessageHandler(filters.TEXT & ~filters.COMMAND & filters.ChatType.PRIVATE, order_qty)],
            ORDER_INFO: [MessageHandler(filters.TEXT & ~filters.COMMAND & filters.ChatType.PRIVATE, order_info)],
            ORDER_CONFIRM: [CallbackQueryHandler(order_confirm_cb, pattern=r"^ord_")],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
        per_user=True,
        per_chat=True,
    )
    app.add_handler(conv)
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND & filters.ChatType.PRIVATE, on_text))
    return app


async def post_init(application: Application):
    """启动后自检：下单群未绑定时提醒管理员。"""
    try:
        gid = get_order_group_id()
        if not gid:
            for aid in ADMIN_IDS:
                try:
                    await application.bot.send_message(
                        aid,
                        "⚠️ 机器人已启动，但还没有绑定下单群，客人订单不会发到群。\n"
                        "请把机器人拉进下单群，然后在群里发送 /setordergroup 完成绑定。",
                    )
                except Exception as exc:
                    logger.warning("启动提醒管理员失败: %s", exc)
        else:
            logger.info("下单群已绑定：%s", gid)
    except Exception as exc:
        logger.warning("启动自检失败: %s", exc)


def main():
    application = build_app()
    application.post_init = post_init
    logger.info("机器人已启动，正在轮询...")
    application.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
