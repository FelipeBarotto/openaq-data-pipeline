import os
import requests
import pandas as pd
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

class OpenAQClient:
    def __init__(self):
        # Volvemos a la v3 definitiva
        self.base_url = "https://api.openaq.org/v3"
        self.api_key = os.getenv("OPENAQ_API_KEY")

        if not self.api_key:
            raise ValueError("ALERTA: No se encontró OPENAQ_API_KEY. Revisá tu archivo .env")

        self.headers = {
            "X-API-Key": self.api_key
        }

    def fetch_locations(self, country_id: int = 6, limit: int = 1000):
        """
        Extrae las estaciones de medición (Locations) para un país.
        En v3, Argentina tiene el countries_id = 6.
        """
        endpoint = f"{self.base_url}/locations"
        
        params = {
            "countries_id": country_id,
            "limit": limit,
            "page": 1
        }
        
        all_results = []
        print(f"[{datetime.now()}] Iniciando extracción de Dimensiones (Locations) para el país ID {country_id}...")
        
        try:
            while True:
                response = requests.get(
                    endpoint, 
                    params=params, 
                    headers=self.headers, 
                    timeout=30
                )
                response.raise_for_status()
                
                data = response.json()
                results = data.get("results", [])
                
                if not results:
                    break
                    
                all_results.extend(results)
                print(f"Página {params['page']}: Se extrajeron {len(results)} locaciones.")
                
                # Si los resultados devueltos son menores al límite, llegamos al final
                if len(results) < limit:
                    break
                
                params["page"] += 1
                
            print(f"Extracción finalizada. Total de locaciones recuperadas: {len(all_results)}")
            return pd.DataFrame(all_results)
            
        except requests.exceptions.RequestException as e:
            print(f"Error crítico en la conexión con OpenAQ: {e}")
            raise e

if __name__ == "__main__":
    client = OpenAQClient()
    # Extraemos las estaciones de Argentina (countries_id = 6)
    df_locations = client.fetch_locations(country_id=6)
    
    if not df_locations.empty:
        print("\nPrimeras 3 filas de nuestras locaciones (Futura dim_locations):")
        print(df_locations.head(3))