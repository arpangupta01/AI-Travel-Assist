import unicodedata

class CityNormalizer:
    
    def __init__(self,aliases:dict[str,str] | None =None):
        self._aliases = aliases or {

            "banaras": "varanasi",

            "benares": "varanasi",

            "kashi": "varanasi",

            "bombay": "mumbai",

            "bangalore": "bengaluru",

            "calcutta": "kolkata",

            "madras": "chennai",

            "allahabad": "prayagraj",

            "new delhi": "delhi",

            "gurgaon": "gurugram",

            "cochin": "kochi",

            "trivandrum": "thiruvananthapuram",

            "aurangabad": "chhatrapati sambhajinagar",

            "port blair": "sri vijaya puram"
        }
        
    def normalize(self,city:str | None) ->str | None:
        print(city)
        
        if not city:
            return None
        
        normalized=unicodedata.normalize(
            "NFKC",
            city
        )
        print(normalized)
        normalized =" ".join(
            normalized.casefold().split()
        )
        
        print(normalized)  
        
        return self._aliases.get(normalized,normalized)  
        
        
normalizer = CityNormalizer()



print(normalizer.normalize("mumbai"))        