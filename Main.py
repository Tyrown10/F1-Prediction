import stats
import graphs
import Base_line_starting_Grid
## Main menu for the program
def main_menu():
    print("\n==================================================")
    print("Welcome to the F1 Top-5 Finishes Analysis Program!")
    print("==================================================")

    print("1. Driver Statistics")
    print("2. Team Statistics")
    print("3. Circuit Statistics")
    print("4. Starting Grid Statistics")
    print("5. Driver consistency")
    print("6. DNF Analysis")
    print("7. Model performance")
    print("8. Race Prediction")
    print("9. Exit")

#User Selects an option from the main menu
while True:
    main_menu()
    choice = input("\nSelect an option (1-9):")
    if choice == "1":
            print("\nDRIVER STATISTICS:")
            print(stats.driver_results.to_string())
    elif choice == "2":
            print("\nTEAM STATISTICS:")
            print(stats.top5_by_team.round(2))
    elif choice == "3":
            print("\nCIRCUIT STATISTICS:")
            print(stats.track_grid.round(2))
    elif choice == "4":
            print("\nSTARTING GRID STATISTICS:")
            print(stats.top5_by_grid.round(2))
    elif choice == "5":
            print("\nDRIVER CONSISTENCY:")
            print(stats.driver_consistency.round(2))
    elif choice == "6":
            print("\nDRIVER DNF STATISTICS:")
            print(stats.driver_dnf.round(2))

            print("\nTEAM DNF STATISTICS:")
            print(stats.team_dnf.round(2))
    elif choice == "7":
            print("\nMODEL PERFORMANCE:")
            print(f"Model Accuracy: "
            f"{Base_line_starting_Grid.accuracy:.2%}")
    elif choice == "8":
            print("\nRace prediction coming soon.")
    elif choice == "9":
            print("\nThank you for using F1 Prediction!")
            break
    else:
        print("Invalid choice. Please select a valid option (1-9).")
print("\nMAIN PROGRAM LOADED SUCCESSFULLY")