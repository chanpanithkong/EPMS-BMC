from fastapi import HTTPException, status


def api_error(
    status_code: int,
    code: str,
    message: str,
    details: dict | list | None = None,
) -> HTTPException:
    payload: dict = {"code": code, "message": message}
    if details is not None:
        payload["details"] = details
    return HTTPException(status_code=status_code, detail=payload)


def not_found(entity: str = "Record") -> HTTPException:
    return api_error(status.HTTP_404_NOT_FOUND, "ERR_NOT_FOUND", f"{entity} not found")


def conflict(code: str, message: str, details: dict | None = None) -> HTTPException:
    return api_error(status.HTTP_409_CONFLICT, code, message, details)


def bad_request(code: str, message: str, details: dict | None = None) -> HTTPException:
    return api_error(status.HTTP_400_BAD_REQUEST, code, message, details)


def forbidden(message: str = "Insufficient permissions for this action") -> HTTPException:
    return api_error(status.HTTP_403_FORBIDDEN, "ERR_FORBIDDEN", message)


def unauthorized(message: str = "Authentication required") -> HTTPException:
    return api_error(status.HTTP_401_UNAUTHORIZED, "ERR_UNAUTHORIZED", message)
