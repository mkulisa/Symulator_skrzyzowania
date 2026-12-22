import pytest
from exceptions import InvalidDirectionError
from infrastructure import Lane, LightState, TrafficLight
from vehicles import Bus, Car, EmergencyVehicle


def test_traffic_light_state_and_timer():
    light = TrafficLight("n")
    assert light.direction == "N"
    assert light.state == LightState.RED
    assert not light.is_green

    light.tick()
    light.tick()
    assert light.timer == 2

    light.set_state(LightState.GREEN)
    assert light.is_green
    assert light.timer == 0


def test_lane_queue_and_release_logic():
    lane = Lane("E")
    car = Car("C1", "E")
    bus = Bus("B1", "E")

    lane.add_vehicle(car)
    lane.add_vehicle(bus)
    assert lane.queue_length == 2

    # Na czerwonym świetle pojazd nie może opuścić pasa
    assert lane.release_vehicle() is None
    assert lane.queue_length == 2

    # Po zmianie na zielone wyjeżdża pierwszy pojazd (FIFO)
    lane.traffic_light.set_state(LightState.GREEN)
    released = lane.release_vehicle()
    assert released is car
    assert lane.queue_length == 1


def test_lane_tick_and_emergency_detection():
    lane = Lane("S")
    lane.add_vehicle(Car("C1", "S"))
    assert not lane.has_emergency_vehicle

    lane.add_vehicle(EmergencyVehicle("E1", "S"))
    assert lane.has_emergency_vehicle

    lane.tick()
    assert lane.total_waiting_time == 2
    assert lane.traffic_light.timer == 1


def test_lane_rejects_wrong_direction():
    lane = Lane("N")
    car_south = Car("C1", "S")

    with pytest.raises(InvalidDirectionError):
        lane.add_vehicle(car_south)

def test_lane_and_light_direction_are_read_only():
    lane = Lane("N")
    with pytest.raises(AttributeError):
        lane.direction = "S"
    with pytest.raises(AttributeError):
        lane.traffic_light.direction = "S"
    with pytest.raises(AttributeError):
        lane.traffic_light.state = LightState.GREEN
