class Airport_City_Data:
    def __init__(self):
        self.CITY_ALIASES = {
                "new delhi": "delhi",
                "banaras": "varanasi",
                "benares": "varanasi",
                "kashi": "varanasi",
                "bombay": "mumbai",
                "bangalore": "bengaluru",
                "calcutta": "kolkata",
                "madras": "chennai",
                "allahabad": "prayagraj",
                "cochin": "kochi",
                "vizag": "visakhapatnam",
            }
        
        self.INDIAN_AIRPORTS ={
            "delhi": ["DEL"],
            "varanasi": ["VNS"],
            "goa": ["GOI", "GOX"],
            "mumbai": ["BOM", "NMI"],
            "bengaluru": ["BLR"],
            "kolkata": ["CCU"],
            "chennai": ["MAA"],
            "hyderabad": ["HYD"],
            "lucknow": ["LKO"],
            "pune": ["PNQ"],
            "jaipur": ["JAI"],
            "prayagraj": ["IXD"],
            "kochi": ["COK"],
            "visakhapatnam": ["VTZ"],
        }
