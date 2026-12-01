# 💌 Digital Love Letter - Django Web Application

A full-stack, romantic digital love letter web application built with **Django 6**, vanilla JavaScript, CSS3, and HTML5.
Located at: `D:\bug\`

---

## ✨ Features

- **Tap-to-Reveal 3D Envelope**: Realistic envelope with a wax seal that flips open with 3D animation, sliding out the parchment love note.
- **Heartfelt Written Letter**: Literary tone with custom styling, salutation, paragraphs, closing, and handwritten signature.
- **Our Journey in Time Counter**: Live ticking countdown/timer calculating days, hours, minutes, seconds, sunrises, and heartbeats shared since your milestone date.
- **Keepsake Photo Gallery**: Vintage polaroid cards with washi tape details and click-to-enlarge lightbox modal. If a photo is missing, an artistic gradient placeholder card appears automatically.
- **Soundtrack & Audio Player**: Floating pill bar, full seekbar audio player, volume control, animated soundwaves, local file uploader, and built-in romantic acoustic chord synthesizer.
- **Video Player**: Responsive romantic video player with file uploader and custom URL support.
- **"Little Reasons Why I Love You" 3D Flip Cards**: 6 memory cards that flip 180° on tap to reveal sweet personal thoughts.
- **"Send You Love" Particle Burst**: Heart particle explosion with milestone messages and backend click synchronization.
- **Django Admin CMS (`/admin/`)**: Complete web dashboard to customize the letter, photos, reasons, and settings without touching code!

---

## 🚀 Quick Start (Running the Server)

### Option 1: Double-Click `run.bat`
Navigate to `D:\bug` and double-click `run.bat`.

### Option 2: Command Line / Terminal
```bash
cd D:\bug
python manage.py runserver
```

Open your browser to:
👉 **Website:** [http://127.0.0.1:8000/](http://127.0.0.1:8000/)  
👉 **Admin Dashboard:** [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/)

---

## 🔑 Admin Credentials

- **URL:** `http://127.0.0.1:8000/admin/`
- **Username:** `admin`
- **Password:** `adminpassword123`

*(You can change this password at any time via Django Admin or running `python manage.py changepassword admin`).*

---

## 📁 Project Structure

```
D:\bug\
├── manage.py                          # Django management script
├── db.sqlite3                         # SQLite database with initial seed data
├── requirements.txt                   # Dependencies (Django)
├── run.bat                            # 1-click Windows batch launcher
├── run.ps1                            # PowerShell launcher
├── README.md                          # Documentation
│
├── love_project/                      # Project configuration
│   ├── settings.py                    # Static, media, and app settings
│   ├── urls.py                        # Root URL router & media serving
│   ├── wsgi.py
│   └── asgi.py
│
├── letter/                            # Love Letter Application
│   ├── models.py                      # LoveLetterConfig, Photo, ReasonWhyILoveYou, HeartClickCount
│   ├── views.py                       # View controller & JSON serialization
│   ├── urls.py                        # Routes (/, /api/heart-click/, /api/upload-media/)
│   ├── admin.py                       # Django Admin configuration
│   ├── management/
│   │   └── commands/
│   │       └── seed_letter.py         # Management command to reset/seed sample data
│   ├── static/
│   │   └── letter/
│   │       ├── css/style.css          # Romantic design system, tokens, and animations
│   │       └── js/script.js           # Client interactions, audio, envelope, particles
│   └── templates/
│       └── letter/
│           └── index.html             # Django HTML template
│
└── media/                             # Uploaded media storage
    ├── audio/                         # User-uploaded audio songs
    ├── photos/                        # User-uploaded photos
    └── video/                         # User-uploaded videos
```

---

## 🛠️ Personalizing Your Letter

### Method A: Through Django Admin (No Coding Required)
1. Log into `http://127.0.0.1:8000/admin/`.
2. Click **Love Letter Configuration**:
   - Change your name and recipient's name.
   - Adjust your anniversary/start date (used for the live Days Together counter).
   - Edit the letter title, date, salutation, body paragraphs, and signature.
   - Upload your own song file or video.
3. Click **Photos**:
   - Add new photos, captions, and dates, or upload photo files.
4. Click **Reasons Why I Love You**:
   - Edit, add, or re-order your personal memory cards.

### Method B: Through Python Code / Settings
You can re-run the seed command at any time:
```bash
python manage.py seed_letter --reset
```
