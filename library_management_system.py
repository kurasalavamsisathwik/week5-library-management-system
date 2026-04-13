# this was my fifth week task
# this program is developed to manage books and members in library 
import json
from datetime import datetime, timedelta

# -------------------- Book Class --------------------
class Book:
    def __init__(self, title, author, isbn, year):
        self.title = title
        self.author = author
        self.isbn = isbn
        self.year = year
        self.available = True

    def check_out(self):
        if self.available:
            self.available = False
            return True
        return False

    def return_book(self):
        self.available = True

    def __str__(self):
        status = "Available" if self.available else "Checked Out"
        return f"{self.title} by {self.author} ({self.year}) | ISBN: {self.isbn} | {status}"


# -------------------- Member Class --------------------
class Member:
    MAX_BOOKS = 5

    def __init__(self, name, member_id):
        self.name = name
        self.member_id = member_id
        self.borrowed_books = {}  # isbn -> due_date

    def borrow_book(self, isbn):
        if len(self.borrowed_books) >= Member.MAX_BOOKS:
            return False
        due_date = datetime.now() + timedelta(days=14)
        self.borrowed_books[isbn] = due_date.strftime("%Y-%m-%d")
        return True

    def return_book(self, isbn):
        return self.borrowed_books.pop(isbn, None)

    def __str__(self):
        return f"{self.name} (ID: {self.member_id}) - Borrowed: {len(self.borrowed_books)} books"


# -------------------- Library Class --------------------
class Library:
    def __init__(self):
        self.books = {}    # isbn -> Book
        self.members = {}  # member_id -> Member

    # ---------- Book Management ----------
    def add_book(self, book):
        self.books[book.isbn] = book

    def remove_book(self, isbn):
        return self.books.pop(isbn, None)

    def find_book(self, keyword):
        results = []
        for book in self.books.values():
            if (keyword.lower() in book.title.lower() or
                keyword.lower() in book.author.lower() or
                keyword == book.isbn):
                results.append(book)
        return results

    # ---------- Member Management ----------
    def register_member(self, member):
        self.members[member.member_id] = member

    def find_member(self, member_id):
        return self.members.get(member_id)

    # ---------- Borrow / Return ----------
    def borrow_book(self, member_id, isbn):
        member = self.find_member(member_id)
        book = self.books.get(isbn)

        if not member or not book:
            return "Member or Book not found"

        if not book.available:
            return "Book not available"

        if not member.borrow_book(isbn):
            return "Borrow limit reached"

        book.check_out()
        return "Book borrowed successfully"

    def return_book(self, member_id, isbn):
        member = self.find_member(member_id)
        book = self.books.get(isbn)

        if not member or not book:
            return "Member or Book not found"

        due_date_str = member.return_book(isbn)
        if not due_date_str:
            return "Book not borrowed by this member"

        book.return_book()

        # Overdue calculation
        due_date = datetime.strptime(due_date_str, "%Y-%m-%d")
        overdue_days = (datetime.now() - due_date).days

        if overdue_days > 0:
            return f"Returned with {overdue_days} days overdue"
        return "Returned on time"

    # ---------- Statistics ----------
    def stats(self):
        total = len(self.books)
        available = sum(1 for b in self.books.values() if b.available)
        return f"Total: {total}, Available: {available}, Borrowed: {total - available}"

    # ---------- File Operations ----------
    def save_data(self):
        with open("books.json", "w") as f:
            json.dump([book.__dict__ for book in self.books.values()], f)

        with open("members.json", "w") as f:
            json.dump([member.__dict__ for member in self.members.values()], f)

    def load_data(self):
        try:
            with open("books.json", "r") as f:
                books = json.load(f)
                for b in books:
                    book = Book(b['title'], b['author'], b['isbn'], b['year'])
                    book.available = b['available']
                    self.books[book.isbn] = book
        except:
            pass

        try:
            with open("members.json", "r") as f:
                members = json.load(f)
                for m in members:
                    member = Member(m['name'], m['member_id'])
                    member.borrowed_books = m['borrowed_books']
                    self.members[member.member_id] = member
        except:
            pass


# -------------------- Menu System --------------------
def menu():
    lib = Library()
    lib.load_data()

    while True:
        print("\n📚 Library Menu")
        print("1. Add Book")
        print("2. Register Member")
        print("3. Search Book")
        print("4. Borrow Book")
        print("5. Return Book")
        print("6. View Stats")
        print("7. Exit")

        choice = input("Enter choice: ")

        if choice == "1":
            title = input("Title: ")
            author = input("Author: ")
            isbn = input("ISBN: ")
            year = input("Year: ")
            lib.add_book(Book(title, author, isbn, year))

        elif choice == "2":
            name = input("Name: ")
            member_id = input("Member ID: ")
            lib.register_member(Member(name, member_id))

        elif choice == "3":
            keyword = input("Search: ")
            results = lib.find_book(keyword)
            for b in results:
                print(b)

        elif choice == "4":
            mid = input("Member ID: ")
            isbn = input("ISBN: ")
            print(lib.borrow_book(mid, isbn))

        elif choice == "5":
            mid = input("Member ID: ")
            isbn = input("ISBN: ")
            print(lib.return_book(mid, isbn))

        elif choice == "6":
            print(lib.stats())

        elif choice == "7":
            lib.save_data()
            print("Data saved. Goodbye!")
            break

        else:
            print("Invalid choice")


# Run program
if __name__ == "__main__":
    menu()