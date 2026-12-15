from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, model_validator
class EventIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    event_id: str = Field(min_length=1, max_length=200)
    document_id: str = Field(min_length=1, max_length=200)
    revision: int = Field(gt=0)
    operation: Literal["upsert", "withdraw"]
    supplier: str | None = None
    visibility: Literal["operations", "finance"] | None = None
    excerpt: str | None = None
    @model_validator(mode="after")
    def validate_operation(self):
        fields = (self.supplier, self.visibility, self.excerpt)
        if self.operation == "upsert":
            if any(v is None for v in fields) or not self.supplier.strip(): raise ValueError("upsert requires non-empty supplier, visibility and excerpt")
        elif any(v is not None for v in fields): raise ValueError("withdraw must omit supplier, visibility and excerpt")
        return self
class AnswerIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    supplier: str = Field(min_length=1, max_length=300)
    question: str
