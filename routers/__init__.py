from .auth import router as auth_router
from .students import router as student_router
from .courses import router as course_router
from .scores import router as score_router
from .users import router as user_router

__all__ = ["auth_router", "student_router", "course_router", "score_router", "user_router"]