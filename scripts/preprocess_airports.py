import csv
import json

from pathlib import Path

BASE_DIR=Path(__file__).resolve().parents[1]

INPUT_FILE = BASE_DIR / "data" / "airports.csv"

OUTPUT_FILE = BASE_DIR / "data" / "indian_airports.json"


AIRPORT_OVERRIDES = {

    "GOI": {
        "city": "Goa",
        "area": "Dabolim"
    },

    "GOX": {
        "city": "Goa",
        "area": "Mopa"
    },

    "VNS": {
        "city": "Varanasi",
        "area": "Babatpur"
    },

    "LKO": {
        "city": "Lucknow",
        "area": "Amausi"
    },

    "KNU": {
        "city": "Kanpur",
        "area": "Chakeri"
    },

    "BEK": {
        "city": "Bareilly",
        "area": "Izatnagar"
    },

    "NMI": {
        "city": "Navi Mumbai",
        "area": "Ulwe"
    },

    "DXN": {
        "city": "Noida",
        "area": "Jewar"
    }
}


def preprocess_airports():
    
    airports={}
    
    with INPUT_FILE.open(
        "r",
        encoding="utf-8-sig",
        newline=""
        
    ) as file:
        reader=csv.DictReader(file)
        
        for row in reader:
            if row["iso_country"] !="IN":
                continue
            
            if row["type"] =="closed":
                continue
            
            code =row["iata_code"].strip().upper()
            
            if (len(code)!=3 or not code.isascii()  or not code.isalpha()):
                continue
            
            airport={
                "iata_code": code,

                "name": row["name"],

                "city": row["municipality"],

                "area": row["municipality"],

                "state": row["iso_region"],

                "country": "India",

                "latitude": float(
                    row["latitude_deg"]
                ),

                "longitude": float(
                    row["longitude_deg"]
                ),

                "scheduled_service": (
                    row["scheduled_service"] == "yes"
                )
            }
            
            airport.update(AIRPORT_OVERRIDES.get(code,{}))
            
            airports[code]=airport
            
    with OUTPUT_FILE.open(
        "w",
        encoding="utf-8",
        
    )   as file:
        
        json.dump(
            airports,
            file,
            indent=2,
            ensure_ascii=False
        )
    
    print(
        f"Generated {len(airports)} airport records"
    )
    
if __name__ == "__main__":

    preprocess_airports()    
              

            