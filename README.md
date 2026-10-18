<<<<<<< HEAD
# TripPilot-AI

TripPilot-AI is a multi-agent AI travel planning application. Given a single natural-language request (e.g. *"Plan a 7 day trip to Japan from India"*), it automatically searches for flights, finds hotel recommendations, builds a day-by-day itinerary, and composes a complete, formatted travel plan — all through a chain of cooperating AI agents built with **LangGraph**, served over a **FastAPI** backend.

## How It Works

The core of the application is a **LangGraph state graph** (defined in [backend.py](backend.py)) that models the trip-planning process as a pipeline of four specialized agents. Each agent reads from and writes to a shared `TravelState`, and the result flows sequentially from one agent to the next:

```
START → flight_agent → hotel_agent → itinerary_agent → final_agent → END
```

### The Agents

1. **Flight Agent** (`flight_agent`)
   Parses the user's query (origin, destination, dates) and calls the flight search tool to fetch real flight data.

2. **Hotel Agent** (`hotel_agent`)
   Builds a "best hotels for `<trip>`" query and runs a live web search to gather hotel recommendations for the destination.

3. **Itinerary Agent** (`itinerary_agent`)
   Feeds the user's request plus the flight and hotel results into an LLM to generate a practical, budget-aware day-by-day itinerary.

4. **Final Response Agent** (`final_agent`)
   Takes everything gathered so far (flights, hotels, itinerary) and asks the LLM to compose a single, nicely formatted final answer with these sections:
   - Trip Summary
   - Flight Information
   - Hotel Suggestions
   - Day-by-Day Itinerary
   - Estimated Budget
   - Final Recommendations

### Shared State

Every agent reads and updates a shared `TravelState` object:

| Field | Description |
|---|---|
| `messages` | Running list of conversation messages (accumulated via LangGraph's `operator.add`) |
| `user_query` | The original user request |
| `flight_results` | Output from the Flight Agent |
| `hotel_results` | Output from the Hotel Agent |
| `itinerary` | Output from the Itinerary Agent |
| `llm_calls` | Counter tracking how many agent steps have run |

### Conversation Memory (Checkpointing)

The graph is compiled with a **PostgreSQL-backed checkpointer** (`PostgresSaver` from `langgraph-checkpoint-postgres`). This means every conversation is persisted by a `thread_id`, so a user can continue a previous planning session — the graph resumes from where it left off instead of starting fresh each time.

## Tools

The agents rely on two custom tools defined in [tools/](tools/):

### `search_flights` — [tools/flight_tool.py](tools/flight_tool.py)
A rule-based flight search helper built on top of the **AviationStack API**. It:
- Extracts origin/destination locations and countries mentioned in free-text queries (using `pycountry` and a large hand-built country-alias map for things like "USA", "UK", "Bharat", etc.)
- Resolves country/city names to IATA airport codes using `airportsdata`
- Falls back to a configurable default origin (`DEFAULT_ORIGIN_DATA`, e.g. `IND`) when the user only specifies a destination
- Calls the AviationStack `/flights` endpoint and formats readable flight summaries

### `tavily_search` — [tools/tavily_tool.py](tools/tavily_tool.py)
A thin wrapper around the **Tavily Search API** used to fetch live web search results (used here to find hotel recommendations). Returns the top 5 results with title, URL, and a trimmed content snippet.

## LLM

The itinerary and final-response agents use **ChatGroq** (`langchain-groq`) running the `openai/gpt-oss-20b` model for fast, low-latency generation.

## Web Application (FastAPI)

[app.py](app.py) exposes the agent pipeline as a web API and simple UI using **FastAPI**:

| Route | Method | Description |
|---|---|---|
| `/` | GET | Renders the home page (`templates/index.html`) |
| `/api/travel` | POST | Main endpoint — accepts a travel request and runs the full agent pipeline |
| `/health` | GET | Health check endpoint |
| `/favicon.ico` | GET | Empty favicon stub |

### `/api/travel` Request/Response

**Request body:**
```json
{
  "message": "Plan a 7 day trip to Japan from India",
  "thread_id": "optional-existing-thread-id"
}
```

**Response body:**
```json
{
  "success": true,
  "thread_id": "user_xxxxxxxx",
  "answer": "Full formatted travel plan...",
  "flight_results": "...",
  "hotel_results": "...",
  "itinerary": "...",
  "llm_calls": 4
}
```

If `thread_id` is omitted, a new one is generated (`user_<uuid>`), starting a fresh conversation. Passing back a previous `thread_id` continues that conversation using the PostgreSQL checkpoint history.

> **Note:** The app mounts a `/static` directory and expects a `templates/index.html` file for the home page (via Jinja2). These need to exist in the project for the `/` route to render successfully.

## Running the Agent from the Command Line

[test.py](test.py) provides a simple CLI entry point for quickly testing the agent pipeline without the web server — it prompts for a travel request in the terminal and prints the final generated response.

## Project Structure

```
Agentic_AI_Project/
├── app.py                  # FastAPI app: routes, request/response handling
├── backend.py               # LangGraph multi-agent pipeline, LLM setup, checkpointing
├── test.py                  # CLI script for quick manual testing
├── requirements.txt          # Python dependencies
├── .env                      # API keys & configuration (not committed)
└── tools/
    ├── flight_tool.py         # AviationStack-based flight search tool
    └── tavily_tool.py          # Tavily-based web/hotel search tool
```

## Tech Stack

- **[LangGraph](https://langchain-ai.github.io/langgraph/)** — orchestrates the multi-agent state graph
- **[LangChain](https://www.langchain.com/)** / **[langchain-groq](https://python.langchain.com/)** — LLM integration
- **[Groq](https://groq.com/)** — LLM inference (`openai/gpt-oss-20b`)
- **[Tavily](https://tavily.com/)** — web search API for hotel research
- **[AviationStack](https://aviationstack.com/)** — flight data API
- **[FastAPI](https://fastapi.tiangolo.com/)** + **Uvicorn** — web server and API
- **PostgreSQL** (via `psycopg` + `langgraph-checkpoint-postgres`) — conversation/state persistence
- **Jinja2** — HTML templating for the frontend
- **airportsdata** / **pycountry** — location and airport-code resolution

## Environment Variables

Configuration is loaded from a `.env` file at the project root:

| Variable | Purpose |
|---|---|
| `GROQ_API_KEY` | API key for Groq LLM inference |
| `TAVILY_API_KEY` | API key for Tavily web search |
| `AVIATIONSTACK_API_KEY` | API key for AviationStack flight data |
| `DEFAULT_ORIGIN_DATA` | Default origin country/airport code used when the user doesn't specify one (defaults to `IND`) |
| `DATABASE_URL` | PostgreSQL connection string used for LangGraph checkpointing (SSL is enforced automatically if not specified) |
| `LANGSMITH_TRACING` | Enables LangSmith tracing for debugging/observability |
| `LANGSMITH_ENDPOINT` | LangSmith API endpoint |
| `LANGSMITH_API_KEY` | API key for LangSmith |
| `LANGSMITH_PROJECT` | LangSmith project name for trace grouping |

## Setup & Installation

1. **Clone the project and set up a virtual environment**
   ```bash
   python -m venv venv
   venv\Scripts\activate      # Windows
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables**
   Create a `.env` file in the project root with the variables listed above.

4. **Set up PostgreSQL**
   Ensure a PostgreSQL database is available and `DATABASE_URL` points to it. The `PostgresSaver` checkpointer will automatically set up its required tables on first run.

5. **Run the web app**
   ```bash
   python app.py
   ```
   The server starts at `http://127.0.0.1:8000` with auto-reload enabled.

6. **(Optional) Run from the command line**
   ```bash
   python test.py
   ```

## Example

**Input:**
```
Plan a 7 day trip to Japan from India
```

**What happens internally:**
1. `flight_agent` resolves India → Japan, looks up relevant airports, and queries AviationStack for flights.
2. `hotel_agent` searches the web for the best hotels in Japan via Tavily.
3. `itinerary_agent` uses the LLM to draft a 7-day itinerary based on the flights and hotels found.
4. `final_agent` uses the LLM to assemble everything into a single polished response with trip summary, flights, hotels, itinerary, budget estimate, and recommendations.

The full conversation (and all intermediate state) is saved under a `thread_id`, so follow-up requests like *"Can you make it more budget-friendly?"* can be sent with the same `thread_id` to continue refining the same trip.
=======
# TripPilot-AI
>>>>>>> 9492649e9f542832ec895cfb6f9ba0ff1dfc8f72
