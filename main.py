import datetime
from enum import Enum




class User:
   def __init__(self, user_id, name):
       self.user_id = user_id
       self.name = name
       self.reservations = []


   def __str__(self): return f"{self.name} (ID: {self.user_id})"




class Student(User):
   def __init__(self, user_id, name, faculty):
       super().__init__(user_id, name)
       self.faculty = faculty




class Teacher(User):
   def __init__(self, user_id, name, department):
       super().__init__(user_id, name)
       self.department = department




class ReservationStatus(Enum):
   ACTIVE = "Активна"
   WAITLISTED = "У списку очікування"
   COMPLETED = "Завершено"




class Reservation:
   def __init__(self, user, book, due_date, status: ReservationStatus):
       self.user = user
       self.book = book
       self.due_date = due_date
       self.status = status




class Book:
   def __init__(self, title, author, total_copies):
       self.title = title
       self.author = author
       self.total_copies = total_copies
       self._available_copies = total_copies
       self.active_reservations = []


   def is_available(self):
       return self._available_copies > 0


   def reserve_copy(self):
       if self.is_available():
           self._available_copies -= 1
           return True
       return False


   def return_copy(self):
       if self._available_copies < self.total_copies:
           self._available_copies += 1


   def get_next_available_date(self):
       if not self.active_reservations:
           return datetime.date.today() + datetime.timedelta(days=1)


       earliest_due = min(r.due_date for r in self.active_reservations)
       return earliest_due + datetime.timedelta(days=1)




class NotificationService:
   def send_notification(self, user: User, message: str):
       print(f"[СПОВІЩЕННЯ для {user.name}]: {message}")




class Library:
   DEFAULT_RESERVATION_PERIOD_DAYS = 14


   def __init__(self, notification_service: NotificationService):
       self.books = {}
       self.users = {}
       self.all_reservations = []
       self.waitlist = {}
       self.notification_service = notification_service


   def add_book(self, title, author, total_copies):
       self.books[title] = Book(title, author, total_copies)


   def add_user(self, user_id, name, user_type='student'):
       if user_type == 'student':
           self.users[user_id] = Student(user_id, name, "Faculty")
       else:
           self.users[user_id] = Teacher(user_id, name, "Department")


   def reserve_book(self, user_id, book_title):
       user = self.users.get(user_id)
       book = self.books.get(book_title)


       if not user:
           print(f"ПОМИЛКА: Користувача {user_id} не знайдено.")
           return
       if not book:
           print(f"ПОМИЛКА: Книгу '{book_title}' не знайдено.")
           return


       if book.is_available():
           self._handle_successful_reservation(user, book)
       else:
           self._handle_waitlist(user, book)


   def _handle_successful_reservation(self, user: User, book: Book):


       book.reserve_copy()


       due_date = datetime.date.today() + datetime.timedelta(
           days=self.DEFAULT_RESERVATION_PERIOD_DAYS
       )


       reservation = Reservation(user, book, due_date, status=ReservationStatus.ACTIVE)


       self.all_reservations.append(reservation)
       user.reservations.append(reservation)
       book.active_reservations.append(reservation)


       self.notification_service.send_notification(
           user,
           f"Книгу '{book.title}' успішно заброньовано. Термін повернення: {due_date}"
       )
       print(f"УСПІХ: Книгу '{book.title}' заброньовано для {user.name}.")


   def _handle_waitlist(self, user: User, book: Book):
       next_available_date = book.get_next_available_date()


       if book.title not in self.waitlist:
           self.waitlist[book.title] = []
       self.waitlist[book.title].append(user)


       reservation = Reservation(user, book, None, status=ReservationStatus.WAITLISTED)


       self.all_reservations.append(reservation)
       user.reservations.append(reservation)


       self.notification_service.send_notification(
           user,
           f"Книга '{book.title}' недоступна. Вас додано до списку очікування. Очікувана дата: {next_available_date}"
       )
       print(f"INFO: {user.name} додано до списку очікування на '{book.title}'.")


notifier = NotificationService()
library = Library(notification_service=notifier)


library.add_book("1984", "Джордж Орвелл", 1)
library.add_book("Дюна", "Френк Герберт", 2)
library.add_user("s1", "Іван Петров", "student")
library.add_user("t1", "Марія Сидорова", "teacher")


print("\n--- Сценарій бронювання ---")


library.reserve_book("s1", "1984")
library.reserve_book("t1", "1984")
library.reserve_book("s1", "Дюна")


book_1984 = library.books["1984"]
print(f"Доступно копій '1984': {book_1984._available_copies}")
