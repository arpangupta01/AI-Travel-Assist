from Airport_City_Data.data import Airport_City_Data
class Airports:
    def __init__(self):
        pass
    
    def normalize_city(self,city:str):
        if not city:
            return None
        
        city=city.lower().strip()
        print(city)
        data_obj=Airport_City_Data()
        city_data=data_obj.CITY_ALIASES
        print(city_data)
        return city_data.get(city,city)
        
    def resolve_airport(self,city:str)->list[str]:
        
        normalized_city=self.normalize_city(city)
        print(f"Normalized city is {normalized_city}")
        if not normalized_city:
            return []
        
        return Airport_City_Data().INDIAN_AIRPORTS.get(normalized_city,[])
        
        