from sqlalchemy import create_engine, Column, String, Text, Integer, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import declarative_base, relationship, sessionmaker
from datetime import datetime

Base = declarative_base()


class Post(Base):
    __tablename__ = "posts"
    id = Column(String, primary_key=True)                  # Meta post ID
    message = Column(Text, nullable=True)                  # Post text/caption
    created_time = Column(DateTime)                        # When posted
    full_picture = Column(Text, nullable=True)             # Image URL
    likes_count = Column(Integer, default=0)               # Total likes
    comments_count = Column(Integer, default=0)            # Total comments (from summary)
    shares_count = Column(Integer, default=0)              # Total shares
    has_image = Column(Boolean, default=False)             # Has attached image
    fetched_at = Column(DateTime, default=datetime.utcnow) # When we fetched this

    comments = relationship("Comment", back_populates="post", foreign_keys="Comment.post_id")


class Comment(Base):
    __tablename__ = "comments"
    id = Column(String, primary_key=True)                  # Meta comment ID
    post_id = Column(String, ForeignKey("posts.id"), index=True)
    parent_comment_id = Column(String, ForeignKey("comments.id"), nullable=True)  # If this is a reply
    user_id = Column(String, nullable=True)                # Commenter's Meta ID
    user_name = Column(String, nullable=True)              # Commenter's display name
    message = Column(Text, nullable=True)                  # Comment text
    created_time = Column(DateTime)                        # When commented
    like_count = Column(Integer, default=0)                # Likes on comment
    is_reply = Column(Boolean, default=False)              # True if this is a reply to another comment
    is_from_page = Column(Boolean, default=False)          # True if the page itself commented

    post = relationship("Post", back_populates="comments", foreign_keys=[post_id])
    replies = relationship("Comment", foreign_keys=[parent_comment_id])


def get_engine(db_path="data/plantex.db"):
    return create_engine(f"sqlite:///{db_path}")


def create_tables(db_path="data/plantex.db"):
    engine = get_engine(db_path)
    Base.metadata.create_all(engine)
    return engine


def get_session(engine):
    Session = sessionmaker(bind=engine)
    return Session()
