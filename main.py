import asyncio
from datetime import date
import os

from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import (
    CallbackQuery,
    FSInputFile,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    Message,
    ReplyKeyboardMarkup,
)
load_dotenv()
TOKEN=os.getenv("BOT_TOKEN")

bot = Bot(token=TOKEN)
dp = Dispatcher()

# Aksiya tugash sanasi: (YIL, OY, KUN)
PROMO_END_DATE = date(2026, 12, 31)


def is_promo_active() -> bool:
    return date.today() <= PROMO_END_DATE


def get_promo_status() -> str:
    days_left = (PROMO_END_DATE - date.today()).days
    if days_left > 0:
        return (
            f"⏳ <b>Aksiya muddati:</b> {PROMO_END_DATE.strftime('%d.%m.%Y')} gacha "
            f"(<b>{days_left} kun</b> qoldi!)"
        )
    if days_left == 0:
        return f"🔥 <b>Aksiya bugun ({PROMO_END_DATE.strftime('%d.%m.%Y')}) tugaydi!</b>"
    return (
        f"⚠️ <b>Aksiya muddati ({PROMO_END_DATE.strftime('%d.%m.%Y')}) tugagan.</b> "
        f"Standart narxlar amal qilmoqda."
    )


# 1. Har bir yem va hayvon uchun ma'lumotlar, alohida rasm, retsept, solinish tartibi va aksiya
FEEDS = {
    "parranda": {
        "title": "🐔 Parranda yemi (tovuq, jo'ja, bedana)",
        "image": "https://encrypted-tbn3.gstatic.com/licensed-image?q=tbn:ANd9GcR7HqAAtBgBzBNWOpu2yb2AmR2WbS-Psl2Nat2UcTdu-M27TDen25wcjVy4IeR9Y52xJQsiBk8NSPRFiKw",
        "fallback_image": "images/parranda.jpg",
        "price_per_kg": 4500,
        "bag_25_price": 105000,
        "bag_50_price": 205000,
        "promo": "🎁 AKSIYA: 25 kg qopda 7 500 so'm, 50 kg qopda 20 000 so'm tejang!",
        "desc": (
            "Tuxum qo'yuvchi tovuqlar, jo'jalar va bedanalar uchun muvozanatlashtirilgan yem.\n"
            "• Vazifasi: o'sishni qo'llab-quvvatlash, tuxum sifati va qobig'ini mustahkamlash.\n"
            "• Berish tartibi: quruq yoki ozgina namlangan holda, doim toza suv bilan."
        ),
        "recipe": (
            "5.5 kg maydalangan makkajo'xori/bug'doy + 2.2 kg kungaboqar shroti + "
            "1.8 kg kepak + 0.3 kg premiks/bo'r + 0.2 kg ozuqa tuzi (10 kg namuna uchun)."
        ),
        "prep_order": (
            "1) Asosiy don/yem -> 2) Shrot/kepak -> 3) Premiks va mineral qo'shimcha "
            "(avval ozroq yemga aralashtirib, so'ng umumiy massaga) -> 4) Zarurat bo'lsa ozgina suv."
        ),
    },
    "qoramol": {
        "title": "🐄 Qoramol yemi (sigir, buzoq, bo'rdoqi)",
        "image": "https://encrypted-tbn2.gstatic.com/licensed-image?q=tbn:ANd9GcSlCTkVJn2e28DrB6ZXdnl1H2GKhQNvanhSVEvD1Z5ONYVUwYmBDJAznf-EjQClVVxLtJeiciCM0KkAxDw",
        "fallback_image": "images/qoramol.jpg",
        "price_per_kg": 3800,
        "bag_25_price": 90000,
        "bag_50_price": 175000,
        "promo": "🔥 CHEGIRMA: 25 kg qopda 5 000 so'm, 50 kg qopda 15 000 so'm foyda!",
        "desc": (
            "Sut yo'nalishidagi sigirlar, buzoqlar va bo'rdoqi mollari uchun ozuqaviy yem.\n"
            "• Vazifasi: sut unumdorligi va tirik vazn oshishini qo'llab-quvvatlash.\n"
            "• Berish tartibi: dag'al xashak/silos bilan birga me'yorida beriladi."
        ),
        "recipe": (
            "4 kg arpa/makkajo'xori yormasi + 3 kg kepak + 2.5 kg shrot/kunjara + "
            "0.5 kg tuz va mineral qo'shimcha (10 kg namuna uchun)."
        ),
        "prep_order": (
            "1) Maydalangan don/asosiy yem -> 2) Kepak va shrot/kunjut -> "
            "3) Tuz va mineral qo'shimcha -> 4) Berishdan oldin biroz suv bilan namlash."
        ),
    },
    "qoy_echki": {
        "title": "🐑 Qo'y va echki yemi",
        "image": "https://encrypted-tbn3.gstatic.com/licensed-image?q=tbn:ANd9GcQq-bxRnCVcAyQzXxsXdAuiDmdMEp87jJyBN7H0tI7zr6z1QPTGxxc_X9T9exCkTf-FvDenOaudx7CS0kA",
        "fallback_image": "images/qoy_echki.jpg",
        "price_per_kg": 3600,
        "bag_25_price": 85000,
        "bag_50_price": 165000,
        "promo": "💥 AKSIYA: 25 kg qopda 5 000 so'm, 50 kg qopda 15 000 so'm tejamkor narx!",
        "desc": (
            "Qo'ylar, echkilar va yosh qo'zi/uloqchalar uchun tabiiy ozuqa aralashmasi.\n"
            "• Vazifasi: hazmni yengillashtirish va suruvning umumiy quvvatini saqlash.\n"
            "• Berish tartibi: kichik porsiyalarda, ortiqcha namlamasdan."
        ),
        "recipe": (
            "4.5 kg arpa/suli yormasi + 3 kg kepak + 2 kg kunjara/shrot + "
            "0.5 kg tuz va bo'r (10 kg namuna uchun)."
        ),
        "prep_order": (
            "1) Don aralashmasi -> 2) Kepak/kunjut -> 3) Mineral qo'shimcha -> "
            "4) Juda oz miqdorda suv (changini bosish uchun)."
        ),
    },
    "quyon": {
        "title": "🐇 Quyon yemi",
        "image": "https://encrypted-tbn1.gstatic.com/licensed-image?q=tbn:ANd9GcSzhVIf1_waO6mhXQiJ5IkmXu4QUb0Vgi7E8XPoWOTwusa_-n7meTNU5yHilZXo3q4QSpD2QYztoQ7e2hI",
        "fallback_image": "images/quyon.jpg",
        "price_per_kg": 4700,
        "bag_25_price": 110000,
        "bag_50_price": 215000,
        "promo": "🎁 CHEGIRMA: 25 kg qopda 7 500 so'm, 50 kg qopda 20 000 so'm tejang!",
        "desc": (
            "Quyonlarning o'sishi va hazm tizimini barqaror ushlash uchun mos ozuqa.\n"
            "• Vazifasi: tez o'sish, silliq jun va sog'lom hazmni qo'llab-quvvatlash.\n"
            "• Berish tartibi: beda/xashak va toza suv bilan birga me'yorida beriladi."
        ),
        "recipe": (
            "4 kg suli/arpa + 3 kg o't/beda uni yoki kepak + 2.5 kg kungaboqar shroti + "
            "0.5 kg tuz/mineral (10 kg namuna uchun)."
        ),
        "prep_order": (
            "1) Don va beda/kepak asosini soling -> 2) Shrot qo'shing -> "
            "3) Mineral qo'shimcha -> 4) Quyon yemini odatda quruq yoki juda yengil nam holda bering."
        ),
    },
    "baliq": {
        "title": "🐟 Baliq yemi",
        "image": "https://encrypted-tbn3.gstatic.com/licensed-image?q=tbn:ANd9GcT6hZrft09p8oCzMshK4im7jwv1FFjuVbwWHZeXTn3C7xKvMOyMjef3qXXiP1SYLbFwVQ2cUebCofe6qIc",
        "fallback_image": "images/baliq.jpg",
        "price_per_kg": 6500,
        "bag_25_price": 155000,
        "bag_50_price": 300000,
        "promo": "🔥 MAXSUS TAKLIF: 25 kg qopda 7 500 so'm, 50 kg qopda 25 000 so'm tejang!",
        "desc": (
            "Hovuz va yopiq tizim baliqlari uchun oqsilga boy ozuqa aralashmasi.\n"
            "• Vazifasi: baliqlarning o'sishi va ozuqani yaxshi o'zlashtirishiga ko'maklashish.\n"
            "• Berish tartibi: suv harorati va baliq hajmiga qarab kunlik me'yorda sochiladi."
        ),
        "recipe": (
            "4 kg don uni/makkajo'xori + 3 kg soya/kungaboqar shroti + "
            "2 kg baliq/go'sht-suyak uni + 1 kg kepak/bog'lovchi (10 kg namuna uchun)."
        ),
        "prep_order": (
            "1) Mayda don/un bazasi -> 2) Shrot va oqsil uni -> "
            "3) Bog'lovchi/mineral qo'shimcha -> 4) Granula yoki nam xamir/sharcha shaklida tayyorlash."
        ),
    },
    "ot": {
        "title": "🐎 Ot va ish hayvonlari yemi",
        "image": "https://encrypted-tbn3.gstatic.com/licensed-image?q=tbn:ANd9GcTcHz9kmy4lWzX0sdBpFWEp0MA46aHiC_T8U8TKqqUpYQpiURneridTCcPUKryadcZhLZxb9-4jhsuO98U",
        "fallback_image": "images/ot.jpg",
        "price_per_kg": 4400,
        "bag_25_price": 102000,
        "bag_50_price": 198000,
        "promo": "💥 AKSIYA: 25 kg qopda 8 000 so'm, 50 kg qopda 22 000 so'm tejang!",
        "desc": (
            "Otlar va ish hayvonlarining chidamliligi hamda energiyasini saqlash uchun yem.\n"
            "• Vazifasi: ish qobiliyati, mushak kuchi va umumiy holatni qo'llab-quvvatlash.\n"
            "• Berish tartibi: pichan/xashak bilan birga, og'ir yuklamadan oldin ortiqcha to'ydirmasdan."
        ),
        "recipe": (
            "5 kg suli/arpa + 2.5 kg kepak + 2 kg shrot/kunjara + "
            "0.5 kg tuz va mineral qo'shimcha (10 kg namuna uchun)."
        ),
        "prep_order": (
            "1) Suli/arpa asosini soling -> 2) Kepak va shrot qo'shing -> "
            "3) Tuz/mineral -> 4) Zaruratga qarab ozgina namlab yoki quruq holda bering."
        ),
    },
    "tayyor_yem": {
        "title": "🌾 Tayyor aralash yem",
        "image": "https://encrypted-tbn3.gstatic.com/licensed-image?q=tbn:ANd9GcTcHz9kmy4lWzX0sdBpFWEp0MA46aHiC_T8U8TKqqUpYQpiURneridTCcPUKryadcZhLZxb9-4jhsuO98U",
        "fallback_image": "images/tayyor_yem.jpg",
        "price_per_kg": 4200,
        "bag_25_price": 98000,
        "bag_50_price": 190000,
        "promo": "🎁 VAQTNI TEJANG + CHEGIRMA: 25 kg qopda 7 000 so'm, 50 kg qopda 20 000 so'm foyda!",
        "desc": (
            "Oldindan tayyorlangan va muvozanatlashtirilgan tayyor yem.\n"
            "• Vazifasi: vaqtni tejash va bir xil tarkibdagi ozuqa berish.\n"
            "• Berish tartibi: to'g'ridan-to'g'ri ozuqa idishiga solib yoki ozgina namlab."
        ),
        "recipe": (
            "5 kg don aralashmasi + 2.5 kg kepak + 2 kg shrot + "
            "0.5 kg vitamin-mineral qo'shimcha (10 kg namuna uchun)."
        ),
        "prep_order": (
            "1) Tayyor yem asosini soling -> 2) Xohishga ko'ra qo'shimcha don/kepak qo'shing -> "
            "3) Oxirida ozgina suv purkab aralashtiring."
        ),
    },
    "don_aralashma": {
        "title": "🌽 Don aralashmasi (makkajo'xori, arpa, bug'doy)",
        "image": "https://encrypted-tbn2.gstatic.com/licensed-image?q=tbn:ANd9GcSlCTkVJn2e28DrB6ZXdnl1H2GKhQNvanhSVEvD1Z5ONYVUwYmBDJAznf-EjQClVVxLtJeiciCM0KkAxDw",
        "fallback_image": "images/don_aralashma.jpg",
        "price_per_kg": 3500,
        "bag_25_price": 82000,
        "bag_50_price": 160000,
        "promo": "🔥 ULGURJI QOP NARXI: 25 kg qopda 5 500 so'm, 50 kg qopda 15 000 so'm tejang!",
        "desc": (
            "Turli chorva va parrandalar uchun energiya manbai bo'lgan maydalangan don aralashmasi.\n"
            "• Vazifasi: ratsionning asosiy energiya qismini ta'minlash.\n"
            "• Berish tartibi: mustaqil yoki kepak/shrot bilan aralashtirib beriladi."
        ),
        "recipe": (
            "4 kg makkajo'xori + 3.5 kg arpa + 2.5 kg bug'doy/suli "
            "(yirikligi hayvon turiga qarab maydalanadi, 10 kg namuna uchun)."
        ),
        "prep_order": (
            "1) Turli donlarni nisbat bo'yicha yig'ing -> 2) Kerakli maydalikda torting/yoring -> "
            "3) Bir xil aralashguncha aralashtiring -> 4) Keyin shrot/qo'shimcha soling."
        ),
    },
    "shrot_kepak": {
        "title": "🥜 Shrot, kunjara va kepak aralashmasi",
        "image": "https://encrypted-tbn3.gstatic.com/licensed-image?q=tbn:ANd9GcTcHz9kmy4lWzX0sdBpFWEp0MA46aHiC_T8U8TKqqUpYQpiURneridTCcPUKryadcZhLZxb9-4jhsuO98U",
        "fallback_image": "images/shrot_kepak.jpg",
        "price_per_kg": 3900,
        "bag_25_price": 92000,
        "bag_50_price": 178000,
        "promo": "💥 OQSILGA BOY CHEGIRMA: 25 kg qopda 5 500 so'm, 50 kg qopda 17 000 so'm tejang!",
        "desc": (
            "Asosiy don yemini oqsil va kletchatka bilan boyitish uchun qo'shimcha aralashma.\n"
            "• Vazifasi: oqsil ulushini oshirish va aralashmani to'yimli qilish.\n"
            "• Berish tartibi: asosiy don yemiga qo'shib aralashtiriladi."
        ),
        "recipe": (
            "5 kg kepak + 3 kg kungaboqar/paxta shroti + 2 kg kunjut kunjara "
            "(10 kg namuna uchun)."
        ),
        "prep_order": (
            "1) Kepakni soling -> 2) Shrot va kunjarani qo'shing -> "
            "3) Yaxshilab quruq aralashtirib, don yemiga qo'shing."
        ),
    },
}


def get_bag_price(feed: dict, kg: int) -> int:
    if is_promo_active():
        if kg == 25 and "bag_25_price" in feed:
            return feed["bag_25_price"]
        if kg == 50 and "bag_50_price" in feed:
            return feed["bag_50_price"]
    return feed["price_per_kg"] * kg


PREPARATION_TEXT = (
    "🎁 <b>Aksiya + Solinish tartibi (1-2-3-4):</b>\n"
    "<i>To'g'ri tartibda tayyorlangan yem ozuqani isrof qilmaydi va unumdorlikni oshiradi!</i>\n\n"
    "<b>1. Birinchi:</b> Asosiy don yoki tayyor yem solinadi (asosiy hajm).\n"
    "<b>2. Ikkinchi:</b> Kepak, shrot yoki kunjut qo'shilib aralashtiriladi.\n"
    "<b>3. Uchinchi:</b> Premiks, tuz va mineral qo'shimchalar — avval kichik idishda ozgina "
    "yem bilan aralashtirilib, keyin umumiy massaga solinadi.\n"
    "<b>4. To'rtinchi:</b> Agar namlash/ivitish kerak bo'lsa, oxirida oz-ozdan suv qo'shiladi."
)

MEASUREMENTS_TEXT = (
    "🔥 <b>Chegirma va Kg / Qop hisobi:</b>\n"
    "<i>Aksiya davomida qopda olgan xaridor tejamkor narxga ega bo'ladi; muddati tugagach standart narx hisoblanadi.</i>\n\n"
    "• <b>Kilogramm (kg):</b> 1 kg, 5 kg, 10 kg va kerakli vaznda\n"
    "• <b>Qop:</b> 25 kg va 50 kg qoplarda\n"
    "• <b>Boshqa o'lchovlar:</b> litr (L) / chelak / porsiya ko'rinishida"
)

# 2. Asosiy menyu tugmalari
button1 = KeyboardButton(text="🔥 Aksiya va yemlar")
button2 = KeyboardButton(text="🥣 Unumdor retsept va aksiya")
button3 = KeyboardButton(text="💸 Qop chegirmasi va hisob")
button4 = KeyboardButton(text="🚚 Tez yetkazish va aloqa")

main_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [button1, button2],
        [button3, button4],
    ],
    resize_keyboard=True,
)

# 3. Ichki menyu tugmalari
sub_btn_parranda = KeyboardButton(text="🐔 Parranda (chegirma)")
sub_btn_qoramol = KeyboardButton(text="🐄 Qoramol (aksiya)")
sub_btn_qoy = KeyboardButton(text="🐑 Qo'y va echki")
sub_btn_quyon = KeyboardButton(text="🐇 Quyon yemi")
sub_btn_baliq = KeyboardButton(text="🐟 Baliq yemi")
sub_btn_ot = KeyboardButton(text="🐎 Ot va ish hayvonlari")
sub_btn_tayyor = KeyboardButton(text="🌾 Tayyor yem (tejamkor)")
sub_btn_xomashyo = KeyboardButton(text="🌽 Don, shrot va kepak")
sub_btn_back = KeyboardButton(text="⬅️ Asosiy menyuga qaytish")

feeds_sub_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [sub_btn_parranda, sub_btn_qoramol],
        [sub_btn_qoy, sub_btn_quyon],
        [sub_btn_baliq, sub_btn_ot],
        [sub_btn_tayyor, sub_btn_xomashyo],
        [sub_btn_back],
    ],
    resize_keyboard=True,
)

kg_sub_btn1 = KeyboardButton(text="📦 Qop va kg o'lchov")
kg_sub_btn2 = KeyboardButton(text="⚖️ 5 kg / 10 kg hisobi")
kg_sub_btn3 = KeyboardButton(text="🎁 25 kg / 50 kg chegirma")
kg_sub_back = KeyboardButton(text="⬅️ Asosiy menyuga qaytish")

kg_sub_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [kg_sub_btn1, kg_sub_btn2],
        [kg_sub_btn3, kg_sub_back],
    ],
    resize_keyboard=True,
)

prep_sub_btn1 = KeyboardButton(text="📋 Solinish tartibi (1-2-3-4)")
prep_sub_btn2 = KeyboardButton(text="💧 Namlash va berish qoidasi")
prep_sub_back = KeyboardButton(text="⬅️ Asosiy menyuga qaytish")

prep_sub_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [prep_sub_btn1, prep_sub_btn2],
        [prep_sub_back],
    ],
    resize_keyboard=True,
)


def unit_inline_kb(feed_key: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="⚖️ 5 kg hisobi", callback_data=f"price:{feed_key}:5kg"),
                InlineKeyboardButton(text="⚖️ 10 kg hisobi", callback_data=f"price:{feed_key}:10kg"),
            ],
            [
                InlineKeyboardButton(text="📦 25 kg qop", callback_data=f"price:{feed_key}:25bag"),
                InlineKeyboardButton(text="🛍 50 kg qop", callback_data=f"price:{feed_key}:50bag"),
            ],
            [
                InlineKeyboardButton(text="🥣 Solinish tartibini ko'rish", callback_data=f"order:{feed_key}"),
            ],
        ]
    )


async def send_photo_safe(
    message: Message,
    image_url: str | None,
    fallback_path: str | None,
    caption: str,
    reply_markup=None,
):
    if image_url:
        try:
            await message.answer_photo(
                photo=image_url,
                caption=caption,
                parse_mode="HTML",
                reply_markup=reply_markup,
            )
            return
        except Exception:
            pass

    if fallback_path and os.path.exists(fallback_path):
        await message.answer_photo(
            photo=FSInputFile(fallback_path),
            caption=caption,
            parse_mode="HTML",
            reply_markup=reply_markup,
        )
        return

    await message.answer(
        text=caption,
        parse_mode="HTML",
        reply_markup=reply_markup,
    )


async def send_feed_card(message: Message, feed_key: str):
    feed = FEEDS[feed_key]
    bag_25 = get_bag_price(feed, 25)
    bag_50 = get_bag_price(feed, 50)
    promo_line = f"<b>{feed['promo']}</b>\n" if is_promo_active() else ""

    caption = (
        f"<b>{feed['title']}</b>\n"
        f"{promo_line}"
        f"{get_promo_status()}\n\n"
        f"{feed['desc']}\n\n"
        f"📜 <b>Namuna retsept:</b>\n{feed['recipe']}\n\n"
        f"⚖️ 1 kg: <b>{feed['price_per_kg']:,} so'm</b>\n"
        f"📦 25 kg qop: <b>{bag_25:,} so'm</b>\n"
        f"🛍 50 kg qop: <b>{bag_50:,} so'm</b>\n\n"
        f"🥣 <b>Tayyorlashda solinish tartibi:</b>\n{feed['prep_order']}"
    )
    await send_photo_safe(
        message=message,
        image_url=feed.get("image"),
        fallback_path=feed.get("fallback_image"),
        caption=caption,
        reply_markup=unit_inline_kb(feed_key),
    )


# 4. Start va Help komandalari
@dp.message(Command("start"))
async def start(message: Message):
    await message.answer(
        "Assalomu alaykum! Aksiya va chegirmali yem botiga xush kelibsiz! 🌾\n"
        "Kerakli bo'limni tanlang:",
        reply_markup=main_keyboard,
    )


@dp.message(Command("help"))
async def help_command(message: Message):
    await message.answer(
        "Yem turlari, solinish tartibi va kg/qop narxlarini ko'rish uchun pastdagi tugmalardan foydalaning.",
        reply_markup=main_keyboard,
    )


# 5. Asosiy menyu tugmalari
@dp.message(F.text == "🔥 Aksiya va yemlar")
async def feed_types_menu(message: Message):
    await message.answer(
        "🔥 Aksiya va chegirmadagi yem turini tanlang:",
        reply_markup=feeds_sub_keyboard,
    )


@dp.message(F.text == "🥣 Unumdor retsept va aksiya")
async def prep_menu(message: Message):
    await send_photo_safe(
        message=message,
        image_url="https://encrypted-tbn2.gstatic.com/licensed-image?q=tbn:ANd9GcSlCTkVJn2e28DrB6ZXdnl1H2GKhQNvanhSVEvD1Z5ONYVUwYmBDJAznf-EjQClVVxLtJeiciCM0KkAxDw",
        fallback_path="images/tayyorlash.jpg",
        caption=PREPARATION_TEXT,
        reply_markup=prep_sub_keyboard,
    )


@dp.message(F.text == "💸 Qop chegirmasi va hisob")
async def kg_price_menu(message: Message):
    await send_photo_safe(
        message=message,
        image_url="https://encrypted-tbn3.gstatic.com/licensed-image?q=tbn:ANd9GcTcHz9kmy4lWzX0sdBpFWEp0MA46aHiC_T8U8TKqqUpYQpiURneridTCcPUKryadcZhLZxb9-4jhsuO98U",
        fallback_path="images/olchov.jpg",
        caption=MEASUREMENTS_TEXT,
        reply_markup=kg_sub_keyboard,
    )


@dp.message(F.text == "🚚 Tez yetkazish va aloqa")
async def delivery_contact(message: Message):
    await message.answer(
        "🚚 <b>Tez yetkazish va aloqa</b>\n"
        "🎁 Aksiya va buyurtma bo'yicha hoziroq bog'laning:\n"
        "Tel: 88 713 06 36",
        parse_mode="HTML",
        reply_markup=main_keyboard,
    )


# 6. Ichki menyu tugmalari
@dp.message(F.text == "🐔 Parranda (chegirma)")
async def sub_parranda(message: Message):
    await send_feed_card(message, "parranda")


@dp.message(F.text == "🐄 Qoramol (aksiya)")
async def sub_qoramol(message: Message):
    await send_feed_card(message, "qoramol")


@dp.message(F.text == "🐑 Qo'y va echki")
async def sub_qoy_echki(message: Message):
    await send_feed_card(message, "qoy_echki")


@dp.message(F.text == "🐇 Quyon yemi")
async def sub_quyon(message: Message):
    await send_feed_card(message, "quyon")


@dp.message(F.text == "🐟 Baliq yemi")
async def sub_baliq(message: Message):
    await send_feed_card(message, "baliq")


@dp.message(F.text == "🐎 Ot va ish hayvonlari")
async def sub_ot(message: Message):
    await send_feed_card(message, "ot")


@dp.message(F.text == "🌾 Tayyor yem (tejamkor)")
async def sub_tayyor_yemlar(message: Message):
    await send_feed_card(message, "tayyor_yem")


@dp.message(F.text == "🌽 Don, shrot va kepak")
async def sub_xomashyo(message: Message):
    await send_feed_card(message, "don_aralashma")
    await send_feed_card(message, "shrot_kepak")


@dp.message(F.text == "📋 Solinish tartibi (1-2-3-4)")
async def sub_prep_order(message: Message):
    await message.answer(PREPARATION_TEXT, parse_mode="HTML", reply_markup=prep_sub_keyboard)


@dp.message(F.text == "💧 Namlash va berish qoidasi")
async def sub_wetting_rule(message: Message):
    await message.answer(
        "💧 <b>Namlash va berish qoidasi:</b>\n"
        "Quruq aralashma tayyorlangach, oxirida oz-ozdan suv sepib aralashtiring. "
        "Yem ezilib xamirga aylanib ketmasligi, balki donador/mayin holatda bo'lishi kerak.",
        parse_mode="HTML",
        reply_markup=prep_sub_keyboard,
    )


@dp.message(F.text.in_({"📦 Qop va kg o'lchov", "⚖️ 5 kg / 10 kg hisobi", "🎁 25 kg / 50 kg chegirma"}))
async def sub_kg_details(message: Message):
    lines = ["📊 <b>Yemlar bo'yicha kg, qop va narxlar:</b>\n"]
    for item in FEEDS.values():
        bag_25 = get_bag_price(item, 25)
        bag_50 = get_bag_price(item, 50)
        saved_25 = max(0, item["price_per_kg"] * 25 - bag_25)
        saved_50 = max(0, item["price_per_kg"] * 50 - bag_50)
        lines.append(
            f"• <b>{item['title']}</b>: "
            f"1 kg = {item['price_per_kg']:,} so'm | "
            f"25 kg = {bag_25:,} so'm (-{saved_25:,}) | "
            f"50 kg = {bag_50:,} so'm (-{saved_50:,})"
        )
    await message.answer("\n".join(lines), parse_mode="HTML", reply_markup=kg_sub_keyboard)


@dp.message(F.text == "⬅️ Asosiy menyuga qaytish")
async def back_to_main(message: Message):
    await message.answer("Asosiy menyu:", reply_markup=main_keyboard)


# 7. Inline tugmalar (narx hisobi, aksiya tejamkorligi va solinish tartibi)
@dp.callback_query(F.data.startswith("price:"))
async def cb_price(callback: CallbackQuery):
    _, feed_key, unit = callback.data.split(":", 2)
    feed = FEEDS.get(feed_key)
    if not feed:
        await callback.answer("Yem topilmadi", show_alert=True)
        return

    active = is_promo_active()
    promo_note = ""

    if unit == "5kg":
        label, total = "5 kg", feed["price_per_kg"] * 5
    elif unit == "10kg":
        label, total = "10 kg", feed["price_per_kg"] * 10
    elif unit == "25bag":
        label = "25 kg qop"
        total = get_bag_price(feed, 25)
        standard = feed["price_per_kg"] * 25
        if active and standard > total:
            promo_note = f"\n🎁 Chegirma bilan tejamkorlik: <b>{standard - total:,} so'm</b>"
        else:
            promo_note = "\nℹ️ Aksiya tugagani sabab standart narx hisoblandi."
    else:
        label = "50 kg qop"
        total = get_bag_price(feed, 50)
        standard = feed["price_per_kg"] * 50
        if active and standard > total:
            promo_note = f"\n🔥 Chegirma bilan tejamkorlik: <b>{standard - total:,} so'm</b>"
        else:
            promo_note = "\nℹ️ Aksiya tugagani sabab standart narx hisoblandi."

    await callback.message.answer(
        f"✅ <b>Hisob-kitob</b>\n"
        f"Yem: {feed['title']}\n"
        f"Miqdor: <b>{label}</b>\n"
        f"Summa: <b>{total:,} so'm</b>{promo_note}",
        parse_mode="HTML",
    )
    await callback.answer()


@dp.callback_query(F.data.startswith("order:"))
async def cb_prep_order(callback: CallbackQuery):
    _, feed_key = callback.data.split(":", 1)
    feed = FEEDS.get(feed_key)
    if not feed:
        await callback.answer("Ma'lumot topilmadi", show_alert=True)
        return

    await callback.message.answer(
        f"🥣 <b>{feed['title']} — solinish tartibi:</b>\n\n{feed['prep_order']}",
        parse_mode="HTML",
    )
    await callback.answer()


# 8. Noma'lum xabarlar
@dp.message()
async def unknown(message: Message):
    await message.answer(
        "Kechirasiz, bu xabarni tushunmadim. Menyudagi tugmalardan foydalaning.",
        reply_markup=main_keyboard,
    )


# 9. Botni ishga tushirish
async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())