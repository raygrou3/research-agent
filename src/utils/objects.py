from pydantic import BaseModel, Field
from typing import List

#creating our lanalyst object.

class Analyst(BaseModel):
    affiliation: str = Field(description="Primary affiliation of the analyst")
    name: str = Field(description="name of the analyst")
    role: str = Field(description="role of the analyst in the context of the topic")
    description: str = Field(description="Description of the analysts focus, concerns and motives")

    @property
    def persona(self)-> str:
        return f"Name: {self.name}\nRole: {self.role}\nAffiliation: {self.affiliation}\nDescription: {self.description}"


class Perspectives(BaseModel):
    analysts: List[Analyst] =Field(description="Comprehensive list of analysts with their roles and affiliations")

class SearchQuery(BaseModel):
    search_query: str = Field(description="search query for retrieval")