from core.exceptions.base_exception import BaseApplicationException

class DocumentNotFoundException(BaseApplicationException):
    def __init__(self):
        super().__init__("Документ не найден")