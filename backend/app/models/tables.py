import sqlalchemy
from app.core.database import metadata

users = sqlalchemy.Table(
    "users",
    metadata,
    sqlalchemy.Column("id", sqlalchemy.Integer, primary_key=True, autoincrement=True),
    sqlalchemy.Column("email", sqlalchemy.String(255), unique=True, nullable=False),
    sqlalchemy.Column("password", sqlalchemy.String(255), nullable=False),
    sqlalchemy.Column("credits", sqlalchemy.Integer, default=1, server_default="1"),
    sqlalchemy.Column("is_premium", sqlalchemy.Boolean, default=False, server_default="false"),
    sqlalchemy.Column("created_at", sqlalchemy.DateTime, server_default=sqlalchemy.func.now()),
)

tracks = sqlalchemy.Table(
    "tracks",
    metadata,
    sqlalchemy.Column("id", sqlalchemy.Integer, primary_key=True, autoincrement=True),
    sqlalchemy.Column("user_id", sqlalchemy.Integer, sqlalchemy.ForeignKey("users.id")),
    sqlalchemy.Column("prompt", sqlalchemy.Text),
    sqlalchemy.Column("genre", sqlalchemy.String(50)),
    sqlalchemy.Column("duration", sqlalchemy.Integer),
    sqlalchemy.Column("audio_url", sqlalchemy.Text, nullable=True),
    sqlalchemy.Column("request_id", sqlalchemy.String(50), nullable=True),
    sqlalchemy.Column("status", sqlalchemy.String(20), default="processing", server_default="processing"),
    sqlalchemy.Column("created_at", sqlalchemy.DateTime, server_default=sqlalchemy.func.now()),
)

payments = sqlalchemy.Table(
    "payments",
    metadata,
    sqlalchemy.Column("id", sqlalchemy.Integer, primary_key=True, autoincrement=True),
    sqlalchemy.Column("user_id", sqlalchemy.Integer, sqlalchemy.ForeignKey("users.id")),
    sqlalchemy.Column("payment_id", sqlalchemy.String(255)),
    sqlalchemy.Column("amount", sqlalchemy.Integer),
    sqlalchemy.Column("credits", sqlalchemy.Integer),
    sqlalchemy.Column("status", sqlalchemy.String(50), default="pending", server_default="pending"),
    sqlalchemy.Column("created_at", sqlalchemy.DateTime, server_default=sqlalchemy.func.now()),
)
