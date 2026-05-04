#!/usr/bin/env bash
set -o errexit

# 1. Kutubxonalarni o'rnatish
pip install -r requirements.txt

# 2. Static fayllarni yig'ish (whitenoise uchun)
python manage.py collectstatic --no-input

# 3. Bazani yangilash (migrate)
python manage.py migrate

# 4. Boshlang'ich ma'lumotlar — faqat admin yo'q bo'lsa ishlaydi
python manage.py seed
