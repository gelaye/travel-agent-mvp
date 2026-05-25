from typing import List, Optional
from pydantic import BaseModel


class TravelRequest(BaseModel):
    origin: str
    destination: str
    start_date: str
    end_date: str
    budget: Optional[float] = None
    travelers: int = 1
    preferences: Optional[str] = None
    llm_provider: str = "ollama"


class TravelOption(BaseModel):
    id: str
    title: str
    flight_summary: str
    accommodation_summary: str
    total_price: float
    score: float
    value_for_money: str
    why_this_option: str
    pros: List[str]
    cons: List[str]


class ItineraryRequest(BaseModel):
    destination: str
    start_date: str
    end_date: str
    selected_option: TravelOption
    preferences: Optional[str] = None
    llm_provider: str = "ollama"


class BookingRequest(BaseModel):
    option_id: str
    traveler_name: str
    email: str


class ChatRequest(BaseModel):
    message: str
    llm_provider: str = "ollama"
