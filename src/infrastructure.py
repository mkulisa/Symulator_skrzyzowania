from collections import deque
from enum import Enum
from exceptions import InvalidDirectionError
from vehicles import EmergencyVehicle,Vehicle

Valid_Directions={"N","S","E","W"}

class LightState(Enum):
    """Stany sygnalizagtora świetlnego"""
    RED="CZERWONE"
    GREEN="ZIELONE"
    YELLOW="ŻÓŁTE"

class TrafficLight:
    """Klasa reprezentująca sygnalizator świetlny"""
    def __init__(self, direction:str,initial_state:LightState=LightState.RED)->None:
        normalized = direction.strip().upper() if direction else ""
        if normalized not in Valid_Directions:
            raise InvalidDirectionError(f"Nieprawidłowy kierunek: {direction}")
        self._direction=normalized
        self._state=initial_state
        self._timer=0
    @property
    def direction(self)->str:
        return self._direction
    @property
    def state(self)->LightState:
        return self._state
    @property
    def timer(self)->int:
        return self._timer
    @property
    def is_green(self)->bool:
        return self.state==LightState.GREEN
    def set_state(self,new_state:LightState)->None:
        """Ustawia nowy stan sygnalizatora świetlnego"""
        if self._state != new_state:
            self._state=new_state
            self._timer=0

    def tick(self)->None:
        """Zwiększa licznik czasu o 1"""
        self._timer+=1
    def __str__(self)->str:
        return f"Sygnalizator {self.direction}: {self.state.value} (czas: {self.timer})"

class Lane:
    """Klasa reprezentująca pas ruchu"""
    def __init__(self,direction:str)->None:
        normalized = direction.strip().upper() if direction else ""
        if normalized not in Valid_Directions:
            raise InvalidDirectionError(f"Nieprawidłowy kierunek: {direction}")
        self._direction=normalized
        self._traffic_light=TrafficLight(self._direction)
        self._queue:deque[Vehicle]=deque()
    @property
    def direction(self)->str:
        return self._direction
    @property
    def traffic_light(self)->TrafficLight:
        return self._traffic_light
    @property
    def queue_length(self)->int:
        return len(self._queue)
    @property
    def is_empty(self)->bool:
        return len(self._queue)==0
    @property
    def has_emergency_vehicle(self)->bool:
        return any(isinstance(v,EmergencyVehicle) for v in self._queue)
    @property
    def total_waiting_time(self)->int:
        return sum(v.waiting_time for v in self._queue)

    def add_vehicle(self,vehicle:Vehicle)->None:
        """Dodaje pojazd do kolejki"""
        if vehicle.direction != self.direction:
            raise InvalidDirectionError(f"Pojazd o kierunku {vehicle.direction} nie pasuje do pasa {self.direction}")
        self._queue.append(vehicle)
    def release_vehicle(self)->Vehicle | None:
        """Wypuszcza pojazd z kolejki jeśli świeci się zielone światło"""
        if not self._traffic_light.is_green or self.is_empty:
            return None
        return self._queue.popleft()
    def tick(self)->None:
        """Zwiększa licznik czasu sygnalizatora świetlnego i wszystkich pojazdów w kolejce o 1"""
        self._traffic_light.tick()
        for vehicle in self._queue:
            vehicle.tick()
    def __str__(self)->str:
        vehicle_list=[str(v) for v in self._queue]
        return f"Pas {self.direction}: " + ", ".join(vehicle_list) if vehicle_list else f"Pas {self.direction}: brak pojazdów"
