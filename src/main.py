from infrastructure import Lane, LightState
from strategies import AdaptiveStrategy
from vehicles import Bus, Car, EmergencyVehicle


def main() -> None:
    lanes = {direction: Lane(direction) for direction in ("N", "E", "S", "W")}
    strategy = AdaptiveStrategy(min_green_time=2)

    lanes["N"].add_vehicle(Car("C1", "N"))
    lanes["N"].add_vehicle(Car("C2", "N"))
    lanes["E"].add_vehicle(Bus("B1", "E"))
    lanes["S"].add_vehicle(EmergencyVehicle("E1", "S"))

    print(f"=== Symulator Skrzyżowania v0.1.2 | Strategia: {strategy.name} ===\n")

    for second in range(1, 9):
        green_dir = strategy.select_green_direction(lanes)

        for direction, lane in lanes.items():
            target_state = LightState.GREEN if direction == green_dir else LightState.RED
            if lane.traffic_light.state != target_state:
                lane.traffic_light.set_state(target_state)

        released = lanes[green_dir].release_vehicle()
        for lane in lanes.values():
            lane.tick()

        print(f"[{second}s] Zielone: {green_dir} | Przejechał: {released or 'brak'}")

    print("\nSymulacja zakończona.")
    input("Naciśnij Enter, aby zamknąć program...")


if __name__ == "__main__":
    main()