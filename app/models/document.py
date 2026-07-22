import json

from sqlalchemy import Column, DateTime, Integer, String, Text, func

from app.database import Base


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False, index=True)
    filename = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    category = Column(String, nullable=True, index=True)
    uploaded_by = Column(Integer, nullable=False)
    embedding_json = Column(Text, nullable=True)
    created_at = Column(DateTime, server_default=func.now())

    @property
    def embedding(self) -> list[float] | None:
        if self.embedding_json:
            return json.loads(self.embedding_json)
        return None

    @embedding.setter
    def embedding(self, value: list[float]) -> None:
        self.embedding_json = json.dumps(value)
