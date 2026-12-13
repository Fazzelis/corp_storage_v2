from configuration import settings, Config
from core.repositories.project_repository import ProjectRepository
from core.services.document_service import DocumentService
from core.services.project_service import ProjectService
from core.services.user_service import UserService
from core.utils.jwt_util import JwtCodec
from core.services.auth_service import AuthService
from core.repositories.user_repository import UserRepository
from database.database import get_db
from core.repositories.refresh_token_repository import RefreshTokenRepository
from core.repositories.recovery_code_repository import RecoveryCodeRepository
from core.repositories.recovery_ticket_repository import RecoveryTicketRepository
from core.repositories.document_repository import DocumentRepository

from fastapi import Depends


def get_settings() -> Config:
    return settings

def get_jwt_codec(settings=Depends(get_settings)) -> JwtCodec:
    return JwtCodec(settings)


def get_auth_service(db_session=Depends(get_db)) -> AuthService:
    return AuthService(
        user_repo=UserRepository(db_session=db_session),
        refresh_token_repo=RefreshTokenRepository(db=db_session),
        recovery_code_repo=RecoveryCodeRepository(db=db_session),
        recovery_ticket_repo=RecoveryTicketRepository(db=db_session),
    )


def get_user_service(db_session=Depends(get_db)) -> UserService:
    return UserService(user_repo=UserRepository(db_session=db_session))

def get_project_service(db_session=Depends(get_db)) -> ProjectService:
    return ProjectService(
        project_repo=ProjectRepository(db_session=db_session),
        user_repo=UserRepository(db_session=db_session)
    )

def get_document_service(db_session=Depends(get_db)) -> DocumentService:
    return DocumentService(
        user_repo=UserRepository(db_session=db_session),
        project_repo=ProjectRepository(db_session=db_session),
        document_repo=DocumentRepository(db_session=db_session)
    )
