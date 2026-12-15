class  AppException(Exception):
    def __init__(self,message:str,status_code:int):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)
        
class ConflictError(AppException):
    def __init__(self, message: str):
        super().__init__(message, 409)
class AuthenticationError(AppException):
    def __init__(self, message: str="Invalid Email or Password"):
        super().__init__(message, 401)
class ForbiddenError(AppException):
    def __init__(self, message: str="Access Denied"):
        super().__init__(message, 403)
        
class NotFoundError(AppException):
    def __init__(self,message:str = "Resource not found"):
        super().__init__(message,404)