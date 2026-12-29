from interfaces.airport_repository import (
    IAirportrepository
)
from pathlib import Path
import csv


from models.airport import Airport


class DictionaryAirportRepository(
    IAirportrepository
):
    def __init__(self,file_path:str | Path |None =None,scheduled_only:bool = True):
        base_dir=Path(__file__).resolve().parents[1]
        self._file_path=(Path(file_path) if file_path else base_dir / "data" / "airports.csv")
        
        self._schedule_only=scheduled_only
        
        self._airports:dict[str,Airport]={}
        
        self._load_airports()
        
    def _load_airports(self):
        if not self._file_path.exists():
            raise FileNotFoundError(
                f"Airport dataset not found:"
                f"{self._file_path}"
            )    
        
        with open (self._file_path,mode="r",encoding="utf-8-sig",newline="") as file:
            reader=csv.DictReader(file)
            for row in reader:
                # Only indian Airports
                if row["iso_country"]!="IN":
                    continue
                
        