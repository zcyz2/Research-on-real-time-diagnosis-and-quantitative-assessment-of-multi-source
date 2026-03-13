from app.models.database import Base, engine

Base.metadata.create_all(engine)
print("数据库表创建成功！")
