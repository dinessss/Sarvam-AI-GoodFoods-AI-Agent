import os
import json
from groq import Groq
from dotenv import load_dotenv
from agent.tools import search_restaurants, book_table

# ✅ Load environment variables
load_dotenv()
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

# ✅ Define tool schemas
tools = [
    {
        "type": "function",
        "function": {
            "name": "search_restaurants",
            "description": "Find GoodFoods branches based on user preferences such as cuisine or location.",
            "parameters": {
                "type": "object",
                "properties": {
                    "cuisine": {"type": "string"},
                    "location": {"type": "string"},
                    "guests": {"type": "integer"},
                    "datetime": {"type": "string"},
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "book_table",
            "description": "Book a table at a GoodFoods branch for a specific time and number of guests.",
            "parameters": {
                "type": "object",
                "properties": {
                    "restaurant_id": {"type": "string"},
                    "guests": {"type": "integer"},
                    "datetime": {"type": "string"},
                },
                "required": ["restaurant_id", "guests", "datetime"],
            },
        },
    },
]


def handle_user_message(user_input: str, restaurants=None):
    """
    Sends user input to Groq's LLM, runs any called tools,
    and returns the assistant’s response.
    """
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are GoodFoods' intelligent restaurant reservation assistant. "
                    "GoodFoods is a single restaurant chain with multiple branches across the city. "
                    "Your job is to help users discover and book tables at these branches based on their preferences. "
                    "You understand natural language and vague inputs like 'maybe Italian near Indiranagar tonight for 2'. "
                    "\n\n"
                    "If users don’t mention a location or number of guests, politely ask for it before proceeding. "
                    "When calling functions, only use the most relevant one. "
                    "Keep your tone warm, concise, and professional — like a friendly concierge."
                ),
            },
            {"role": "user", "content": user_input},
        ],
        tools=tools,
        tool_choice="auto",
    )

    message = response.choices[0].message

    # 🧩 If a tool was called
    if hasattr(message, "tool_calls") and message.tool_calls:
        for tool_call in message.tool_calls:
            func_name = tool_call.function.name
            args = json.loads(tool_call.function.arguments)

            # Execute the matching function
            if func_name == "search_restaurants":
                result = search_restaurants(**args, restaurants=restaurants)
            elif func_name == "book_table":
                result = book_table(**args, restaurants=restaurants)
            else:
                result = {"message": f"Unknown tool: {func_name}"}

            # Send the result back for final LLM response
            followup = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[
                    {"role": "system", "content": "You are GoodFoods' helpful AI assistant."},
                    {"role": "user", "content": user_input},
                    {"role": "assistant", "tool_calls": message.tool_calls},
                    {"role": "tool", "tool_call_id": tool_call.id, "content": json.dumps(result)},
                ],
            )
            return followup.choices[0].message.content

    # Otherwise, return the plain model message
    return message.content
