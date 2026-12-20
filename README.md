# unimind
AI-Powered Unstructured Note & Source Organizer

## Kurulum ve Calistirma (Windows / PowerShell)

Gerekenler: Python 3.10+, Node.js 20+ ve bir Gemini API anahtari.

### En kolay yol
`baslat.bat` dosyasina cift tiklayin: Python/Node kontrolu, `.env`, paket kurulumu ve iki sunucuyu baslatma islerini kendisi yapar. Elle kurmak isterseniz asagidaki adimlari izleyin.

### 1) API anahtari
Proje kokunde `.env.example` dosyasini `.env` olarak kopyalayin ve anahtarinizi yazin:

```powershell
copy .env.example .env
notepad .env
```

`.env` dosyasi `.gitignore` icinde, GitHub'a gonderilmez.

### 2) Backend (FastAPI) - 1. terminal

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
cd backend
uvicorn main:app --reload --port 8000
```

Kontrol: http://127.0.0.1:8000/health -> `{"status":"ok"}`, API dokumani: http://127.0.0.1:8000/docs

### 3) Frontend (React + Vite) - 2. terminal

```powershell
cd frontend
npm install
npm run dev
```

Tarayicida http://localhost:5173 adresini acin.

### Sik karsilasilan hatalar

| Ekranda gorunen | Sebep / Cozum |
|---|---|
| "Backend sunucusuna baglanilamadi" | Backend calismiyor. 2. adimi kontrol edin. |
| "AI servisi yuklenemedi" | `pip install -r backend\requirements.txt` calistirilmamis. |
| "GEMINI_API_KEY tanimli degil" | Kokte `.env` yok veya anahtar bos. |
| "Gemini analizi basarisiz: ..." | Anahtar gecersiz, kota dolmus ya da internet yok. Detay mesajda. |
