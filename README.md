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

## Docker Compose

Docker Desktop yoki Docker Engine va Compose v2+ kerak. React fayllari assets ichida tayyor. Frontend o‘zgarsa avval npm ci va npm run build bajaring.

1. .env.example nusxasini .env deb saqlang. Mavjud .env faylini almashtirmang.
2. python -c "import secrets; print(secrets.token_urlsafe(60))" bilan kalit yarating va .env ichidagi DJANGO_SECRET_KEY ga yozing. Kalitni saqlang va GitHub’ga yuklamang.
3. docker compose up -d --build --wait
4. docker compose exec web python manage.py createsuperuser
5. http://127.0.0.1:8740/menu/ va http://127.0.0.1:8740/panel/ ni oching.
6. Test uchun docker compose exec web python manage.py test

Docker alohida bo‘sh bazadan boshlaydi. Mahalliy SQLite va rasmlar avtomatik ko‘chirilmaydi. db va media volumelarini zaxiralang. docker compose down ma’lumotlarni saqlaydi. -v qo‘shilsa ular o‘chadi.

### Telegram va HTTPS

Domen DNS yozuvini serverga yo‘naltiring. 80 va 443 portlar Caddy uchun ochiq va bo‘sh bo‘lsin. .env ichida quyidagi misoldagi domenni o‘zingiznikiga almashtiring.

    SITE=food.example.com
    HOSTS=food.example.com
    HTTP_BIND=0.0.0.0:80
    HTTPS_BIND=0.0.0.0:443
    HTTPS_ONLY=1
    MINI_APP_URL=https://food.example.com/menu/

TELEGRAM_OWNER_ID ga egasining raqamli Telegram ID sini, TELEGRAM_BOT_TOKEN ga BotFather tokenini kiriting. Tokenni hech kimga bermang. Bitta token uchun faqat bitta polling jarayoni ishlasin. BotFather menyu tugmasiga MINI_APP_URL ni qo‘ying.

    docker compose --profile telegram up -d --build --wait
    docker compose --profile telegram ps
    docker compose logs --tail=40 bot

Bot faqat telegram profili bilan yoqiladi. Buyurtmalar demo rejimida qoladi.

### Lokal himoya va zaxira

Caddy to‘g‘ridan-to‘g‘ri mijozga qaragan, DNS only holati uchun. Oldinda boshqa proksi bo‘lsa, mijoz IP manzilini faqat ishonchli proksidan qabul qilishni alohida sozlang. Har IP uchun 60 soniyada panel va Django loginiga jami 10, Telegram kirishiga 60, demo buyurtmaga 20 POST urinish mumkin. Limit oshsa HTTP 429 qaytadi.

backup har ishga tushganda va keyin har 24 soatda SQLite va media nusxasini backups volume ichida saqlaydi. Oxirgi 7 sana saqlanadi. docker compose logs backup orqali natijani tekshiring. Bu o‘sha diskdagi nusxa. Serverdan tashqarida ham himoyalangan nusxa saqlang. Tiklashdan oldin web, bot va backup xizmatlarini to‘xtating.
