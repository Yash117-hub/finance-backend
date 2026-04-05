from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status


def custom_exception_handler(exc, context):
  
    response = exception_handler(exc, context)

    if response is not None:
        data = response.data
      
        if isinstance(data, dict):
            detail = data.get("detail", None)
            message = str(detail) if detail else "Validation failed."
        else:
            message = "An error occurred."

        response.data = {
            "success": False,
            "message": message,
            "errors": data if not isinstance(data, str) else {},
        }

    return response
