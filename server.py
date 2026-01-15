# server.py (kopyala-yapıştır, kahoot import'unu kendi çalışan versiyonuna göre düzelt)
import asyncio
import random
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from kahoot import KahootClient   # ← senin çalışan import
import uvicorn

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # production'da kendi siteni yaz
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class BotRequest(BaseModel):
    pin: str
    count: int
    prefix: str

async def bot_gorevi(bot_id: int, pin: int, prefix: str):
    try:
        client = KahootClient()
        username = f"{prefix}{random.randint(1000,9999)}"
        await client.join_game(game_pin=pin, username=username)
        print(f"[{bot_id}] {username} katıldı!")

        @client.on("question_start")
        async def soru_basladi(_):
            secim = random.randint(0, 3)
            await client.send_answer(secim)

        await client.wait_for("finish", timeout=1800)
    except Exception as e:
        print(f"[{bot_id}] Hata: {e}")
    finally:
        await client.leave()

@app.post("/baslat")
async def baslat(req: BotRequest):
    try:
        pin_int = int(req.pin)
    except:
        raise HTTPException(400, "Geçersiz PIN")

    if not 1 <= req.count <= 50:
        raise HTTPException(400, "Bot sayısı 1-50 arası olmalı")

    asyncio.create_task(asyncio.gather(*[
        bot_gorevi(i, pin_int, req.prefix)
        for i in range(1, req.count + 1)
    ], return_exceptions=True))  # arka planda çalışsın

    return {"status": "ok", "message": f"{req.count} bot {req.pin} odasına yollanıyor..."}