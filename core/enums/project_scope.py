from enum import Enum

class ProjectScopeEnum(Enum):
    ALL = "all"
    MY = "my"
    OTHERS = "others"

    @property
    def label(self):
        return {
            ProjectScopeEnum.ALL: "Все",
            ProjectScopeEnum.MY: "Мои",
            ProjectScopeEnum.OTHERS: "Приглашенные"
        }[self]
