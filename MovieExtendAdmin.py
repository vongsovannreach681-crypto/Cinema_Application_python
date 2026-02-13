import os
import json
import random
from datetime import datetime

class Movie:
    def __init__(self, id, name, showtimes, seats, price):
        self.id = id
        self.name = name
        self.showtimes = showtimes
        self.seats = seats  # Dictionary of showtime to seat availability
        self.price = price

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'showtimes': self.showtimes,
            'seats': self.seats,
            'price': self.price
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            data['id'],
            data['name'],
            data['showtimes'],
            data['seats'],
            data['price']
        )

class Ticket:
    def __init__(self, ticket_id, movie_id, movie_name, showtime, seat, price, booking_time):
        self.ticket_id = ticket_id
        self.movie_id = movie_id
        self.movie_name = movie_name
        self.showtime = showtime
        self.seat = seat
        self.price = price
        self.booking_time = booking_time

    def to_dict(self):
        return {
            'ticket_id': self.ticket_id,
            'movie_id': self.movie_id,
            'movie_name': self.movie_name,
            'showtime': self.showtime,
            'seat': self.seat,
            'price': self.price,
            'booking_time': self.booking_time
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            data['ticket_id'],
            data['movie_id'],
            data['movie_name'],
            data['showtime'],
            data['seat'],
            data['price'],
            data['booking_time']
        )

class CinemaBookingSystem:
    def __init__(self):
        self.movies = []
        self.tickets = []
        self.load_data()

    def load_data(self):
        # Load movies
        if os.path.exists('movies.json'):
            try:
                with open('movies.json', 'r') as f:
                    movies_data = json.load(f)
                    if isinstance(movies_data, list):
                        self.movies = [Movie.from_dict(movie) for movie in movies_data]
            except (json.JSONDecodeError, FileNotFoundError):
                self.movies = []

        # Load tickets
        if os.path.exists('tickets.json'):
            try:
                with open('tickets.json', 'r') as f:
                    tickets_data = json.load(f)
                    if isinstance(tickets_data, list):
                        self.tickets = [Ticket.from_dict(ticket) for ticket in tickets_data]
            except (json.JSONDecodeError, FileNotFoundError):
                self.tickets = []

    def save_data(self):
        # Save movies
        with open('movies.json', 'w') as f:
            movies_data = [movie.to_dict() for movie in self.movies]
            json.dump(movies_data, f, indent=4)

        # Save tickets
        with open('tickets.json', 'w') as f:
            tickets_data = [ticket.to_dict() for ticket in self.tickets]
            json.dump(tickets_data, f, indent=4)

    def view_movies(self):
        print("\n=== Available Movies ===")
        if not self.movies:
            print("No movies available.")
            return
            
        for movie in self.movies:
            print(f"\nID: {movie.id}")
            print(f"Name: {movie.name}")
            print("Showtimes:")
            for i, showtime in enumerate(movie.showtimes, 1):
                print(f"{i}. {showtime}")
            print(f"Price: ${movie.price}")

    def book_ticket(self):
        self.view_movies()
        if not self.movies:
            print("No movies available for booking.")
            return

        try:
            movie_id = int(input("\nEnter movie ID you want to book: "))
            selected_movie = next((m for m in self.movies if m.id == movie_id), None)
            
            if not selected_movie:
                print("Invalid movie ID!")
                return

            print("\nAvailable showtimes:")
            for i, showtime in enumerate(selected_movie.showtimes, 1):
                print(f"{i}. {showtime}")
            
            showtime_idx = int(input("Select showtime (number): ")) - 1
            if showtime_idx < 0 or showtime_idx >= len(selected_movie.showtimes):
                print("Invalid showtime selection!")
                return

            selected_showtime = selected_movie.showtimes[showtime_idx]

            # Display seat map
            print("\n=== Seat Map ===")
            print("    1  2  3  4  5  6  7  8")
            for row in ['A', 'B', 'C', 'D', 'E']:
                print(row, end="  ")
                for col in range(1, 9):
                    seat = f"{row}{col}"
                    if seat in selected_movie.seats.get(selected_showtime, []):
                        print("🟩", end=" ")
                    else:
                        print("🟥", end=" ")
                print()
            print("   =======================")
            print("           Screen         ")
            print("   =======================")

            # Select seat
            while True:
                seat = input("Enter seat (e.g., A1): ").upper()
                if len(seat) != 2 or not seat[0] in ['A', 'B', 'C', 'D', 'E'] or not seat[1].isdigit() or int(seat[1]) < 1 or int(seat[1]) > 8:
                    print("Invalid seat! Please enter a valid seat (A1-E8).")
                    continue
                
                if seat in selected_movie.seats.get(selected_showtime, []):
                    break
                else:
                    print("Seat already booked! Please choose another seat.")

            # Payment QR (simulated)
            print("\n=== Payment ===")
            print("Please scan the QR code to pay:")
            print("┌─────────────────┐")
            print("│   QR CODE HERE  │")
            print("└─────────────────┘")
            print(f"Amount: ${selected_movie.price}")
            input("Press Enter after payment is done...")

            # Generate ticket
            ticket_id = random.randint(1000, 9999)
            booking_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            new_ticket = Ticket(
                ticket_id,
                selected_movie.id,
                selected_movie.name,
                selected_showtime,
                seat,
                selected_movie.price,
                booking_time
            )
            self.tickets.append(new_ticket)

            # Update seat availability
            if selected_showtime in selected_movie.seats:
                selected_movie.seats[selected_showtime].remove(seat)
            else:
                selected_movie.seats[selected_showtime] = [s for s in selected_movie.seats.get(selected_showtime, []) if s != seat]

            # Save data
            self.save_data()

            # Show receipt
            print("\n=== Booking Receipt ===")
            print(f"Ticket ID: {ticket_id}")
            print(f"Movie: {selected_movie.name}")
            print(f"Showtime: {selected_showtime}")
            print(f"Seat: {seat}")
            print(f"Price: ${selected_movie.price}")
            print(f"Booking Time: {booking_time}")
            print("Thank you for your booking!")

        except ValueError:
            print("Invalid input! Please enter a number.")


    def view_ticket(self):
        try:
            ticket_id = int(input("Enter your ticket ID: "))
            ticket = next((t for t in self.tickets if t.ticket_id == ticket_id), None)
            
            if ticket:
                print("\n=== Ticket Receipt ===")
                print(f"Ticket ID: {ticket.ticket_id}")
                print(f"Movie: {ticket.movie_name}")
                print(f"Showtime: {ticket.showtime}")
                print(f"Seat: {ticket.seat}")
                print(f"Price: ${ticket.price}")
                print(f"Booking Time: {ticket.booking_time}")
            else:
                print("Ticket not found!")
        except ValueError:
            print("Invalid ticket ID!")


    def admin_panel(self):
        password = input("Enter admin password: ")
        if password != "123":
            print("Incorrect password!")
            return

        while True:
            print("\n=== Admin Panel ===")
            print("1. View Movies")
            print("2. Add Movie")
            print("3. Delete Movie")
            print("4. Back to Main Menu")
            
            choice = input("Enter your choice: ")
            
            if choice == "1":
                self.view_movies()
            elif choice == "2":
                self.add_movie()
            elif choice == "3":
                self.delete_movie()
            elif choice == "4":
                break
            else:
                print("Invalid choice!")


    def add_movie(self):
        name = input("Enter movie name: ")
        
        # Auto-generate ID
        if self.movies:
            new_id = max(movie.id for movie in self.movies) + 1
        else:
            new_id = 1

        # Add showtimes
        showtimes = []
        print("\nAdd showtimes (enter 'done' when finished):")
        while True:
            showtime = input("Enter showtime (e.g., 2023-12-25 14:00): ")
            if showtime.lower() == 'done':
                if not showtimes:
                    print("Please add at least one showtime!")
                    continue
                break
            showtimes.append(showtime)

        # Set price
        while True:
            try:
                price = float(input("Enter ticket price: "))
                break
            except ValueError:
                print("Invalid price! Please enter a number.")

        # Initialize seats for each showtime
        seats = {}
        for showtime in showtimes:
            seats[showtime] = [f"{row}{col}" for row in ['A', 'B', 'C', 'D', 'E'] for col in range(1, 9)]

        # Create and add movie
        new_movie = Movie(new_id, name, showtimes, seats, price)
        self.movies.append(new_movie)
        self.save_data()
        print(f"Movie '{name}' added successfully with ID {new_id}!")

    def delete_movie(self):
        self.view_movies()
        if not self.movies:
            return

        try:
            movie_id = int(input("\nEnter movie ID to delete: "))
            movie = next((m for m in self.movies if m.id == movie_id), None)
            
            if movie:
                self.movies.remove(movie)
                # Also remove associated tickets
                self.tickets = [t for t in self.tickets if t.movie_id != movie_id]
                self.save_data()
                print(f"Movie '{movie.name}' deleted successfully!")
            else:
                print("Movie not found!")
        except ValueError:
            print("Invalid input! Please enter a number.")



def main():
    system = CinemaBookingSystem()
    
    while True:
        print("\n=== Cinema Ticket Booking System ===")
        print("1. View Movies")
        print("2. Book Ticket")
        print("3. View Ticket")
        print("4. Admin Panel")
        print("5. Exit")
        
        choice = input("Enter your choice: ")
        
        if choice == "1":
            system.view_movies()
        elif choice == "2":
            system.book_ticket()
        elif choice == "3":
            system.view_ticket()
        elif choice == "4":
            system.admin_panel()
        elif choice == "5":
            print("Thank you for using our system!")
            break
        else:
            print("Invalid choice!")

if __name__ == "__main__":
    main()