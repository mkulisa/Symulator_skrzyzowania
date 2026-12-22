from abc import ABC, abstractmethod
from infrastructure import Lane

class TrafficStrategy(ABC):
    """Abstrakcyjna klasa reprezentująca strategię sterowania ruchem"""
    @property
    @abstractmethod
    def name(self)->str:
        """Zwraca nazwę strategii"""

    @abstractmethod
    def select_green_direction(self,lanes:dict[str,Lane])->str:
        """Wybiera kierunek, który powinien dostać zielone światło"""

class FixedTimeStrategy(TrafficStrategy):
    """Strategia sterowania ruchem o stałym czasie"""
    DIRECTIONS_ORDER = ("N", "E", "S", "W")
    def __init__(self,green_duration:int=5)->None:
        if green_duration <= 0:
            raise ValueError("Czas trwania zielonego światła musi być większy od zera")
        self._green_duration=green_duration
        self._current_index=0

    @property
    def green_duration(self)->int:
        return self._green_duration

    @property
    def name(self)->str:
        return f"Stałoczasowa ({self._green_duration}s)"

    def select_green_direction(self,lanes:dict[str,Lane])->str:
        current_direction=self.DIRECTIONS_ORDER[self._current_index]
        current_lane=lanes[current_direction]
        if (current_lane.traffic_light.timer >= self._green_duration and current_lane.traffic_light.is_green):
            self._current_index=(self._current_index+1)%len(self.DIRECTIONS_ORDER)
        return self.DIRECTIONS_ORDER[self._current_index]


class AdaptiveStrategy(TrafficStrategy):
    """Strategia sterowania ruchem adaptacyjna"""
    def __init__(self,min_green_time:int=3)->None:
        if min_green_time <= 0:
            raise ValueError("Minimalny czas trwania zielonego światła musi być większy od zera")
        self._min_green_time=min_green_time

    @property
    def min_green_time(self)->int:
        return self._min_green_time

    @property
    def name(self)->str:
        return f"Adaptacyjna (min {self._min_green_time}s)"
    def select_green_direction(self,lanes:dict[str,Lane])->str:
        # Najwiekszy priorytet ma pas z pojazdem uprzywilejowanym
        for direction, lane in lanes.items():
            if lane.has_emergency_vehicle:
                return direction
        for direction, lane in lanes.items():
            if lane.traffic_light.is_green and lane.traffic_light.timer < self._min_green_time and not lane.is_empty:
                return direction    
        best_lane = max(lanes.values(),key=lambda lane: (lane.total_waiting_time, lane.queue_length),)
        return best_lane.direction
    
    
            
 