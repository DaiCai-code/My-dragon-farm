import logging
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

# 1. 创建引擎(支持异步操作)
# engine = create_async_engine("mysql+aiomysql://root:root@localhost:3306/ai_partner_db", echo=False)

engine = None
session_factory = None

#初始化连接
def init_database():
    global engine, session_factory
    #创建引擎
    print(("开始创建引擎，连接数据库"))
    engine = create_async_engine("mysql+aiomysql://root:root@localhost:3306/ai_partner_db", echo=False)
    session_factory = async_sessionmaker(engine)

#关闭引擎   这里的async，await可加可不加
async def close_db():
    if engine:
        await engine.dispose()




# 3. 会话工厂(支持异步操作)
session_factory = async_sessionmaker(engine)

#获取会话session对象
async def manage_session():
    logging.info("开始获取会话=======================================================")
    session = session_factory()
    try:
        yield session
    except Exception as e:
        logging.info("事务回滚成功=======================================================")
        await session.rollback()
        raise
    finally:
        await session.close()
    logging.info("关闭会话=======================================================")