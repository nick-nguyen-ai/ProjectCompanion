from typing import List, Literal, Optional
from pydantic import BaseModel, Field


class User(BaseModel):
    id: int
    role: str
    name: str
    email: str
    summary: str
    image: str


class Task(BaseModel):
    id: int
    name: str
    description: str
    status: Literal["todo", "in-progress", "done"]
    assignedTo: int


class AgentState(BaseModel):
    """Agent state matching TypeScript frontend schema"""
    projectName: str = "AIGMV Notebook Project"
    projectDescription: str = "Project management powered by LangChain DeepAgent"
    users: List[User] = Field(default_factory=list)
    tasks: List[Task] = Field(default_factory=list)

