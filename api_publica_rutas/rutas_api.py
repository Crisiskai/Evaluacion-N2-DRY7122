import requests
import urllib.parse

# Configuración de APIs gratuitas de OpenStreetMap y OSRM
GEOCODE_API = "https://nominatim.openstreetmap.org/search"
ROUTE_API = "http://router.project-osrm.org/route/v1/driving/"


def obtener_coords(direccion):
    """Convierte un nombre de lugar en coordenadas (lon, lat)."""
    headers = {
        "User-Agent": "MiAppDeRutas/1.0"
    }

    params = {
        "q": direccion,
        "format": "json",
        "limit": 1
    }

    response = requests.get(GEOCODE_API, params=params, headers=headers).json()

    if response:
        return response[0]["lon"], response[0]["lat"], response[0]["display_name"]

    return None


while True:
    orig = input("Ciudad de Origen: ")

    if orig.lower() in ["quit", "q"]:
        print("Programa finalizado.")
        break

    dest = input("Ciudad de Destino: ")

    if dest.lower() in ["quit", "q"]:
        print("Programa finalizado.")
        break

    # 1. Obtener coordenadas de origen y destino
    coords_orig = obtener_coords(orig)
    coords_dest = obtener_coords(dest)

    if not coords_orig or not coords_dest:
        print("\n**********************************************")
        print("Error: No se pudo encontrar una de las ubicaciones.")
        print("**********************************************\n")
        continue

    # 2. Solicitar la ruta a OSRM
    # Formato: lon,lat;lon,lat
    puntos = f"{coords_orig[0]},{coords_orig[1]};{coords_dest[0]},{coords_dest[1]}"

    # Pedimos steps=true para obtener las maniobras
    url_ruta = f"{ROUTE_API}{puntos}?overview=false&steps=true&alternatives=false"

    json_data = requests.get(url_ruta).json()

    if json_data.get("code") == "Ok":
        ruta = json_data["routes"][0]

        # OSRM entrega distancia en metros
        distancia_km = ruta["distance"] / 1000

        # OSRM entrega duración en segundos
        duracion_segundos = int(ruta["duration"])
        horas = duracion_segundos // 3600
        minutos = (duracion_segundos % 3600) // 60
        segundos = duracion_segundos % 60

        # Simulación de combustible: 0.08 litros por kilómetro
        fuel_used = distancia_km * 0.08

        print("\n=============================================")
        print(f"Directions from: {coords_orig[2]}")
        print(f"To: {coords_dest[2]}")
        print(f"Trip Duration: {horas} horas, {minutos} minutos y {segundos} segundos")
        print(f"Kilometers: {distancia_km:.2f} km")
        print(f"Fuel Used (Ltr): {fuel_used:.2f}")
        print("=============================================")

        # 3. Imprimir narrativa del viaje
        print("Narrativa del viaje:")

        for leg in ruta["legs"]:
            for step in leg["steps"]:
                maneuver = step.get("maneuver", {})

                # OSRM normalmente no trae "instruction", por eso armamos una narrativa básica
                maniobra = maneuver.get("instruction")

                if not maniobra:
                    m_type = maneuver.get("type", "proceder")
                    m_mod = maneuver.get("modifier", "")
                    maniobra = f"{m_type} {m_mod}".strip().capitalize()

                dist_step = step.get("distance", 0) / 1000
                print(f" - {maniobra} ({dist_step:.2f} km)")

        print("=============================================\n")

    else:
        status = json_data.get("code")
        print("**********************************************")
        print(f"Status Code: {status}; No se pudo calcular la ruta.")
        print("**********************************************\n")
