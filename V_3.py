import json
from collections import defaultdict

class BaseFlight:
    '''базовый класс для общих атрибутов рейса'''

    def __init__(self, flight_uuid: str, airline: str):
        self._flight_uuid = flight_uuid
        self.airline = airline

    @property
    def flight_uuid(self) -> str:
        return self._flight_uuid

class Flight(BaseFlight):

    def __init__(
        self,
        flight_uuid: str,
        airline: str,
        origin: str,
        destination: str,
        passengers: int,
        delay: float,
    ):
        super().__init__(flight_uuid, airline)
        self.origin = origin
        self.destination = destination
        self.passengers = passengers
        self.delay = delay

    def __str__(self) -> str:
        '''возвращает строку с описанием рейса'''
        return (
            f"рейс {self._flight_uuid} ({self.airline}): "
            f"{self.origin} => {self.destination}, "
            f"пассажиров: {self.passengers}, задержка: {self.delay} мин."
        )

    def __eq__(self, other) -> bool:
        '''сравниеваем два рейса по flight_uuid'''
        if not isinstance(other, Flight):
            return False
        return self._flight_uuid == other._flight_uuid

def load_data(filepath: str) -> list:
    '''чтение JSON-файла с обработкой ошибок'''
    try:
        with open(filepath, "r", encoding="utf-8") as file:
            data = json.load(file)
            return data if isinstance(data, list) else data.get("flights", [])
    except FileNotFoundError:
        print(f"ошибка: файл {filepath} не найден.")
        return []
    except json.JSONDecodeError:
        print(f"ошибка: некорректный JSON в файле {filepath}.")
        return []

def create_flights(raw_flights: list) -> list:
    '''преобразование словарей в объекты Flight с обработкой KeyError через .get().'''
    flights = []
    for item in raw_flights:
        try:
            flight = Flight(
                flight_uuid=item["flight_uuid"],
                airline=item["airline"],
                origin=item["origin"],
                destination=item["destination"],
                passengers=int(item.get("passengers", 0)),
                delay=float(item.get("delay", 0.0)),
            )
            flights.append(flight)
        except KeyError as e:
            print(f"Ошибка: отсутствует ключ {e} в данных рейса. Пропущено.")
    return flights

def count_flights_by_airline(flights: list) -> dict:
    '''1. количество рейсов по каждой авиакомпании'''
    '''считаем сколько рейсов у каждой авиакомпании и возвращаем словарь'''
    counts = defaultdict(int)
    for flight in flights:
        counts[flight.airline] += 1
    return dict(counts)

def average_delay_by_airline(flights: list) -> dict:
    '''2. среднее время задержки по авиакомпании'''
    delay_sum = defaultdict(float)
    counts = defaultdict(int)

    for flight in flights:
        delay_sum[flight.airline] += flight.delay
        counts[flight.airline] += 1

    '''делим сумму на количество и округляем до двух знаков  через round'''
    return {
        airline: round(delay_sum[airline] / counts[airline], 2)
        for airline in delay_sum
    }

def find_best_route(flights: list) -> str:
    '''3. маршрут с наибольшим суммарным числом пассажиров'''
    route_passengers = defaultdict(int)
    for flight in flights:
        route = f"{flight.origin} => {flight.destination}"
        route_passengers[route] += flight.passengers

    if not route_passengers:
        return ""
    return max(route_passengers, key=route_passengers.get)

def find_max_delay_flights(flights: list) -> list:
    '''4. рейс с наибольшей задержкой'''
    if not flights:
        return []
    max_delay = max(flight.delay for flight in flights)
    return [str(flight) for flight in flights if flight.delay == max_delay]

def save_result(result: dict, filepath: str) -> None:
    '''запись результата в JSON с utf-8, ensure_ascii=False и indent, чтоб русский текст не норм отображался'''
    try:
        with open(filepath, "w", encoding="utf-8") as file:
            json.dump(result, file, ensure_ascii=False, indent=4)
    '''на всякий случай'''
    except OSError as e:
        print(f"ошибка записи файла: {e}")

def main() -> None:
    '''главная функция программы'''
    input_file = "V_3_data.json"
    output_file = "result.json"

    raw_data = load_data(input_file)
    flights = create_flights(raw_data)

    result = {
        "flights_count_by_airline": count_flights_by_airline(flights),
        "average_delay_by_airline": average_delay_by_airline(flights),
        "best_route_by_passengers": find_best_route(flights),
        "max_delay_flights": find_max_delay_flights(flights),
    }

    save_result(result, output_file)
    print(f"готово. результат записан в {output_file}")

if __name__ == "__main__":
    main()
