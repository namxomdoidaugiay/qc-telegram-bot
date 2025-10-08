from telegram import Bot
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
import pytz
import asyncio
import threading
import time
import os

# ====== CẤU HÌNH ======
BOT_TOKEN = os.getenv("BOT_TOKEN", "8252506602:AAH_h1wngrcudM9hD8aOe4PgWd1-5dXoJtA")
CHAT_ID = int(os.getenv("CHAT_ID", "-4921826019"))
TZ = pytz.timezone("Asia/Ho_Chi_Minh")

# ====== TẠO EVENT LOOP RIÊNG (CHẠY TRONG THREAD) ======
loop = asyncio.new_event_loop()

def _start_loop(loop):
    asyncio.set_event_loop(loop)
    loop.run_forever()

_loop_thread = threading.Thread(target=_start_loop, args=(loop,), daemon=True)
_loop_thread.start()

# ====== KHỞI TẠO BOT TRONG EVENT LOOP NÀY ======
async def _create_bot():
    return Bot(token=BOT_TOKEN)

bot = asyncio.run_coroutine_threadsafe(_create_bot(), loop).result(timeout=10)

# ====== HÀM GỬI TIN ======
def send_text(text):
    """Gửi tin nhắn đến nhóm Telegram"""
    coro = bot.send_message(chat_id=CHAT_ID, text=text, parse_mode="Markdown")
    return asyncio.run_coroutine_threadsafe(coro, loop)

# ====== HÀM NHẮC ======
def remind_cham_buucuc():
    send_text("📢 *Đến giờ chấm QC!*\n🕕 *Chấm Điểm Bưu cục* từ 18h đến 22h — vui lòng thực hiện chấm bài.")

def remind_cham_kienthuc():
    send_text("🧠 Nhắc nhở Chấm Bài Kiểm Tra Kiến Thức!\nThời gian chấm từ 10h đến 22h (Thứ 2 - 4 - 6).")


# ====== LỊCH NHẮC ======
scheduler = BackgroundScheduler(timezone=TZ)

# Chấm Điểm Bưu cục: mỗi ngày, 18h-22h, nhắc 1 tiếng
for hour in [18, 19, 20, 21, 22]:
    scheduler.add_job(remind_cham_buucuc, CronTrigger(hour=hour, minute=0, day_of_week='mon-sun'))

# Chấm Bài Kiểm tra kiến thức: Thứ 2-4-6, 10h-22h, nhắc 2 tiếng/lần
for hour in range(10, 23, 2):
    scheduler.add_job(remind_cham_kienthuc, CronTrigger(hour=hour, minute=0, day_of_week='mon,wed,fri'))

# ====== CHẠY BOT ======
if __name__ == "__main__":
    try:
        print("🤖 Bot nhắc nhở QC đang khởi động...")
        scheduler.start()

        # Gửi tin test khi khởi động
        send_text("✅ Bot đã khởi động thành công! Đây là tin nhắn test.")
        remind_cham_buucuc()
        remind_cham_kienthuc()

        print("✅ Bot đang chạy và chờ lịch gửi tin... (Nhấn Ctrl + C để dừng)")
        while True:
            time.sleep(1)

    except Exception as e:
        print("❌ Lỗi khi chạy bot:", e)

    finally:
        scheduler.shutdown()
        print("Bot đã dừng.")
