import uuid

import httpx

from contextlib import asynccontextmanager

from fastapi import (
    FastAPI,
    Request,
    HTTPException
)
from City.city import City
from Airport_City_Data.airport import Airports

from pydantic import BaseModel

from langgraph.types import Command

from langgraph.checkpoint.postgres.aio import (
    AsyncPostgresSaver
)

from config.settings import get_settings

from config.logging_config import configure_logging

from dependencies import create_dependencies

from graph.travel_graph import build_graph


@asynccontextmanager
async def lifespan(app: FastAPI):

    settings = get_settings()

    configure_logging(
        settings.LOG_LEVEL
    )

    async with httpx.AsyncClient(

        timeout=httpx.Timeout(30.0),

        limits=httpx.Limits(

            max_connections=30,

            max_keepalive_connections=10
        )

    ) as client:

        dependencies = create_dependencies(
            client
        )

        async with (
            AsyncPostgresSaver.from_conn_string(

                settings.DATABASE_URL

            ) as checkpointer
        ):

            await checkpointer.setup()

            app.state.graph = build_graph(

                dependencies=dependencies,

                checkpointer=checkpointer
            )

            app.state.dependencies = dependencies

            yield


app = FastAPI(lifespan=lifespan)


class TravelRequest(BaseModel):

    query: str



class ResumeRequest(BaseModel):

    thread_id: str

    selected_airport: str


def format_response(result, thread_id):

    interrupts = result.get("__interrupt__", [])

    if interrupts:

        return {

            "status": "awaiting_user_input",

            "thread_id": thread_id,

            "data": interrupts[0].value
        }

    if result.get("error"):

        return {

            "status": "error",

            "thread_id": thread_id,

            "message": result["error"]
        }

    return {

        "status": "completed",

        "thread_id": thread_id,

        "data": {

            "source": result.get("source"),

            "destination": result.get("destination"),

            "selected_source_iata":
                result.get("selected_source_iata"),

            "selected_destination_iata":
                result.get("selected_destination_iata"),

            "flight_results":
                result.get("flight_results")
        }
    }


@app.post("/travel/search")
async def search_travel(

    body: TravelRequest,

    request: Request
):

    thread_id = str(uuid.uuid4())

    config = {

        "configurable": {

            "thread_id": thread_id
        }
    }
    city=City()
    
    city_data=city.get_city(body.query)
    src=city_data.source
    print(src)
    dest=city_data.dest
    print(dest)
    # airport=Airports()
    # src_airport=airport.resolve_airport(src)
    # print(src_airport)

    # dest_airport=airport.resolve_airport(dest)
    # print(dest_airport)

    result = await request.app.state.graph.ainvoke(

        {

            "user_query": body.query,

            "source": src,

            "destination": dest
        },

        config=config
    )

    return format_response(
        result,
        thread_id
    )


@app.post("/travel/resume")
async def resume_travel(

    body: ResumeRequest,

    request: Request
):

    graph = request.app.state.graph

    config = {

        "configurable": {

            "thread_id": body.thread_id
        }
    }

    snapshot = await graph.aget_state(config)

    has_interrupt = any(

        task.interrupts

        for task in snapshot.tasks
    )

    if not has_interrupt:

        raise HTTPException(

            status_code=409,

            detail="No pending airport selection"
        )

    result = await graph.ainvoke(

        Command(
            resume=body.selected_airport
        ),

        config=config
    )

    return format_response(
        result,
        body.thread_id
    )