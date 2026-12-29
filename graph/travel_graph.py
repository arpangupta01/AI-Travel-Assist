from langgraph.graph import (
    StateGraph,
    START,
    END
)

from graph.state import TravelState

from nodes.airport_nodes import AirportNodes

from dependencies import Dependencies


def build_graph(

    dependencies: Dependencies,

    checkpointer
):

    nodes = AirportNodes(dependencies)

    builder = StateGraph(TravelState)

    builder.add_node(
        "resolve_airports",
        nodes.resolve_airports
    )

    builder.add_node(
        "source_research",
        nodes.source_research
    )

    builder.add_node(
        "source_selection",
        nodes.source_selection
    )

    builder.add_node(
        "destination_research",
        nodes.destination_research
    )

    builder.add_node(
        "destination_selection",
        nodes.destination_selection
    )

    builder.add_node(
        "publish_selection",
        nodes.publish_selection
    )

    builder.add_node(
        "flight_search",
        nodes.search_flights
    )

    builder.add_edge(
        START,
        "resolve_airports"
    )

    builder.add_conditional_edges(

        "resolve_airports",

        nodes.route_after_resolution,

        {

            "end": END,

            "source_research": "source_research"
        }
    )

    builder.add_edge(
        "source_research",
        "source_selection"
    )

    builder.add_edge(
        "source_selection",
        "destination_research"
    )

    builder.add_edge(
        "destination_research",
        "destination_selection"
    )

    builder.add_edge(
        "destination_selection",
        "publish_selection"
    )

    builder.add_edge(
        "publish_selection",
        "flight_search"
    )

    builder.add_edge(
        "flight_search",
        END
    )

    return builder.compile(
        checkpointer=checkpointer
    )