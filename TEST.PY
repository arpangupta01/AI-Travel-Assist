from tools.tavily_tool import tavily_search
from tools.flight_tool import search_flights

# res=search_flights("Plan a 7 days delhi to Mumbai")
# print(res)

from backend import run_travel_agent


res=run_travel_agent("Plan a 7 days trip to delhi and mumbai with budget of 10000 rs and include sightseeing and local food experiences.")
print(res)
