# from typing import  Dict
#
# TORTOISE_ORM: Dict = {
#     "connections": {
#         "default": "mysql://root:root_password_change_me@localhost:3306/testdb"
#     },
#     "apps": {
#         "models": {
#             "models": ["app.models", "aerich.models"],
#             "default_connection": "default",
#         }
#     },
#     "use_tz": True,
#     "timezone": "Asia/Shanghai",
#     "db_pool": {
#         "max_size": 10,  # 最大连接数
#         "min_size": 1,   # 最小连接数
#         "idle_timeout": 30
#     }
# }

from typing import Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # 数据库配置
    DB_HOST: str = "localhost"
    DB_PORT: int = 3306
    DB_USER: str = "root"
    DB_PASSWORD: str = "root_password_change_me"
    DB_NAME: str = "testdb"

    # 应用配置
    APP_NAME: str = "学生成绩管理系统"
    DEBUG: bool = True

    class Config:
        env_file = ".env"


settings = Settings()