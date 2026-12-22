import pytest
from infrastructure import Lane, LightState
from strategies import AdaptiveStrategy, FixedTimeStrategy, TrafficStrategy
from vehicles import Car, EmergencyVehicle


def make_lanes() -> dict[str, Lane]:
    """Tworzy cztery puste pasy ruchu, wszystkie z czerwonym światłem."""
    return {d: Lane(d) for d in ("N", "E", "S", "W")}


def apply_green(lanes: dict[str, Lane], green_dir: str) -> None:
    """Daje zielone wybranemu pasowi, a pozostałym czerwone (tak jak main.py)."""
    for direction, lane in lanes.items():
        target = LightState.GREEN if direction == green_dir else LightState.RED
        lane.traffic_light.set_state(target)


def test_traffic_strategy_cannot_be_instantiated():
    with pytest.raises(TypeError):
        TrafficStrategy()


@pytest.mark.parametrize("strategy", [FixedTimeStrategy(), AdaptiveStrategy()])
def test_every_strategy_returns_valid_direction(strategy):
    lanes = make_lanes()
    assert isinstance(strategy, TrafficStrategy)
    assert strategy.select_green_direction(lanes) in lanes




def test_fixed_starts_with_north():
    strategy = FixedTimeStrategy()
    assert strategy.select_green_direction(make_lanes()) == "N"


def test_fixed_keeps_green_before_time_passes():
    strategy = FixedTimeStrategy(green_duration=3)
    lanes = make_lanes()
    apply_green(lanes, "N")
    lanes["N"].tick()
    lanes["N"].tick()
    assert strategy.select_green_direction(lanes) == "N"


def test_fixed_switches_after_duration():
    strategy = FixedTimeStrategy(green_duration=3)
    lanes = make_lanes()
    apply_green(lanes, "N")
    for _ in range(3):
        lanes["N"].tick()
    assert strategy.select_green_direction(lanes) == "E"


def test_fixed_full_cycle_wraps_to_north():
    strategy = FixedTimeStrategy(green_duration=2)
    lanes = make_lanes()
    current = strategy.select_green_direction(lanes)
    assert current == "N"

    for expected in ["E", "S", "W", "N"]:
        apply_green(lanes, current)
        for _ in range(2):
            lanes[current].tick()
        current = strategy.select_green_direction(lanes)
        assert current == expected


def test_fixed_ignores_queues():
    """Strategia stałoczasowa nie patrzy na korki ani na karetki."""
    strategy = FixedTimeStrategy(green_duration=5)
    lanes = make_lanes()
    lanes["S"].add_vehicle(EmergencyVehicle("E1", "S"))
    lanes["E"].add_vehicle(Car("C1", "E"))
    assert strategy.select_green_direction(lanes) == "N"


@pytest.mark.parametrize("duration", [0, -1])
def test_fixed_invalid_duration(duration):
    with pytest.raises(ValueError):
        FixedTimeStrategy(duration)


def test_fixed_name():
    assert FixedTimeStrategy(5).name == "Stałoczasowa (5s)"



def test_adaptive_emergency_has_priority():
    strategy = AdaptiveStrategy()
    lanes = make_lanes()
    for i in range(3):
        lanes["N"].add_vehicle(Car(f"C{i}", "N"))
    for _ in range(5):
        lanes["N"].tick()
    lanes["S"].add_vehicle(EmergencyVehicle("E1", "S"))

    assert strategy.select_green_direction(lanes) == "S"


def test_adaptive_emergency_beats_min_green_time():
    strategy = AdaptiveStrategy(min_green_time=3)
    lanes = make_lanes()
    lanes["N"].add_vehicle(Car("C1", "N"))
    apply_green(lanes, "N")  # N świeci dopiero 0 s, czyli mniej niż minimum
    lanes["W"].add_vehicle(EmergencyVehicle("E1", "W"))

    assert strategy.select_green_direction(lanes) == "W"


def test_adaptive_longest_waiting_wins():
    strategy = AdaptiveStrategy()
    lanes = make_lanes()
    lanes["N"].add_vehicle(Car("C1", "N"))
    lanes["E"].add_vehicle(Car("C2", "E"))
    for _ in range(3):
        lanes["E"].tick()

    assert strategy.select_green_direction(lanes) == "E"


def test_adaptive_tie_longer_queue_wins():
    strategy = AdaptiveStrategy()
    lanes = make_lanes()
    lanes["N"].add_vehicle(Car("C1", "N"))
    for i in range(3):
        lanes["E"].add_vehicle(Car(f"C{i + 2}", "E"))

    assert strategy.select_green_direction(lanes) == "E"


def test_adaptive_keeps_green_for_min_time():
    strategy = AdaptiveStrategy(min_green_time=3)
    lanes = make_lanes()
    lanes["E"].add_vehicle(Car("C1", "E"))
    for _ in range(5):
        lanes["E"].tick()

    lanes["N"].add_vehicle(Car("C2", "N"))
    apply_green(lanes, "N")  # licznik N startuje od 0

    assert strategy.select_green_direction(lanes) == "N"


def test_adaptive_releases_green_after_min_time():
    strategy = AdaptiveStrategy(min_green_time=3)
    lanes = make_lanes()
    lanes["E"].add_vehicle(Car("C1", "E"))
    for _ in range(5):
        lanes["E"].tick()

    lanes["N"].add_vehicle(Car("C2", "N"))
    apply_green(lanes, "N")
    for _ in range(3):
        lanes["N"].tick()

    # N świeci już 3 s, a na E czeka się dłużej (5 s > 3 s)
    assert strategy.select_green_direction(lanes) == "E"


def test_adaptive_empty_green_lane_not_held():
    strategy = AdaptiveStrategy(min_green_time=3)
    lanes = make_lanes()
    apply_green(lanes, "N")  # N ma zielone, ale nikt na nim nie stoi
    lanes["E"].add_vehicle(Car("C1", "E"))

    assert strategy.select_green_direction(lanes) == "E"


@pytest.mark.parametrize("min_time", [0, -2])
def test_adaptive_invalid_min_time(min_time):
    with pytest.raises(ValueError):
        AdaptiveStrategy(min_time)


def test_adaptive_name():
    assert AdaptiveStrategy(3).name == "Adaptacyjna (min 3s)"


def test_strategy_settings_are_read_only():
    fixed = FixedTimeStrategy(5)
    adaptive = AdaptiveStrategy(3)
    with pytest.raises(AttributeError):
        fixed.green_duration = 100
    with pytest.raises(AttributeError):
        adaptive.min_green_time = 100
