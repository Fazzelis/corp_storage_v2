from fastapi.routing import APIRouter
from api.controllers.auth_controller import router as auth_router
from api.controllers.user_controller import router as user_router
from api.controllers.project_controller import router as project_controller
from api.controllers.document_controller import router as document_controller

main_router = APIRouter()
main_router.include_router(auth_router)
main_router.include_router(user_router)
main_router.include_router(project_controller)
main_router.include_router(document_controller)
