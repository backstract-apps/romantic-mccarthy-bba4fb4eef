

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-408b83b1e4434d2c9b73a9321bb4eebd-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3Nzg1ODQ5MDYsInAiOnsicm9hIjp7Im5zIjpbIjAxOWUxYmViLWUyMDEtNzM3OC04M2ZjLTVlYzU4NzEwMGRiNSJdfSwicnciOnsibnMiOlsiMDE5ZTFiZWItZTIwMS03Mzc4LTgzZmMtNWVjNTg3MTAwZGI1Il19fSwicmlkIjoiMDNiZDVjMWItYzgyMy00MzEwLTgyOWYtMGU1ZjAyNDMxYzRmIn0.dRAeFDu2BBhT2Qis-G4wvYNa87CY6F2FU5fBDn78KqIw3pN_B4QsLwWsYb2p40xXcsD_1EYC_OYaJpWJ4qAkDQ",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

