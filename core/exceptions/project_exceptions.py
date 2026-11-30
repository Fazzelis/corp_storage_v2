from core.exceptions.base_exception import BaseApplicationException

class ProjectScopeNotFoundException(BaseApplicationException):
    def __init__(self):
        super().__init__("Неизвестный фильтр!")
