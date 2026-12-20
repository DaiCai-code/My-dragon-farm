from datetime import datetime

from sqlalchemy import create_engine, Integer, String, DateTime, select, and_, or_, update
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session

engine = create_engine("mysql+pymysql://root:root@localhost:3306/db_01", echo=False, pool_size=5, max_overflow=10, pool_recycle=3600)
#  echo=True : 由连接产生的 SQL 语句, 会输出在日志中;
#  pool_size=5 : 连接池中最小的连接数;
#  max_overflow=10 : 连接池中最大的连接数;
#  pool_recycle=3600 : 连接池中连接的回收时间, 单位为秒;


class Base(DeclarativeBase):
    pass

class AiMessage(Base):
    __tablename__ = "ai_message"    # 指定表名

    # 属性名: Mapped[py中对象属性类型] = mapped_column(类型(SQLALchemy中的类型), 是否为空, 是否主键, 字段注释)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment='主键')
    session_id: Mapped[int] = mapped_column(Integer, nullable=False)
    role: Mapped[str] = mapped_column(String(20), nullable=False)
    content: Mapped[str] = mapped_column(String(500), nullable=False)
    create_time: Mapped[datetime] = mapped_column(DateTime, nullable=False)

    def __repr__(self):
        return f"<AiMessage(id={self.id}, session_id={self.session_id}, role={self.role}, content={self.content}, create_time={self.create_time})>"

if __name__ == "__main__":

    with Session(engine) as session:
        # 将id为1的会话内容改为"123"，创建时间改为当前时间（关键字传参）
        session.execute(update(AiMessage).where(AiMessage.id == 1).values(content="123", create_time=datetime.now()))
        #将id位2的会话内容改为"234"，创建时间改为当前时间（字典方式传参）
        session.execute(update(AiMessage).where(AiMessage.id == 2).values({"content": "234", "create_time": datetime.now()}))
        #将id为3的会话内容改为345，创建时间修改为当前时间，提出对象再更改属性的方式
        # msg = session.execute(select(AiMessage).where(AiMessage.id == 3)).scalar.one()
        msg = session.get(AiMessage, 3)
        #看着奇怪吧？但是行得通
        #session.get() 查出来的对象是"被 Session 管着"的。你改它的属性，SQLAlchemy 就记账"这列变了"，等 commit() 时自动拼成 UPDATE 发出去。
        msg.content = "345"
        msg.create_time = datetime.now()
        #改完记得commit
        session.commit()
