from enum import Enum

class ProjectFilterEnum(Enum):
    ALL = "all"
    MY = "my"
    OTHERS = "others"

    @property
    def label(self):
        return {
            ProjectFilterEnum.ALL: "Все",
            ProjectFilterEnum.MY: "Мои",
            ProjectFilterEnum.OTHERS: "Приглашенные"
        }[self]
