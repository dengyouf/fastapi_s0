from fastapi import HTTPException, status

class CustomException(HTTPException):
    def __init__(self, detail: str, status_code: int = status.HTTP_400_BAD_REQUEST):
        super().__init__(status_code=status_code, detail=detail)

class NotFoundException(CustomException):
    def __init__(self, resource: str = "资源"):
        super().__init__(detail=f"{resource}不存在", status_code=status.HTTP_404_NOT_FOUND)

class AlreadyExistsException(CustomException):
    def __init__(self, resource: str = "资源"):
        super().__init__(detail=f"{resource}已存在", status_code=status.HTTP_400_BAD_REQUEST)

class UnauthorizedException(CustomException):
    def __init__(self, detail: str = "未授权访问"):
        super().__init__(detail=detail, status_code=status.HTTP_401_UNAUTHORIZED)

class ForbiddenException(CustomException):
    def __init__(self, detail: str = "禁止访问"):
        super().__init__(detail=detail, status_code=status.HTTP_403_FORBIDDEN)