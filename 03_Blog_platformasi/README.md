# Blog platformasi

Maqola yozish, qoralama saqlash, izoh qoldirish va yoqtirish tizimi.

**Jonli sayt:** https://drf-blog-platformasi.onrender.com

| Sahifa | Manzil |
| --- | --- |
| Bosh sahifa (SSR) | https://drf-blog-platformasi.onrender.com/ |
| Brauzerda yig'iladigan sahifa (CSR) | https://drf-blog-platformasi.onrender.com/csr/ |
| Swagger hujjati | https://drf-blog-platformasi.onrender.com/api/docs/ |
| Redoc hujjati | https://drf-blog-platformasi.onrender.com/api/redoc/ |
| API | https://drf-blog-platformasi.onrender.com/api/ |

> Sayt bepul hostingda turibdi. 15 daqiqa hech kim kirmasa uxlaydi, keyingi birinchi ochilish 1 daqiqagacha cho'ziladi. Uxlab turgach, saytda kiritilgan yangi ma'lumotlar o'chib, namunaviy holat tiklanadi.

## Texnologiyalar

Python 3.13, Django 5.2, Django REST Framework, SimpleJWT, django-filter, drf-spectacular, SQLite (PostgreSQL ham mumkin).

## Kompyuterda ishga tushirish (Windows)

Python 3.12 yoki undan yangisi o'rnatilgan bo'lishi kerak. Loyiha papkasida terminal oching:

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python manage.py migrate
python manage.py seed
python manage.py createsuperuser
python manage.py runserver
```

So'ng brauzerda http://127.0.0.1:8000/ manzilini oching.

Testlarni ishga tushirish:

```
python manage.py test
```

## Namunaviy foydalanuvchilar

`seed` buyrug'i quyidagilarni yaratadi. Hammasining paroli: `Demo#2026`

| Foydalanuvchi | Rol |
| --- | --- |
| `muallif` | Muallif |
| `oquvchi` | O'quvchi |

## Ma'lumotlar bazasi

- Category: ruknlar (name)
- Post: maqola (author, category, title, body, cover, attachment, status, created_at)
- Comment: izoh (post, user, text, created_at)
- Like: yoqtirish (post, user)

## Loyiha qoidalari

- Qoralama (draft) maqolani faqat muallifning o'zi ko'radi.
- Maqola va izohni faqat egasi o'zgartiradi yoki o'chiradi.
- Maqola egasi o'z maqolasidagi begona izohni o'chira oladi, lekin o'zgartira olmaydi.
- Bir odam bir maqolani faqat bir marta yoqtiradi, qayta bosilsa yoqtirish bekor bo'ladi.

## API manzillari

| Metod | Manzil | Vazifasi | Kimga ruxsat |
| --- | --- | --- | --- |
| GET | /api/posts/ | Maqolalar ro'yxati (filtr, qidiruv, tartiblash) | Hamma |
| POST | /api/posts/ | Maqola yozish (rasm va fayl bilan) | Muallif |
| PATCH, DELETE | /api/posts/{id}/ | Maqolani o'zgartirish, o'chirish | Maqola egasi |
| POST | /api/posts/{id}/like/ | Yoqtirish yoki bekor qilish | Kirgan foydalanuvchi |
| GET | /api/posts/{id}/attachment/ | Biriktirilgan faylni yuklab olish | Hamma (qoralama: egasi) |
| GET | /api/comments/?post=1 | Maqola izohlari | Hamma |
| POST | /api/comments/ | Izoh qoldirish | Kirgan foydalanuvchi |
| PATCH, DELETE | /api/comments/{id}/ | Izohni o'zgartirish, o'chirish | Izoh egasi |

Hisob bilan ishlash:

| Metod | Manzil | Vazifasi |
| --- | --- | --- |
| POST | /api/auth/register/ | Ro'yxatdan o'tish |
| POST | /api/auth/login/ | Kirish, JWT olish (access, refresh) |
| POST | /api/auth/refresh/ | Access tokenni yangilash |
| POST | /api/auth/logout/ | Chiqish, refresh tokenni bekor qilish |
| POST | /api/auth/token/ | Oddiy Token olish |
| GET, PATCH | /api/auth/me/ | Mening profilim |
| POST | /api/auth/change-password/ | Parolni almashtirish |

Filtr, qidiruv va tartiblash namunalari: `?category=1, ?author=2, ?status=draft, ?created_after=2026-01-01, ?search=python, ?ordering=-likes_count`

Sahifalash: `?page=2&page_size=20`

### Swagger'da sinab ko'rish

1. `/api/docs/` sahifasini oching.
2. `POST /api/auth/login/` ga namunaviy foydalanuvchi nomi va parolini yuboring.
3. Javobdagi `access` qiymatidan nusxa oling.
4. Yuqoridagi **Authorize** tugmasini bosib, `jwtAuth` maydoniga qo'ying.
5. Endi himoyalangan manzillarni ham sinash mumkin.

## Qaysi mavzu qayerda ishlatilgan

| Mavzu | Fayl |
| --- | --- |
| SSR va CSR | `config/pages.py`, `templates/ssr.html`, `static/js/csr.js` |
| Ma'lumotlar bazasini loyihalash, sozlamalar | `blog/models.py`, `config/settings.py` |
| Model, View, Serializer, Router | `blog/models.py`, `views.py`, `serializers.py`, `urls.py` |
| Session, Token, JWT | `users/views.py`, `users/urls.py`, `config/settings.py` |
| Ruxsatlar | `blog/permissions.py` |
| Filtrlash, qidiruv, tartiblash | `blog/filters.py`, `blog/views.py` |
| Pagination va throttling | `config/pagination.py`, `config/settings.py` |
| Statik fayllar, yuklash va yuklab olish | `config/files.py`, `config/storage.py`, `static/` |
| Testlash va hujjatlashtirish | `blog/tests.py`, `users/tests.py`, `/api/docs/` |
| API xavfsizligi | `config/settings.py`, `config/validators.py`, `config/storage.py` |
| Deploy | `build.sh`, `render.yaml`, `requirements.txt` |

## GitHub'ga yuklash

GitHub'da bo'sh repozitoriy oching, keyin loyiha papkasida:

```
git init
git add .
git commit -m "Birinchi versiya"
git branch -M main
git remote add origin https://github.com/FOYDALANUVCHI/REPO.git
git push -u origin main
```

`.env` va `db.sqlite3` fayllari yuklanmaydi, ular `.gitignore` ichida yozilgan.

## Loyihani topshirish

O'qituvchiga ikkita havola yuboriladi:

1. GitHub repozitoriyingiz manzili.
2. Jonli sayt manzili: https://drf-blog-platformasi.onrender.com

## Mustaqil ish

Loyihani o'zingizniki qilish uchun quyidagilardan kamida bittasini qo'shing:

- Maqolalarga teglar (Tag, ManyToMany) qo'shish va ular bo'yicha filtrlash.
- Izohga javob yozish (parent maydoni) imkonini qo'shish.
- Maqolani saqlab qo'yish (Bookmark) va saqlanganlar ro'yxatini chiqarish.

> Jonli saytda faqat boshlang'ich versiya turadi. O'zingiz qo'shgan o'zgarishlar u yerda ko'rinmaydi. O'z versiyangizni chiqarish uchun render.com saytida New > Blueprint bo'limidan repozitoriyingizni tanlang, `render.yaml` fayli tayyor.
