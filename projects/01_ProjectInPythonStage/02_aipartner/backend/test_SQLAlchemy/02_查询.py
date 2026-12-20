from datetime import datetime

from sqlalchemy import create_engine, Integer, String, DateTime, select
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

        # 0. 先看表里现在有哪些 id，确认数据是否还在
        print("现有数据 id:", session.execute(select(AiMessage.id)).scalars().all())

        # 查询id = 1 的ai_message信息
        select_sql = select(AiMessage).where(AiMessage.id == 1)
        # 用 one_or_none()：查不到返回 None，不会抛异常
        select_result = session.execute(select_sql).one_or_none()
        print(select_result)
        print('=' * 50)
        #.scalars()扁平化：<AiMessage(id=1, session_id=1, role=user, content=你好, create_time=2026-06-25 17:57:45)>
        #查询所有字段时用.scalars()
        select_result1 = session.execute(select_sql).scalars().one_or_none()
        print(select_result1)
        print('='*50)

        # 查询会话内容包含你好的数据
        #区别于.one()，.all()会返回所有数据
        select_result2 = session.execute(select(AiMessage).where(AiMessage.content.like("%你好%"))).all()
        print(select_result2)
        print('='*50)
        select_result2_1 = session.execute(select(AiMessage).where(AiMessage.content.like("%你好%"))).scalars().all()
        print(select_result2_1)
        print('=' * 50)

        # 查询每一条数据的role和content
        select_result3 = session.execute(select(AiMessage.role, AiMessage.content)).all()
        # print(select_result3)
        #或者
        for msg in select_result3:
            print(msg[0], msg[1])
        print('=' * 50)

        #如果查询结果需要通过字典存储，使用mappings函数
        select_result4 = session.execute(select(AiMessage.role, AiMessage.content)).mappings().all()
        select_result5 = session.execute(select(AiMessage.role, AiMessage.content)).all()
        #scalars扁平化回去出元组中的第一个[0]元素；.scalars() 的作用：把"一行"里的第一个元素拆出来
        select_result6 = session.execute(select(AiMessage.role, AiMessage.content)).scalars().all()
        print(select_result4)
        for msg in select_result4:
            print(msg.get("role"), msg.get("content"))
        print('=' * 50)
        print(select_result5)
        print('=' * 50)
        print(select_result6)
        print('=' * 50)
