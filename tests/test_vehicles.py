import pytest
from exceptions import InvalidVehicleDataError
from exceptions import InvalidDirectionError
from vehicles import Bus, Car, EmergencyVehicle

def test_vehicle_creation_and_tick():
    car = Car("C1", "n")
    assert car.vehicle_id == "C1"
    assert car.direction == "N"
    assert car.waiting_time == 0
    car.tick()
    car.tick()
    assert car.waiting_time == 2
def test_vehicle_priorities_and_symbols():
    car = Car("C1", "N")
    bus = Bus("B1", "E")
    ambulance = EmergencyVehicle("E1", "S")
    assert car.priority < bus.priority < ambulance.priority
    assert car.symbol == "Auto"
    assert bus.symbol == "Bus"
    assert ambulance.symbol == "Ambulans"
def test_invalid_vehicle_data_raises_exception():
    with pytest.raises(InvalidVehicleDataError):
        Car("", "N")

    with pytest.raises(InvalidDirectionError):
        Bus("B1", "   ")

def test_vehicle_string():
    bus = Bus("B1", "W")
    bus.tick()
    assert str(bus) == "[Bus:B1 | czekanie: 1s]"

def test_vehicle_fields_are_read_only():
    car = Car("C1", "N")
    with pytest.raises(AttributeError):
        car.direction = "S"
    with pytest.raises(AttributeError):
        car.vehicle_id = "X"
    with pytest.raises(AttributeError):
        car.waiting_time = 100
