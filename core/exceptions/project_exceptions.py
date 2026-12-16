from core.exceptions.base_exception import BaseApplicationException

class ProjectScopeNotFoundException(BaseApplicationException):
    def __init__(self):
        super().__init__("Неизвестный фильтр!")

class ProjectNotFoundException(BaseApplicationException):
    def __init__(self):
        super().__init__("Проект не найден")

class ProjectInviteAccessDeniedException(BaseApplicationException):
    def __init__(self):
        super().__init__("Недостаточно прав для отправки приглашения")
