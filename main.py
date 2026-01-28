from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from contextlib import asynccontextmanager

from config.database import init_db, close_db
from middleware.auth import auth_middleware
from routers import (
    auth_router,
    student_router,
    course_router,
    score_router,
    user_router
)
from config.settings import settings

@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动时
    print("正在初始化数据库...")
    await init_db()
    print("数据库初始化完成！")
    yield
    # 关闭时
    print("正在关闭数据库连接...")
    await close_db()
    print("数据库连接已关闭！")

app = FastAPI(
    title=settings.APP_NAME,
    description="学生成绩管理系统 API",
    version="1.0.0",
    lifespan=lifespan
)

# 添加CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境请修改为具体的域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 添加认证中间件
app.middleware("http")(auth_middleware)

# 注册路由
app.include_router(auth_router)
app.include_router(student_router)
app.include_router(course_router)
app.include_router(score_router)
app.include_router(user_router)

@app.get("/")
async def root():
    return {
        "message": "欢迎使用学生成绩管理系统",
        "api_docs": "/docs",
        "redoc": "/redoc"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level="info"
    )