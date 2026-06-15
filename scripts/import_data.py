"""Import raw_data.json into SQLite database."""
import json
import sys
import os
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from src.models import create_tables, get_session, Post, Comment

PAGE_ID = "691542840977933"


def parse_time(t: str) -> datetime:
    return datetime.fromisoformat(t.replace("+0000", "+00:00"))


def main():
    engine = create_tables()
    session = get_session(engine)

    with open("data/raw_data.json") as f:
        entries = json.load(f)

    posts_added = 0
    comments_added = 0
    replies_added = 0

    for entry in entries:
        p = entry["post"]
        post_id = p["id"]

        # Skip if already exists
        if session.query(Post).filter_by(id=post_id).first():
            continue

        post = Post(
            id=post_id,
            message=p.get("message"),
            created_time=parse_time(p["created_time"]),
            full_picture=p.get("full_picture"),
            likes_count=p.get("likes", {}).get("summary", {}).get("total_count", 0),
            comments_count=p.get("comments", {}).get("summary", {}).get("total_count", 0),
            shares_count=p.get("shares", {}).get("count", 0) if p.get("shares") else 0,
            has_image=bool(p.get("full_picture")),
        )
        session.add(post)
        posts_added += 1

        # Comments
        for c in entry.get("comments", []):
            comment_id = c["id"]
            if session.query(Comment).filter_by(id=comment_id).first():
                continue

            from_data = c.get("from", {})
            user_id = from_data.get("id")

            comment = Comment(
                id=comment_id,
                post_id=post_id,
                parent_comment_id=None,
                user_id=user_id,
                user_name=from_data.get("name"),
                message=c.get("message"),
                created_time=parse_time(c["created_time"]),
                like_count=c.get("like_count", 0),
                is_reply=False,
                is_from_page=(user_id == PAGE_ID),
            )
            session.add(comment)
            comments_added += 1

            # Replies
            for r in c.get("comments", {}).get("data", []):
                reply_id = r["id"]
                if session.query(Comment).filter_by(id=reply_id).first():
                    continue

                r_from = r.get("from", {})
                r_user_id = r_from.get("id")

                reply = Comment(
                    id=reply_id,
                    post_id=post_id,
                    parent_comment_id=comment_id,
                    user_id=r_user_id,
                    user_name=r_from.get("name"),
                    message=r.get("message"),
                    created_time=parse_time(r["created_time"]),
                    like_count=r.get("like_count", 0),
                    is_reply=True,
                    is_from_page=(r_user_id == PAGE_ID),
                )
                session.add(reply)
                replies_added += 1

    session.commit()
    session.close()

    print(f"Imported: {posts_added} posts, {comments_added} comments, {replies_added} replies")
    print(f"Database: data/plantex.db")


if __name__ == "__main__":
    main()
