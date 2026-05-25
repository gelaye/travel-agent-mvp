from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from schemas import TravelRequest, ItineraryRequest, BookingRequest, ChatRequest
from agents import (
    TravelSupervisorAgent,
    ItineraryAgent,
    BookingAgent,
    ChatAgent,
    format_itinerary_without_llm,
)

app = FastAPI(title="Multi-Agent Travel MVP")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def health_check():
    return {
        "status": "ok",
        "message": "Multi-Agent Travel MVP backend is running",
    }


@app.post("/search")
def search_travel_options(request: TravelRequest):
    try:
        supervisor = TravelSupervisorAgent()
        return supervisor.run(request)
    except Exception as exc:
        return {
            "options": [],
            "explanation": (
                "I could not complete the search. Please check your trip dates and backend logs.\n\n"
                f"Error: {str(exc)}"
            ),
        }


@app.post("/itinerary")
def create_itinerary(request: ItineraryRequest):
    try:
        agent = ItineraryAgent()
        itinerary = agent.run(request)
        return {"itinerary": itinerary}
    except Exception:
        return {"itinerary": format_itinerary_without_llm(request)}


@app.post("/book")
def simulate_booking(request: BookingRequest):
    agent = BookingAgent()
    return agent.run(
        option_id=request.option_id,
        traveler_name=request.traveler_name,
        email=request.email,
    )


@app.post("/chat")
def chat(request: ChatRequest):
    agent = ChatAgent()
    response = agent.run(
        message=request.message,
        provider=request.llm_provider,
    )
    return {"response": response}
