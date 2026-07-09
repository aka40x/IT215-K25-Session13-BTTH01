from datetime import datetime, timezone
from fastapi.responses import JSONResponse

ERROR_LABELS = {
    400: "Bad Request",
    404: "Not Found",
    409: "Conflict",
    422: "Unprocessable Entity",
    500: "Internal Server Error",
}


def build_envelope(status_code, message, data, path):
    return {
        "statusCode": status_code,
        "message": message,
        "error": ERROR_LABELS.get(status_code) if status_code >= 400 else None,
        "data": data,
        "path": path,
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }


def success_response(status_code, message, data, path):
    return JSONResponse(status_code=status_code, content=build_envelope(status_code, message, data, path))


def error_response(status_code, message, path):
    return JSONResponse(status_code=status_code, content=build_envelope(status_code, message, None, path))