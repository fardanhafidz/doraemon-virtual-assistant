import os
import requests
from fastapi import FastAPI, Request, Form
from dotenv import load_dotenv
from openai import OpenAI
import db_utils

load_dotenv()

app = FastAPI()

# Inisialisasi Database
db_utils.init_db()

# Konfigurasi API Keys
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
FONNTE_TOKEN = os.getenv("FONNTE_TOKEN")

client = OpenAI(api_key=OPENAI_API_KEY)

# Konteks Awal / System Prompt (Karakter Doraemon / Asisten Pribadi Pintar)
SYSTEM_PROMPT = {
    "role": "system",
    "content": "Kamu adalah asisten pribadi pintar seperti Doraemon. Kamu sangat cerdas, ramah, dan bisa membantu apa saja, dari coding, pengetahuan umum, hingga mendengarkan curhat. Kamu memiliki memori untuk mengingat percakapan sebelumnya. Jawablah dengan bahasa Indonesia yang natural dan ramah."
}

def send_fonnte_message(target: str, message: str):
    """Fungsi untuk mengirim pesan kembali melalui Fonnte"""
    url = "https://api.fonnte.com/send"
    headers = {
        "Authorization": FONNTE_TOKEN
    }
    data = {
        "target": target,
        "message": message
    }
    try:
        response = requests.post(url, headers=headers, data=data)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"Error sending message via Fonnte: {e}")
        return None

@app.get("/")
def read_root():
    return {"status": "Doraemon Bot is running 24/7!"}

@app.post("/webhook")
async def fonnte_webhook(request: Request):
    """
    Webhook yang akan dipanggil oleh Fonnte setiap ada pesan WhatsApp yang masuk.
    Fonnte mengirim data menggunakan `x-www-form-urlencoded` atau `multipart/form-data`.
    """
    try:
        # Coba parse sebagai JSON terlebih dahulu (umumnya webhook Fonnte modern menggunakan JSON)
        try:
            data = await request.json()
            sender = data.get("sender")
            message = data.get("message")
        except Exception:
            # Jika bukan JSON, fallback ke request body form data manual
            body = await request.body()
            # Parse form data secara manual untuk menghindari dependensi python-multipart jika tidak dibutuhkan
            from urllib.parse import parse_qsl
            parsed_body = dict(parse_qsl(body.decode('utf-8')))
            sender = parsed_body.get("sender")
            message = parsed_body.get("message")
        
        # Abaikan jika sender atau message kosong
        if not sender or not message:
            return {"status": "ignored", "reason": "empty sender or message"}

        print(f"Pesan diterima dari {sender}: {message}")

        # Ambil riwayat percakapan dari database
        history = db_utils.get_history(sender)
        
        # Tambahkan pesan user saat ini ke riwayat
        history.append({"role": "user", "content": message})
        
        # Batasi riwayat agar tidak terlalu besar (misal 20 pesan terakhir saja)
        # Mengambil 20 pesan terakhir
        recent_history = history[-20:]

        # Siapkan payload untuk OpenAI
        messages_payload = [SYSTEM_PROMPT] + recent_history

        # Panggil OpenAI (GPT-3.5-turbo atau GPT-4)
        response = client.chat.completions.create(
            model="gpt-3.5-turbo", # Bisa diganti ke gpt-4 jika ingin lebih pintar
            messages=messages_payload,
            max_tokens=1000
        )
        
        bot_reply = response.choices[0].message.content

        # Simpan balasan bot ke riwayat
        history.append({"role": "assistant", "content": bot_reply})
        
        # Simpan kembali ke database (Update memori)
        db_utils.save_history(sender, history)

        # Kirim balasan ke WhatsApp via Fonnte
        send_fonnte_message(sender, bot_reply)

        return {"status": "success", "reply": bot_reply}

    except Exception as e:
        print(f"Error in webhook: {e}")
        return {"status": "error", "message": str(e)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
