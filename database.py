from sqlalchemy import create_engine, Column, Integer, String, DateTime, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import logging
import config

logger = logging.getLogger(__name__)

Base = declarative_base()

class Deadline(Base):
    __tablename__ = 'deadlines'

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, nullable=False)
    title = Column(String, nullable=False)
    description = Column(String, default='')
    due_date = Column(DateTime, nullable=False)          # UTC
    created_at = Column(DateTime, default=datetime.utcnow)
    completed = Column(Boolean, default=False)

engine = create_engine(config.DATABASE_URL,
                       pool_size=5,
                       max_overflow=10,
                       pool_pre_ping=True)
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)

def add_deadline(user_id, title, description, due_date_utc):
    session = Session()
    try:
        dl = Deadline(user_id=user_id, title=title, description=description,
                      due_date=due_date_utc)
        session.add(dl)
        session.commit()
        return dl.id
    except Exception as e:
        session.rollback()
        logger.error(f"Ошибка добавления дедлайна: {e}")
        return None
    finally:
        session.close()

def get_user_deadlines(user_id, include_completed=False):
    session = Session()
    try:
        q = session.query(Deadline).filter(Deadline.user_id == user_id)
        if not include_completed:
            q = q.filter(Deadline.completed == False)
        return q.order_by(Deadline.due_date).all()
    finally:
        session.close()

def update_deadline(deadline_id, user_id, **kwargs):
    session = Session()
    try:
        dl = session.query(Deadline).filter(Deadline.id == deadline_id,
                                            Deadline.user_id == user_id).first()
        if dl:
            for key, value in kwargs.items():
                setattr(dl, key, value)
            session.commit()
            return True
        return False
    except Exception as e:
        session.rollback()
        logger.error(f"Ошибка обновления: {e}")
        return False
    finally:
        session.close()

def delete_deadline(deadline_id, user_id):
    session = Session()
    try:
        dl = session.query(Deadline).filter(Deadline.id == deadline_id,
                                            Deadline.user_id == user_id).first()
        if dl:
            session.delete(dl)
            session.commit()
            return True
        return False
    except Exception as e:
        session.rollback()
        logger.error(f"Ошибка удаления: {e}")
        return False
    finally:
        session.close()