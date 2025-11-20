import unittest
import io
from contextlib import redirect_stdout
from unittest.mock import MagicMock


from main import (
   Library,
   NotificationService,
   ReservationStatus,
)




class TestOriginalLibrary(unittest.TestCase):


   def setUp(self):
       self.mock_notifier = MagicMock(spec=NotificationService)
       self.library = Library(notification_service=self.mock_notifier)


       self.library.add_book("1984", "Джордж Орвелл", 1)
       self.library.add_book("Дюна", "Френк Герберт", 2)


       self.library.add_user("s1", "Іван Петров", "student")
       self.library.add_user("t1", "Марія Сидорова", "teacher")


       self.book_1984 = self.library.books["1984"]
       self.book_dune = self.library.books["Дюна"]
       self.user_ivan = self.library.users["s1"]
       self.user_maria = self.library.users["t1"]


   def test_01_successful_reservation(self):
       self.library.reserve_book("s1", "Дюна")


       self.assertEqual(self.book_dune._available_copies, 1)


       self.assertEqual(self.user_ivan.reservations[0].status, ReservationStatus.ACTIVE)


       self.mock_notifier.send_notification.assert_called_once()


   def test_02_waitlist_reservation(self):
       self.library.reserve_book("s1", "1984")
       self.assertEqual(self.book_1984._available_copies, 0)


       self.library.reserve_book("t1", "1984")


       self.assertEqual(self.book_1984._available_copies, 0)


       self.assertIn("1984", self.library.waitlist)
       self.assertEqual(self.library.waitlist["1984"][0].user_id, "t1")


       self.assertEqual(self.user_maria.reservations[0].status, ReservationStatus.WAITLISTED)


   def test_03_reserve_nonexistent_book_prints_error(self):
       f = io.StringIO()
       with redirect_stdout(f):
           self.library.reserve_book("s1", "Володар Перснів")


       output = f.getvalue()


       self.assertIn("ПОМИЛКА: Книгу 'Володар Перснів' не знайдено.", output)


   def test_04_reserve_by_nonexistent_user_prints_error(self):
       f = io.StringIO()
       with redirect_stdout(f):
           self.library.reserve_book("s99", "Дюна")


       output = f.getvalue()
       self.assertIn("ПОМИЛКА: Користувача s99 не знайдено.", output)


   def test_05_logic_failure_book_return_is_not_processed(self):
       self.library.reserve_book("s1", "1984")


       self.library.reserve_book("t1", "1984")
       self.assertEqual(len(self.library.waitlist["1984"]), 1, "Марія повинна бути в черзі")


       self.book_1984.return_copy()


       self.assertEqual(self.book_1984._available_copies, 1, "Книга повинна була повернутися на полицю")


       self.assertEqual(len(self.library.waitlist["1984"]), 1, "Марія все ще в черзі (це помилка у логіці)")


       maria_res = self.user_maria.reservations[0]
       self.assertEqual(maria_res.status, ReservationStatus.WAITLISTED, "Статус Марії не став ACTIVE (це помилка у логіці)")






if __name__ == '__main__':
   unittest.main()
