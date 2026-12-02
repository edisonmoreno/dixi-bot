from dataclasses import dataclass


@dataclass
class Agent:
    id: str = ""
    name: str = ""
    description: str = ""
    instructions: str = ""
    tone: str = ""
    language: str = ""
    temperature: float = 0.5
    max_tokens: int = 300
