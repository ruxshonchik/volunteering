from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)

    if response is not None:
        code = response.status_code
        data = response.data

        if isinstance(data, dict) and 'detail' in data:
            message = str(data['detail'])
        elif isinstance(data, list):
            message = data[0] if data else "Xatolik"
        else:
            message = str(data)

        response.data = {
            "success": False,
            "error": message,
            "code": code,
        }

    return response
