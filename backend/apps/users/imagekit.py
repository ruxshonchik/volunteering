from django.conf import settings
import uuid


def get_imagekit():
    from imagekitio import ImageKit
    return ImageKit(private_key=settings.IMAGEKIT_PRIVATE_KEY)


def imagekit_mavjudmi():
    return bool(settings.IMAGEKIT_PRIVATE_KEY and settings.IMAGEKIT_URL_ENDPOINT)


def rasm_yuklash(file, folder='profiles'):
    """
    Faylni ImageKit ga yuklaydi va to'liq URL qaytaradi.
    file — bytes yoki Django InMemoryUploadedFile
    """
    if not imagekit_mavjudmi():
        return None

    try:
        ik = get_imagekit()
        fayl_nomi = f"{uuid.uuid4().hex}.jpg"

        if hasattr(file, 'read'):
            content = file.read()
        else:
            content = file

        result = ik.files.upload(
            file=content,
            file_name=fayl_nomi,
            folder=f'/volunteeercare/{folder}/',
            use_unique_file_name=True,
        )
        # URL ni endpoint bilan birlashtirish
        endpoint = settings.IMAGEKIT_URL_ENDPOINT.rstrip('/')
        file_path = result.file_path.lstrip('/')
        return f"{endpoint}/{file_path}"

    except Exception as e:
        print(f"ImageKit yuklash xatosi: {e}")
        return None
