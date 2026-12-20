from datetime import datetime

from sqlalchemy import create_engine, Integer, String, DateTime
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session

engine = create_engine("mysql+pymysql://root:root@localhost:3306/db_01", echo=True, pool_size=5, max_overflow=10, pool_recycle=3600)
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

    #with的作用：确保session在with语句块结束后自动提交并关闭
    with Session(engine) as session:
        session.add(AiMessage(session_id=1, role="assistant", content="你笑什么呢~", create_time=datetime.now()))
        session.add(AiMessage(session_id=1, role="user", content="就是好笑呀", create_time=datetime.now()))

        msg = AiMessage(session_id=1, role="assistant", content="哈哈哈哈哈", create_time=datetime.now())

        session.add(msg)

        # 事务是自动开启的，但是需要你提交事务
        # 关键：提交事务，此时才会真正 flush 并生成 INSERT 语句
        session.commit()

