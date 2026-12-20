from sqlalchemy import String, Integer
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.orm import mapped_column, Mapped, DeclarativeBase

engine = None
session_factory = None

# 初始化数据库连接池
async def init_db():
    global engine, session_factory

    engine = create_async_engine("mysql+aiomysql://root:root@localhost:3306/exam", echo=True)  # 创建sqlalchemy引擎, 配置信息
    session_factory = async_sessionmaker(bind=engine)  # 创建会话工厂
	
# 关闭数据库连接池
async def close_db():
    if engine:
        await engine.dispose()


# 声明模型基类
class Base(DeclarativeBase):
    pass

class Contact(Base):
    """通讯录联系人表"""
    __tablename__ = "contact"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="主键")
    name: Mapped[str] = mapped_column(String(20), nullable=False, comment="姓名")
    phone: Mapped[str] = mapped_column(String(11), nullable=False, comment="手机号")
    qq: Mapped[str] = mapped_column(String(15), nullable=True, comment="QQ号")
    address: Mapped[str] = mapped_column(String(100), nullable=True, comment="地址")
    email: Mapped[str] = mapped_column(String(100), nullable=True, comment="邮箱")
    note: Mapped[str] = mapped_column(String(200), nullable=True, comment="备注")

    def __repr__(self):
        return f"Contact(id={self.id}, name={self.name}, phone={self.phone}, qq={self.qq}, address={self.address}, email={self.email}, note={self.note})"


# 获取数据库会话（依赖注入用）
async def get_session():
    session = session_factory()
    try:
        yield session
    except Exception as e:
        await session.rollback()
        raise
    finally:
        await session.close()
