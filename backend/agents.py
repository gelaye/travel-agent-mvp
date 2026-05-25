from typing import List
from datetime import datetime

from schemas import TravelRequest, TravelOption, ItineraryRequest
from mock_tools import search_flights, search_accommodations, estimate_trip_days
from llm import LLMClient


def to_dict(model):
    if hasattr(model, "model_dump"):
        return model.model_dump()
    return model.dict()


def get_value_for_money(score: float) -> str:
    if score >= 120:
        return "Excellent"
    if score >= 100:
        return "Very good"
    if score >= 80:
        return "Good"
    return "Fair"


def format_options_without_llm(request: TravelRequest, options: List[TravelOption]) -> str:
    text = "Here are your best travel + accommodation options:\n\n"

    for index, option in enumerate(options, start=1):
        text += f"""{index}. {option.title}
- Flight: {option.flight_summary}
- Stay: {option.accommodation_summary}
- Dates: {request.start_date} to {request.end_date}
- Total estimated cost: ${option.total_price}
- Value for money: {option.value_for_money}
- Why this option: {option.why_this_option}

"""

    return text.strip()


def count_trip_days(start_date: str, end_date: str) -> int:
    start = datetime.fromisoformat(start_date)
    end = datetime.fromisoformat(end_date)
    return max((end - start).days, 1)


def format_itinerary_without_llm(request: ItineraryRequest) -> str:
    days = count_trip_days(request.start_date, request.end_date)
    max_days = min(days, 7)

    activity_sets = [
        ("Arrive, check in, and explore the area near your stay.", "Walk through the city center and main landmarks.", "Try a local restaurant that matches your food interests."),
        ("Visit a key cultural or historical attraction.", "Explore a local market, museum, or neighborhood.", "Enjoy a relaxed dinner close to your accommodation."),
        ("Take a scenic walk or visit a famous viewpoint.", "Add one guided tour or food experience.", "Free evening for cafés, shopping, or nightlife."),
        ("Visit a second major landmark.", "Slow afternoon in a local neighborhood.", "Dinner in a recommended central area."),
        ("Choose a museum, gallery, or cultural site.", "Try a food hall, market, or cooking experience.", "Evening walk or relaxed drink."),
        ("Take a half-day trip nearby.", "Return and rest near your accommodation.", "Simple dinner and prepare for departure."),
        ("Final short walk and breakfast.", "Buy souvenirs or visit one last attraction.", "Departure or relaxed final evening."),
    ]

    text = "Short itinerary based on your interests:\n\n"

    for day in range(1, max_days + 1):
        morning, afternoon, evening = activity_sets[day - 1]
        text += f"""Day {day}
- Morning: {morning}
- Afternoon: {afternoon}
- Evening: {evening}

"""

    if days > 7:
        text += "For the remaining days, keep a slower pace with one main activity, one local food stop, and free time each day.\n\n"

    text += f"Based on: {request.destination}, {request.start_date} to {request.end_date}, interests: {request.preferences or 'general sightseeing'}."
    return text.strip()


class TravelSearchAgent:
    def run(self, request: TravelRequest):
        return search_flights(
            origin=request.origin,
            destination=request.destination,
            start_date=request.start_date,
            end_date=request.end_date,
        )


class AccommodationAgent:
    def run(self, request: TravelRequest):
        return search_accommodations(
            destination=request.destination,
            start_date=request.start_date,
            end_date=request.end_date,
        )


class RankingAgent:
    def run(self, request: TravelRequest, flights, hotels) -> List[TravelOption]:
        days = estimate_trip_days(request.start_date, request.end_date)
        options = []

        for i in range(min(len(flights), len(hotels))):
            flight = flights[i]
            hotel = hotels[i]

            accommodation_total = hotel["nightly_price"] * days
            total_price = flight["price"] + accommodation_total

            price_score = max(0, 100 - total_price / 10)
            rating_score = hotel["rating"] * 15
            stops_penalty = flight["stops"] * 8
            score = round(price_score + rating_score - stops_penalty, 2)
            value_for_money = get_value_for_money(score)

            direct_text = "direct" if flight["stops"] == 0 else f"{flight['stops']} stop(s)"
            why = "Good balance of price, location, comfort, and travel time."
            if flight["stops"] == 0 and hotel["rating"] >= 4.3:
                why = "Direct flight and strong accommodation rating make this a convenient choice."
            elif total_price <= request.budget if request.budget else False:
                why = "Fits your budget with a practical stay and reasonable flight route."

            option = TravelOption(
                id=f"option_{i + 1}",
                title=f"{flight['airline']} + {hotel['name']}",
                flight_summary=(
                    f"{flight['origin']} to {flight['destination']}, "
                    f"{flight['departure_time']} to {flight['arrival_time']}, "
                    f"{flight['duration']}, {direct_text}, ${flight['price']}"
                ),
                accommodation_summary=(
                    f"{hotel['name']}, {hotel['location']}, "
                    f"{hotel['rating']} rating, ${hotel['nightly_price']}/night"
                ),
                total_price=round(total_price, 2),
                score=score,
                value_for_money=value_for_money,
                why_this_option=why,
                pros=[
                    "Good price-location balance",
                    "Practical accommodation for the selected dates",
                ],
                cons=[
                    "Real availability is not checked in this MVP",
                    "Booking is simulated only",
                ],
            )

            if request.budget and total_price > request.budget:
                option.cons.append("Above stated budget")

            options.append(option)

        options = sorted(options, key=lambda x: x.score, reverse=True)
        return options[:2]


class ExplanationAgent:
    def run(self, request: TravelRequest, options: List[TravelOption]) -> str:
        llm = LLMClient(provider=request.llm_provider)
        options_text = ""

        for index, option in enumerate(options, start=1):
            options_text += f"""
Option {index}: {option.title}
Flight: {option.flight_summary}
Accommodation: {option.accommodation_summary}
Dates: {request.start_date} to {request.end_date}
Total price: ${option.total_price}
Value for money: {option.value_for_money}
Why this option: {option.why_this_option}
"""

        system_prompt = """
You are a professional travel assistant.
Write clean, short, user-friendly travel recommendations.
Never output JSON, Python dictionaries, code blocks, or raw backend data.
Use short bullet points only.
Be precise and practical.
Do not mention internal agent names.
"""

        user_prompt = f"""
Write the final answer for the user.

Trip:
- Origin: {request.origin}
- Destination: {request.destination}
- Dates: {request.start_date} to {request.end_date}
- Travelers: {request.travelers}
- Budget: {request.budget}
- Interests/preferences: {request.preferences}

Ranked travel + accommodation options:
{options_text}

Output exactly in this format:

Here are your best travel + accommodation options:

1. [Option title]
- Flight: [short flight summary]
- Stay: [short accommodation summary]
- Dates: [start date] to [end date]
- Total estimated cost: $[amount]
- Value for money: [Excellent / Very good / Good / Fair]
- Why this option: [one short sentence]

Continue until all 2 options are shown.
Keep the answer short and easy to scan.
"""

        result = llm.generate(system_prompt, user_prompt)

        if "{" in result or "travel_plan" in result or "accommodations" in result:
            return format_options_without_llm(request, options)

        return result


class ItineraryAgent:
    def run(self, request: ItineraryRequest) -> str:
        llm = LLMClient(provider=request.llm_provider)
        days = count_trip_days(request.start_date, request.end_date)

        system_prompt = """
You are a travel itinerary planner.
Create short, practical itineraries.
Never output JSON, Python dictionaries, code blocks, or raw data.
Use bullet points only.
Keep each day short.
Focus on the user's interests.
"""

        user_prompt = f"""
Create a short itinerary for this trip.

Destination: {request.destination}
Dates: {request.start_date} to {request.end_date}
Trip length: {days} days
Preferences/interests: {request.preferences}

Selected option:
Title: {request.selected_option.title}
Flight: {request.selected_option.flight_summary}
Accommodation: {request.selected_option.accommodation_summary}
Total price: ${request.selected_option.total_price}

Output exactly in this format:

Short itinerary based on your interests:

Day 1
- Morning: [activity]
- Afternoon: [activity]
- Evening: [activity]

Day 2
- Morning:
- Afternoon:
- Evening:

Use only the number of days in the trip.
Keep it short and realistic.
"""

        result = llm.generate(system_prompt, user_prompt)

        if "{" in result or "travel_plan" in result or "accommodations" in result:
            return format_itinerary_without_llm(request)

        return result


class BookingAgent:
    def run(self, option_id: str, traveler_name: str, email: str):
        return {
            "status": "confirmed_simulation",
            "message": "This is a simulated booking. No real payment or reservation was made.",
            "booking_reference": f"SIM-{option_id.upper()}",
            "traveler_name": traveler_name,
            "email": email,
        }


class ChatAgent:
    def run(self, message: str, provider: str = "ollama") -> str:
        try:
            llm = LLMClient(provider=provider)

            system_prompt = """
You are a friendly travel assistant.
Rules:
- Never output JSON.
- Never output Python dictionaries.
- Never output raw backend data.
- Use short bullet points.
- Be precise.
- Ask for missing trip details when needed.
- Keep answers short.
- Focus on travel, accommodation, itinerary, budget, and booking simulation.

When recommending options, use this style:

Here are your best travel + accommodation options:

1. [Option name]
- Flight:
- Stay:
- Dates:
- Total estimated cost:
- Value for money:
- Why this option:

When giving itineraries, use this style:

Short itinerary based on your interests:

Day 1
- Morning:
- Afternoon:
- Evening:
"""

            result = llm.generate(system_prompt, message)

            if "{" in result or "travel_plan" in result or "accommodations" in result:
                return (
                    "I can help with that. Please share:\n"
                    "- Origin city\n"
                    "- Destination\n"
                    "- Travel dates\n"
                    "- Number of travelers\n"
                    "- Budget\n"
                    "- Interests, such as food, culture, beach, nightlife, or history"
                )

            return result

        except Exception:
            return (
                "The chat model is not available right now.\n\n"
                "You can still use the sidebar to search trips, select an option, "
                "simulate booking, and create an itinerary."
            )


class TravelSupervisorAgent:
    def __init__(self):
        self.travel_agent = TravelSearchAgent()
        self.accommodation_agent = AccommodationAgent()
        self.ranking_agent = RankingAgent()
        self.explanation_agent = ExplanationAgent()

    def run(self, request: TravelRequest):
        flights = self.travel_agent.run(request)
        hotels = self.accommodation_agent.run(request)
        options = self.ranking_agent.run(request, flights, hotels)

        try:
            explanation = self.explanation_agent.run(request, options)
        except Exception:
            explanation = format_options_without_llm(request, options)

        return {
            "options": [to_dict(option) for option in options],
            "explanation": explanation,
        }
