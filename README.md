# AHSAN FAST FOOD
Django 5.2 + SQLite + React TSX. Lokal demo. Buyurtma faqat sinov jadvaliga yoziladi. To‘lov, haqiqiy yetkazish va botga xabar yuborish ulanmagan.

## Windows
ZIP faylini alohida papkaga chiqaring. Python 3.12 kerak. start.cmd ni oching. Birinchi ishga tushirishda internet kerak. Admin nomi va parolini o‘zingiz belgilang. Terminalda parol ko‘rinmaydi. Keyingi safar ham start.cmd orqali oching.
- http://127.0.0.1:8000/ — asosiy sahifa
- http://127.0.0.1:8000/menu/ — to‘g‘ridan-to‘g‘ri menyu
- http://127.0.0.1:8000/admin/ — boshqaruv

## Boshqa tizimlar
Python virtual muhitini faollashtiring va quyidagilarni bajaring.

    python -m pip install -r requirements.txt
    python manage.py migrate
    python manage.py createsuperuser
    python manage.py runserver

## Filiallar
Admin panelida Filiallar bo‘limiga kiring. Filial qo‘shing, nomini, manzilini va xarita ilovasidan olingan https havolani kiriting. Tepada yoki Pastda ni tanlang. Faol belgisini qo‘yib saqlang va saytni yangilang. Havola bo‘sh bo‘lsa faqat manzil ko‘rinadi. Filialni yashirish uchun Faol belgisini olib tashlang. Aniq manzil berilmagani uchun filiallar dastlab bo‘sh.

Taom narxlarini so‘mda kiriting. Taomga bitta narx kiriting. Chegirma ixtiyoriy (0–100%). Rasm raqami 0–8 yoki HTTPS rasm URL. Taom rasmlari namunaviy, ayrimlari takrorlanadi. Yetkazish hududida bepul xizmat uchun 0 va 0 kiriting. Sinov buyurtmalari holati alohida boshqariladi. Administratorlar uchun individual hisoblar oching va tegishli ruxsatlarni bering.

## Dasturchi uchun
Tayyor JS va CSS assets ichida. TSX yoki CSS o‘zgarsa Node 24 bilan npm ci va npm run build bajaring. Sinovlar uchun python manage.py test. Telefon, ish vaqti va brend frontend/main.tsx ichida. SQLite fayli db.sqlite3, zaxira nusxasini saqlang.

## Telegram
Ommaviy foydalanishdan oldin alohida HTTPS server kerak. DEBUG=0, DJANGO_SECRET_KEY va HOSTS (vergul bilan ajratilgan domenlar) belgilang. WSGI config.wsgi:application bilan xizmatni ishga tushiring, python manage.py collectstatic orqali statik fayllarni yig‘ing va /static/ orqali uzating. Django runserver faqat lokal sinovga mo‘ljallangan. Ochiq sinov API uchun so‘rovlar sonini serverda cheklang. /admin/ himoyasini saqlang. BotFather orqali /setmenubutton da https://sizning-domeningiz.uz/menu/ ni kiriting. Telegram parametrlarini aniqlash faqat sahifa tanlash uchun ishlatiladi, foydalanuvchi shaxsini tasdiqlamaydi. Bot tokenini frontendga kiritmang.
## Sodda boshqaruv paneli
http://127.0.0.1:8000/panel/ orqali admin hisobida kiring. Taom, filial va hududni qo‘shish, tahrirlash, yashirish va tasdiqlab o‘chirish mumkin. Sinov buyurtmalarini saytdagi savat yaratadi. Panelda ularning holatini o‘zgartiring. Xodimlarga staff va tegishli view, add, change, delete huquqlarini bering.
## Rasmlar
Taom qo‘shish yoki tahrirlash sahifasida Rasm tanlash tugmasini bosing. JPG, PNG va WebP, 10 MB va 20 megapikselgacha. Rasm WebP ko‘rinishida media/taomlar ichida saqlanadi. Almashtirilgan eski fayllar diskda qoladi. Bazani va media papkasini birga zaxiralang. Ommaviy serverda /media/ uchun alohida statik fayl xizmatini sozlang. ZIP ichida shaxsiy baza va yuklangan rasmlar yo‘q.
## Telegram bot demo
Alohida demo bot uchun serverda TELEGRAM_BOT_TOKEN va MINI_APP_URL (https://domen/menu/) muhit o‘zgaruvchilarini o‘rnating. Bot tokenini kodga yozmang. Webhook yoki boshqa polling jarayoni faol bo‘lmasin. python telegram_bot.py ishga tushirilsa, shaxsiy chatdagi /start va /menu uchun Mini App tugmasi chiqadi. Bot mijozning ismi va telefonini xabar qilib yubormaydi. Faqat test ma’lumotlarini kiriting. Djangoda migratsiyadan so‘ng barcha eski serverlarni qayta ishga tushiring.
## Telegram orqali boshqaruv
Bot va Django bir xil bazaga ulansin. Ikkalasida TELEGRAM_OWNER_ID (egasining raqamli Telegram IDsi) va TELEGRAM_BOT_TOKEN muhit sozlamasi bir xil bo‘lsin. MINI_APP_URL qiymati https://domen/menu/ bo‘ladi. ZIP ichiga owner.local, parol, baza va token kiritilmagan. Lokal nusxada owner.local fayliga faqat raqamli ID yozish ham mumkin. Ishga tushirishdan oldin python manage.py migrate. Alohida jarayonda python telegram_bot.py. DEBUG=0 va HTTPS ishlating.
Botdagi /start yoki /menu menyuni ochadi. /id o‘z raqamingizni ko‘rsatadi. Kalit shaxsiy chatda qabul qilinadi. Katta admin hali yo‘q bo‘lsa super admin bergan birinchi faol kalit katta adminlik beradi. Boshqa takliflar kichik admin uchun. Har bir taklif beruvchining oxirgi kalitigina 15 daqiqa davomida bir marta ishlaydi. Uni faqat kerakli odamga yuboring. Egasi Super admin paneli orqali huquqlarni bekor qiladi. Katta admin olib tashlansa keyingi yangi super admin taklifi yana katta admin uchun. Botdagi rollar Django superuser huquqini bermaydi. Botdan panel ochilganda Telegram imzosi tekshiriladi. Telegram roli bilan kirish seansi 1 soat. Huquqlar har so‘rovda qayta tekshiriladi. Setlar uchun Kombo yoki Setlar toifasidan foydalaning.
Katta admin “Adminlarni boshqarish” orqali kichik adminlarni tasdiqdan keyin chiqarishi mumkin. Super adminni chiqarish bloklangan. Dasturchining super admin huquqi, jumladan buyurtmalardagi aloqa ma’lumotlariga kirishi, restoran egasiga oldindan tushuntirilishi va kelishilishi kerak. Egalikni topshirish uchun TELEGRAM_OWNER_ID qiymatini almashtirib, bot va Django xizmatlarini qayta ishga tushiring. Yangi egaga tegishli adminlar ro‘yxati alohida yuritiladi.
