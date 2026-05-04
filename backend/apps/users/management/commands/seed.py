"""
Seed data: python manage.py seed
Qayta ishlatish: python manage.py seed --clear
"""
from django.core.management.base import BaseCommand
from django.core.files.base import ContentFile
from django.utils import timezone
from datetime import timedelta
import random
import urllib.request
import os


TUMANLAR = [
    'Chilonzor', 'Yunusobod', 'Mirzo Ulugbek', 'Shayxontohur',
    'Uchtepa', 'Yakkasaroy', 'Olmazor', 'Sergeli', 'Bektemir', "Sirg'ali"
]

MANZILLAR = [
    "Ko'cha 15, 3-uy", 'Navruz 7-ko\'cha, 12-uy', "Bog'ishamol 22-uy",
    'Sebzor ko\'chasi 44', 'Mustakillik shoh ko\'chasi 8', 'Yunusobod 11-kvartal',
    'Mirzo Ulugbek 45-ko\'cha', 'Qorasaroy 3-tor ko\'cha', "Abay ko'chasi 7/1"
]

TAVSIFLAR = {
    'dori': [
        "Qon bosimiga dori kerak, dorixonadan olib kelsa bo'ladi.",
        'Diabetga qarshi insulin kerak, shifokor retsept berdi.',
        'Yurak dori tugab qoldi, zudlik bilan kerak.',
        'Artrit dori — Voltaren gel kerak.',
    ],
    'shifokor': [
        "Uy sharoitida shifokor ko'rigiga muhtojman, yurish qiyin.",
        'Bosimim tushib ketdi, shifokor kerak.',
        "Ko'zim og'riyapti, oftalmolog kerak.",
        "Tizim og'rig'i bor, traumatolog maslahati kerak.",
    ],
    'dokon': [
        "Non va sut kerak, o'zim chiqolmayman.",
        "Mahsulotlar ro'yxatini berishim mumkin, do'kondan olib kelsa bo'ladimi?",
        'Sabzavot va meva kerak, pul berib qo\'yaman.',
        "Uchta limon va o'rik kerak, shamollagan.",
    ],
    'suhbat': [
        "Yolg'izman, kimdir suhbatlashsa quvonardim.",
        "Bolalarim shaharda, kimdir kelib o'tirsa.",
        "Sog'liknim yomon emas, lekin yolg'izlik og'ir.",
        'Choy ustida suhbat qilishni xohlayman.',
    ],
    'boshqa': [
        'Kommunal to\'lovlarni to\'lashga yordam kerak.',
        'Rasmiy hujjat yozishga yordam kerak.',
        'Eshik qulfi buzildi, usta kerak.',
        "Uy supurishga yordam kerak, oyog'im og'riyapti.",
    ],
}

# randomuser.me dan yuklab olinadigan rasmlar
# Voluntyorlar — yosh odamlar
VOLUNTYOR_RASMLAR = [
    ('men',   10, 'jasur.jpg'),
    ('women', 11, 'dilnoza.jpg'),
    ('men',   20, 'bobur.jpg'),
    ('women', 21, 'malika.jpg'),
    ('men',   30, 'sardor.jpg'),
]

# Qariyalar — keksa odamlar
QARIYA_RASMLAR = [
    ('women', 75, 'hamida.jpg'),
    ('men',   76, 'tohir.jpg'),
    ('women', 77, 'nodira.jpg'),
    ('men',   78, 'bahodir.jpg'),
    ('women', 79, 'gulnora.jpg'),
]


def rasm_yukla(jinsi, raqam, fayl_nomi, stdout):
    """randomuser.me dan rasm yuklab, ImageKit ga joylaydi. URL qaytaradi."""
    from apps.users.imagekit import rasm_yuklash, imagekit_mavjudmi
    from django.conf import settings

    src_url = f'https://randomuser.me/api/portraits/{jinsi}/{raqam}.jpg'
    try:
        req = urllib.request.Request(src_url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=10) as r:
            content = r.read()

        if imagekit_mavjudmi():
            # ImageKit ga yuklash
            url = rasm_yuklash(content, folder='profiles')
            if url:
                stdout.write(f'    ✓ {fayl_nomi} → ImageKit')
                return url

        # Local saqlash (dev rejimi)
        papka = os.path.join(settings.MEDIA_ROOT, 'profiles')
        os.makedirs(papka, exist_ok=True)
        with open(os.path.join(papka, fayl_nomi), 'wb') as f:
            f.write(content)
        stdout.write(f'    ✓ {fayl_nomi} → local media')
        return f'/media/profiles/{fayl_nomi}'

    except Exception as e:
        stdout.write(f'    Rasm yuklanmadi ({fayl_nomi}): {e}')
        return None


class Command(BaseCommand):
    help = "Ma'lumotlar bazasiga test ma'lumotlarini qo'shadi"

    def add_arguments(self, parser):
        parser.add_argument('--clear', action='store_true', help="Avval ma'lumotlarni tozalash")

    def handle(self, *args, **options):
        from apps.users.models import User
        from apps.requests_app.models import Request
        from apps.ratings.models import Rating

        if options['clear']:
            Rating.objects.all().delete()
            Request.objects.all().delete()
            User.objects.filter(rol__in=['qariya', 'voluntyor']).delete()
            self.stdout.write(self.style.WARNING("Ma'lumotlar tozalandi."))

        # Agar allaqachon seed qilingan bo'lsa — o'tkazib yuborish
        if User.objects.filter(telefon='+998901234567').exists() and not options['clear']:
            self.stdout.write(self.style.WARNING("Ma'lumotlar allaqachon mavjud. O'tkazib yuborildi."))
            self.stdout.write("Qayta seed qilish uchun: python manage.py seed --clear")
            return

        self.stdout.write("Seed data yaratilmoqda...")

        # ── ADMIN ──────────────────────────────────────────────
        admin, created = User.objects.get_or_create(
            telefon='+998901234567',
            defaults={
                'ism': 'Super Admin',
                'rol': 'admin',
                'manzil': 'Toshkent, Chilonzor',
                'tuman': 'Chilonzor',
                'is_staff': True,
                'is_superuser': True,
            }
        )
        if created:
            admin.set_password('admin1234')
            admin.save()
        self.stdout.write(self.style.SUCCESS(f"  Admin: {admin.telefon} / admin1234"))

        # ── VOLUNTYORLAR ───────────────────────────────────────
        voluntyor_malumotlari = [
            {'ism': 'Jasur Toshmatov',  'telefon': '+998901111111', 'tuman': 'Chilonzor',
             'bio': "Tibbiyot talabasi, hafta oxiri bo'sh vaqtimni baxshida qilaman."},
            {'ism': 'Dilnoza Yusupova', 'telefon': '+998902222222', 'tuman': 'Yunusobod',
             'bio': 'Ijtimoiy ish mutaxassisi, keksalarga yordam berishni yaxshi ko\'raman.'},
            {'ism': 'Bobur Rahimov',    'telefon': '+998903333333', 'tuman': 'Mirzo Ulugbek',
             'bio': "Haydovchiman, dorixona va do'konga olib borishga yordam bera olaman."},
            {'ism': 'Malika Hasanova',  'telefon': '+998904444444', 'tuman': 'Uchtepa',
             'bio': "Hamshira bo'lib ishlyman, tibbiy maslahat bera olaman."},
            {'ism': 'Sardor Nazarov',   'telefon': '+998905555555', 'tuman': 'Shayxontohur',
             'bio': "Talabaman, erkin vaqtim ko'p, har qanday ishga yordam beraman."},
        ]

        self.stdout.write("  Voluntyor rasmlari yuklanmoqda...")
        voluntyorlar = []
        for idx, data in enumerate(voluntyor_malumotlari):
            tuman = data.pop('tuman')
            bio   = data.pop('bio')
            v, created = User.objects.get_or_create(
                telefon=data['telefon'],
                defaults={
                    **data,
                    'rol': 'voluntyor',
                    'tuman': tuman,
                    'bio': bio,
                    'manzil': random.choice(MANZILLAR),
                }
            )
            if created:
                v.set_password('parol1234')
                jinsi, raqam, fayl = VOLUNTYOR_RASMLAR[idx]
                url = rasm_yukla(jinsi, raqam, fayl, self.stdout)
                if url:
                    v.rasm = url
                v.save()
            voluntyorlar.append(v)

        self.stdout.write(self.style.SUCCESS(f"  {len(voluntyorlar)} ta voluntyor tayyor. Parol: parol1234"))

        # ── QARIYALAR ──────────────────────────────────────────
        qariya_malumotlari = [
            {'ism': 'Hamida Karimova',    'telefon': '+998906666666', 'tuman': 'Chilonzor',
             'bio': '68 yoshdaman, bolalarim yaqin emas, yordamga muhtojman.'},
            {'ism': 'Tohir Ergashev',     'telefon': '+998907777777', 'tuman': 'Yunusobod',
             'bio': "72 yosh, tizzam og'riydi, do'konga chiqa olmayman."},
            {'ism': 'Nodira Xolmatova',   'telefon': '+998908888888', 'tuman': 'Mirzo Ulugbek',
             'bio': '65 yoshdaman, yolg\'iz yashayman, ziyoratchilar kelib tursa yaxshi.'},
            {'ism': 'Bahodir Sotvoldiyev','telefon': '+998909999999', 'tuman': 'Uchtepa',
             'bio': "70 yosh, qon bosimim baland, dori olib kelishga muhtojman."},
            {'ism': 'Gulnora Mirzayeva',  'telefon': '+998900000001', 'tuman': 'Shayxontohur',
             'bio': '66 yoshdaman, ko\'zim yomon ko\'radi, hujjat yozishga yordam kerak.'},
        ]

        self.stdout.write("  Qariya rasmlari yuklanmoqda...")
        qariyalar = []
        for idx, data in enumerate(qariya_malumotlari):
            tuman = data.pop('tuman')
            bio   = data.pop('bio')
            q, created = User.objects.get_or_create(
                telefon=data['telefon'],
                defaults={
                    **data,
                    'rol': 'qariya',
                    'tuman': tuman,
                    'bio': bio,
                    'manzil': random.choice(MANZILLAR),
                }
            )
            if created:
                q.set_password('parol1234')
                jinsi, raqam, fayl = QARIYA_RASMLAR[idx]
                url = rasm_yukla(jinsi, raqam, fayl, self.stdout)
                if url:
                    q.rasm = url
                q.save()
            qariyalar.append(q)

        self.stdout.write(self.style.SUCCESS(f"  {len(qariyalar)} ta qariya tayyor. Parol: parol1234"))

        # ── SO'ROVLAR ──────────────────────────────────────────
        turlari = list(TAVSIFLAR.keys())
        sorovlar = []

        for i in range(10):
            q = random.choice(qariyalar)
            v = random.choice(voluntyorlar)
            t = random.choice(turlari)
            s = Request.objects.create(
                qariya=q, voluntyor=v, turi=t,
                tavsif=random.choice(TAVSIFLAR[t]),
                manzil=random.choice(MANZILLAR),
                tuman=random.choice(TUMANLAR),
                holati='bajarildi',
                created_at=timezone.now() - timedelta(days=random.randint(1, 30)),
            )
            sorovlar.append(s)

        for i in range(5):
            q = random.choice(qariyalar)
            v = random.choice(voluntyorlar)
            t = random.choice(turlari)
            Request.objects.create(
                qariya=q, voluntyor=v, turi=t,
                tavsif=random.choice(TAVSIFLAR[t]),
                manzil=random.choice(MANZILLAR),
                tuman=random.choice(TUMANLAR),
                holati='qabul_qilindi',
            )

        for i in range(15):
            q = random.choice(qariyalar)
            t = random.choice(turlari)
            Request.objects.create(
                qariya=q, turi=t,
                tavsif=random.choice(TAVSIFLAR[t]),
                manzil=random.choice(MANZILLAR),
                tuman=random.choice(TUMANLAR),
                holati='kutilmoqda',
            )

        self.stdout.write(self.style.SUCCESS("  30 ta so'rov yaratildi."))

        # ── BAHOLAR ────────────────────────────────────────────
        baho_soni = 0
        IZOHLAR = [
            "Juda yaxshi yordam berdi, rahmat!",
            "O'z vaqtida keldi, minnatdorman.",
            'Mehribon va sabr-toqatli edi.',
            'Ajoyib voluntyor!',
            'Qaytadan murojaat qilaman.',
            None,
        ]
        for sorov in sorovlar:
            if sorov.voluntyor:
                try:
                    Rating.objects.get_or_create(
                        sorov=sorov,
                        defaults={
                            'qariya': sorov.qariya,
                            'voluntyor': sorov.voluntyor,
                            'yulduz': random.randint(3, 5),
                            'izoh': random.choice(IZOHLAR),
                        }
                    )
                    baho_soni += 1
                except Exception:
                    pass

        self.stdout.write(self.style.SUCCESS(f"  {baho_soni} ta baho yaratildi."))

        self.stdout.write(self.style.SUCCESS("\n✅ Seed data muvaffaqiyatli yaratildi!"))
        self.stdout.write("\n📋 Test akkauntlar:")
        self.stdout.write("  Admin:     +998901234567 / admin1234")
        self.stdout.write("  Voluntyor: +998901111111 / parol1234  (Jasur Toshmatov)")
        self.stdout.write("  Qariya:    +998906666666 / parol1234  (Hamida Karimova)")
