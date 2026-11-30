from vehicles import  Car, Bus, EmergencyVehicle

def main():
    pojazdy=[Car("C1", "N"), Bus("B1", "E"), EmergencyVehicle("E1", "S")]
    print("Symulator skrzyżowania - test pojazdów:")
    for pojazd in pojazdy:
        for _ in range(3):
            pojazd.tick()
        print(f"Po 3 sekundach: {pojazd}")
    


if __name__ == "__main__":
    main()