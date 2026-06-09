

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-3e73e96fde9842d3b6d7bdaa0fbcb9f4-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODA5ODUwODAsInAiOnsicm9hIjp7Im5zIjpbIjAxOWVhYWZiLTlmMDEtNzQ5NC05OGI5LWM3ZTQ3ZmM4MTQ5NSJdfSwicnciOnsibnMiOlsiMDE5ZWFhZmItOWYwMS03NDk0LTk4YjktYzdlNDdmYzgxNDk1Il19fSwicmlkIjoiYjVjNWI3MTYtMWZkOC00MzM2LWI2NDctNjY0Y2NjZTk0OWRlIn0.0AmP-rdXKJl1705joktT7SYmH2yBa6j0sXLizLVbCONy93gH5rOtX8hqTufn0g14moZbj2X_fTtRvKTxstXdDQ",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

