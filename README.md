# LeoMultiIDManager 🚀

एक पावरफुल **Multi-Account Telegram Userbot & Admin Control Panel** सिस्टम, जो एक साथ कई Telegram String Sessions को मैनेज करने, केवल अनुमति प्राप्त ग्रुप्स (Allowed Groups) में ब्रॉडकास्ट करने और Voice Chat में जुड़ने की सुविधा देता है।

---

## ✨ मुख्य फीचर्स (Features)
- **Multiple String Session Login:** एक साथ अनलिमिटेड Telegram IDs (Pyrogram String Sessions) लॉगिन और मैनेज करें।
- **Multiple Telegram IDs Management:** Admin Panel से लाइव नई ID जोड़ें या पुरानी ID हटाएं।
- **Group Message Broadcast (केवल अनुमति वाले ग्रुप में):** केवल उन्हीं ग्रुप्स में मैसेज जाएगा जिन्हें `/allow` कमांड से अनुमति दी गई है।
- **Admin Control Panel:** Inline Buttons के साथ आसान डैशबोर्ड (`/panel`)।
- **Voice Chat Support:** सभी सक्रिय IDs को एक साथ किसी ग्रुप के Voice Chat में जॉइन (`/joinvc`) या लीव (`/leavevc`) कराएं।
- **Railway Deployment Ready:** `Procfile`, `runtime.txt`, और `.env.example` पहले से तैयार हैं।

---

## 📁 प्रोजेक्ट स्ट्रक्चर (Repository Structure)
```text
LeoMultiIDManager/
│
├── main.py
├── config.py
├── requirements.txt
├── Procfile
├── runtime.txt
├── .env.example
│
├── core/
│   ├── sessions.py
│   ├── accounts.py
│   └── broadcast.py
│
├── handlers/
│   ├── admin.py
│   └── messages.py
│
└── README.md
```

---

## 🛠 Admin Commands
| कमांड | विवरण |
| :--- | :--- |
| `/start` या `/panel` | Admin Control Panel खोलें |
| `/addsession <string>` | नया Pyrogram String Session जोड़ें |
| `/delsession <user_id>` | किसी सक्रिय Telegram ID को हटाएं |
| `/allow <chat_id> [Name]` | किसी ग्रुप को ब्रॉडकास्ट की अनुमति दें |
| `/disallow <chat_id>` | ग्रुप से ब्रॉडकास्ट की अनुमति हटाएं |
| `/broadcast` | किसी मैसेज को Reply करके सभी Allowed Groups में भेजें |
| `/joinvc <chat_id>` | सभी सक्रिय IDs को Voice Chat में जोड़ें |
| `/leavevc <chat_id>` | सभी सक्रिय IDs को Voice Chat से हटाएं |

---

## 🚀 Railway Deployment & GitHub Setup

1. इस पूरे फोल्डर की फाइलों को अपने GitHub रिपॉजिटरी (`LeoMultiIDManager`) में अपलोड करें।
2. [Railway](https://railway.app/) पर जाएं और **New Project → Deploy from GitHub Repo** चुनें।
3. **Variables** टैब में `.env.example` के अनुसार यह वेरिएबल्स डालें:
   - `API_ID` (my.telegram.org से)
   - `API_HASH` (my.telegram.org से)
   - `BOT_TOKEN` (@BotFather से)
   - `OWNER_ID` (आपकी अपनी Telegram User ID)
   - `MONGO_URI` (वैकल्पिक — परमानेंट स्टोरेज के लिए MongoDB Atlas URI)
   - `BROADCAST_DELAY` (डिफ़ॉल्ट `2.0` सेकंड)
4. *(Voice Chat के लिए)* Railway में `NIXPACKS_PKGS` वेरिएबल में `ffmpeg` जोड़ दें ताकि `py-tgcalls` बिना किसी एरर के चले।
