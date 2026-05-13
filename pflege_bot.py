"""
بوت تليجرام - Ausbildung Altenpflege للمصريين
يشتغل بـ Gemini AI
"""

import logging
import google.generativeai as genai
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    CallbackQueryHandler, ContextTypes, filters
)

# ==============================
# 🔑 ضع مفاتيحك هنا
# ==============================
TELEGRAM_TOKEN = "8824567504:AAFPFs0Uu2D-IaAu4_uwcqIwkLRChAi9Ejk"
GEMINI_API_KEY = "AIzaSyA2TQn9Dsx48m9s33h0SJkdjpKUd773rMMا"
# ==============================

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-1.5-flash")

SYSTEM_PROMPT = """أنت خبير متخصص في مساعدة المصريين للحصول على Ausbildung رعاية مسنين (Altenpflege) في ألمانيا.
تعرف كل شيء عن: متطلبات القبول، أفضل الولايات، كيفية التقديم من مصر، تأشيرة Chancenkarte، تحسين السيرة الذاتية، ورسائل التحفيز.
ردودك بالعربية، عملية ومحددة وقصيرة. استخدم إيموجي لتوضيح النقاط."""

user_states = {}

async def ask_gemini(prompt: str, context_history: list = None) -> str:
    try:
        messages = []
        if context_history:
            for msg in context_history[-6:]:
                messages.append(msg)
        
        full_prompt = f"{SYSTEM_PROMPT}\n\nسؤال المستخدم: {prompt}"
        response = model.generate_content(full_prompt)
        return response.text
    except Exception as e:
        logger.error(f"Gemini error: {e}")
        return "❌ حدث خطأ، حاول مرة أخرى."

def main_keyboard():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🔍 فرص بالولاية", callback_data="search_state"),
            InlineKeyboardButton("📄 قيّم سي في", callback_data="eval_cv"),
        ],
        [
            InlineKeyboardButton("🎯 قيّم ملفي", callback_data="eval_profile"),
            InlineKeyboardButton("💡 نصائح القبول", callback_data="tips"),
        ],
        [
            InlineKeyboardButton("✉️ رسالة تحفيز", callback_data="motivation_letter"),
            InlineKeyboardButton("🛂 تأشيرة Chancenkarte", callback_data="visa_info"),
        ],
    ])

def states_keyboard():
    states = [
        ("Brandenburg 🥇", "state_Brandenburg"),
        ("Mecklenburg 🥈", "state_Mecklenburg"),
        ("Sachsen 🥉", "state_Sachsen"),
        ("Berlin", "state_Berlin"),
        ("NRW", "state_NRW"),
        ("Bayern", "state_Bayern"),
        ("Hamburg", "state_Hamburg"),
        ("Hessen", "state_Hessen"),
    ]
    keyboard = []
    for i in range(0, len(states), 2):
        row = [InlineKeyboardButton(states[i][0], callback_data=states[i][1])]
        if i + 1 < len(states):
            row.append(InlineKeyboardButton(states[i+1][0], callback_data=states[i+1][1]))
        keyboard.append(row)
    keyboard.append([InlineKeyboardButton("🔙 رجوع", callback_data="back_main")])
    return InlineKeyboardMarkup(keyboard)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    text = (
        f"أهلاً {user.first_name}! 👋\n\n"
        "أنا بوتك الذكي لمساعدتك في الحصول على\n"
        "**Ausbildung رعاية مسنين في ألمانيا** 🇩🇪\n\n"
        "اختار من القائمة أو اكتب سؤالك مباشرة:"
    )
    await update.message.reply_text(text, reply_markup=main_keyboard(), parse_mode="Markdown")

async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    uid = query.from_user.id

    if data == "back_main":
        await query.edit_message_text(
            "اختار من القائمة أو اكتب سؤالك:",
            reply_markup=main_keyboard()
        )

    elif data == "search_state":
        await query.edit_message_text(
            "اختار الولاية اللي عايز تبحث فيها:\n"
            "_(الأفضل للمبتدئين: Brandenburg, Mecklenburg, Sachsen)_",
            reply_markup=states_keyboard(),
            parse_mode="Markdown"
        )

    elif data.startswith("state_"):
        state = data.replace("state_", "").replace("_", "-")
        await query.edit_message_text(f"⏳ جاري تحليل فرص {state}...")
        
        prompt = f"""حلل فرص Ausbildung Altenpflege في ولاية {state} لمتقدم مصري مستوى B1 بدون خبرة.
        
أعطني:
1. 🏥 3 أنواع مؤسسات شائعة في {state} مع تقدير الراتب
2. 📊 نسبة القبول التقريبية لـ B1 من مصر
3. ✅ المتطلبات الأساسية
4. ⚡ أهم نصيحة للقبول في {state} تحديداً
5. 🔗 أفضل موقع للتقديم

اجعل الرد منظم وعملي."""

        response = await ask_gemini(prompt)
        await query.edit_message_text(
            f"**فرص Altenpflege في {state}** 🇩🇪\n\n{response}",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🔙 ولايات أخرى", callback_data="search_state")],
                [InlineKeyboardButton("🏠 القائمة الرئيسية", callback_data="back_main")]
            ]),
            parse_mode="Markdown"
        )

    elif data == "eval_cv":
        user_states[uid] = "waiting_cv"
        await query.edit_message_text(
            "📄 **تقييم السي في**\n\n"
            "ابعتلي محتوى سي فيك كـ **نص** هنا في الشات\n"
            "_(نسخ الكلام من الـ PDF وبعته هنا)_\n\n"
            "أو اكتب معلوماتك الأساسية:\n"
            "• الاسم والعمر\n"
            "• التعليم\n"
            "• الخبرات\n"
            "• اللغات\n"
            "• المهارات",
            parse_mode="Markdown"
        )

    elif data == "eval_profile":
        user_states[uid] = "waiting_profile"
        await query.edit_message_text(
            "🎯 **تقييم ملفك الشخصي**\n\n"
            "أجب على الأسئلة دي:\n\n"
            "1️⃣ مستوى الألمانية؟ (A2/B1/B2)\n"
            "2️⃣ عندك شهادة رسمية؟ (TELC/Goethe/لأ)\n"
            "3️⃣ التعليم؟ (ثانوية/دبلوم/بكالوريوس)\n"
            "4️⃣ خبرة رعاية؟ (نعم/لأ/تطوع)\n"
            "5️⃣ عمرك؟\n\n"
            "ابعتهم في رسالة واحدة:",
            parse_mode="Markdown"
        )

    elif data == "motivation_letter":
        user_states[uid] = "waiting_letter"
        await query.edit_message_text(
            "✉️ **رسالة تحفيز بالألماني**\n\n"
            "أعطني المعلومات دي وهكتبلك الرسالة:\n\n"
            "• اسمك\n"
            "• مستوى الألمانية\n"
            "• تعليمك\n"
            "• أي خبرة رعاية (حتى لو مش رسمية)\n"
            "• ليه اخترت رعاية المسنين\n"
            "• الولاية المستهدفة (اختياري)",
            parse_mode="Markdown"
        )

    elif data == "tips":
        response = await ask_gemini(
            "أعطني أهم 7 نصائح عملية ومحددة للمصريين للحصول على Ausbildung Altenpflege في ألمانيا بمستوى B1. "
            "رتبها من الأهم للأقل أهمية. كل نصيحة في سطر أو سطرين."
        )
        await query.edit_message_text(
            f"💡 **أهم نصائح القبول**\n\n{response}",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🏠 القائمة الرئيسية", callback_data="back_main")]
            ]),
            parse_mode="Markdown"
        )

    elif data == "visa_info":
        response = await ask_gemini(
            "اشرح تأشيرة Chancenkarte للمصريين بالتفصيل: "
            "المتطلبات، الأوراق، كيفية التقديم من مصر، المدة، التكلفة، وكيف تساعد في الحصول على Ausbildung."
        )
        await query.edit_message_text(
            f"🛂 **تأشيرة Chancenkarte**\n\n{response}",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("🏠 القائمة الرئيسية", callback_data="back_main")]
            ]),
            parse_mode="Markdown"
        )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    text = update.message.text
    state = user_states.get(uid)

    await context.bot.send_chat_action(update.effective_chat.id, "typing")

    if state == "waiting_cv":
        user_states.pop(uid, None)
        prompt = f"""قيّم السي في ده للتقديم على Ausbildung Altenpflege في ألمانيا:

{text}

أعطني تقييم شامل:
1. 📊 نقاط من 100 مع تفصيل (تنسيق، محتوى، لغة، خبرة)
2. ✅ نقاط القوة
3. ⚠️ نقاط الضعف
4. 🔴 الأشياء الناقصة المهمة
5. 📝 كيف تحسنه بالتفصيل
6. ⭐ أهم تعديل واحد يفعله الآن"""

    elif state == "waiting_profile":
        user_states.pop(uid, None)
        prompt = f"""قيّم ملف هذا المتقدم المصري لـ Ausbildung Altenpflege:

{text}

أعطني:
1. 📊 نسبة القبول الإجمالية مع سبب
2. 🏆 أفضل 3 ولايات مناسبة له مع نسبة قبول كل منها
3. ⚠️ أضعف نقطة في ملفه وكيف يحسنها
4. 📅 خطة عملية خلال 6 أشهر (شهر بشهر)
5. ⚡ أهم شيء يفعله الأسبوع القادم"""

    elif state == "waiting_letter":
        user_states.pop(uid, None)
        prompt = f"""اكتب Motivationsschreiben احترافية بالألماني لشخص مصري يتقدم على Ausbildung Altenpflege.

معلوماته:
{text}

المطلوب:
- رسالة كاملة بالألماني (200-300 كلمة)
- بالمعيار الألماني الرسمي
- تُبرز الدوافع وتعوض غياب الخبرة
- بعدها ترجمة عربية مختصرة للفقرات الرئيسية"""

    else:
        prompt = text

    response = await ask_gemini(prompt)
    
    await update.message.reply_text(
        response,
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🏠 القائمة الرئيسية", callback_data="back_main")]
        ]),
        parse_mode="Markdown"
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🤖 **أوامر البوت:**\n\n"
        "/start — القائمة الرئيسية\n"
        "/help — المساعدة\n\n"
        "أو اكتب أي سؤال مباشرة عن الأوسبيلدونج! 💬",
        parse_mode="Markdown"
    )

def main():
    app = Application.builder().token(TELEGRAM_TOKEN).build()
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CallbackQueryHandler(handle_callback))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    print("✅ البوت شغّال!")
    app.run_polling()

if __name__ == "__main__":
    main()
