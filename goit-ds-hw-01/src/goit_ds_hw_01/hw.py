from typing import Callable
import pickle
from collections import UserDict
from datetime import datetime, date, timedelta


class Field:
    def __init__(self, value: str):
        self.value = value

    def __str__(self):
        return str(self.value)


class Birthday(Field):
    def __init__(self, value: str):
        try:
            datetime.strptime(value, "%d.%m.%Y")
            super().__init__(value)
        except ValueError:
            raise ValueError("Invalid date format. Use DD.MM.YYYY")


class Name(Field):
    def __init__(self, name: str):
        super().__init__(name)


class Phone(Field):
    def __init__(self, value: str):
        if len(value) == 10 and value.isdigit():
            super().__init__(value)
        else:
            raise ValueError("Phone must be 10 digit length")


class Record:
    def __init__(self, name: str):
        self.name = Name(name)
        self.phones: list[Phone] = []
        self.birthday = None

    def add_phone(self, phone: str):
        self.phones.append(Phone(phone))

    def remove_phone(self, phone: str):
        found_phone = self.find_phone(phone)
        self.phones.remove(found_phone)

    def edit_phone(self, old_phone: str, new_phone: str):
        Phone(new_phone)
        self.remove_phone(old_phone)
        self.add_phone(new_phone)

    def find_phone(self, phone: str):
        for p in self.phones:
            if phone == p.value:
                return p
        return None

    def show_phones(self):
        return ", ".join([phone.value for phone in self.phones])

    def add_birthday(self, birthday: str):
        self.birthday = Birthday(birthday)

    def __str__(self):
        return f"Contact name: {self.name.value}; phones: {', '.join(p.value for p in self.phones)}{'; birthday: ' + self.birthday.value if self.birthday is not None else ''}"


class AddressBook(UserDict[str, Record]):
    def add_record(self, record: Record):
        self.data[record.name.value] = record

    def find(self, name: str) -> Record | None:
        return self.data.get(name)

    def delete(self, name: str):
        self.data.pop(name, None)

    @staticmethod
    def string_to_date(date_string: str) -> date:
        return datetime.strptime(date_string, "%d.%m.%Y").date()

    @staticmethod
    def date_to_string(birthday: date) -> str:
        return birthday.strftime("%d.%m.%Y")

    @staticmethod
    def find_next_weekday(start_date: date, weekday: int) -> date:
        days_ahead = weekday - start_date.weekday()
        if days_ahead <= 0:
            days_ahead += 7
        return start_date + timedelta(days=days_ahead)

    @staticmethod
    def adjust_for_weekend(birthday: date) -> date:
        if birthday.weekday() >= 5:
            return AddressBook.find_next_weekday(birthday, 0)
        return birthday

    def get_upcoming_birthdays(self, days: int = 7):
        upcoming_birthdays: list[dict[str, str]] = []
        today = date.today()

        for name, record in self.data.items():
            if not record.birthday:
                continue

            birthday = AddressBook.string_to_date(record.birthday.value)
            birthday_this_year = birthday.replace(year=today.year)

            if birthday_this_year < today:
                birthday_this_year = birthday_this_year.replace(year=today.year + 1)

            if 0 <= (birthday_this_year - today).days <= days:
                if (
                    birthday_this_year.weekday() == 5
                    or birthday_this_year.weekday() == 6
                ):
                    birthday_this_year = AddressBook.adjust_for_weekend(
                        birthday_this_year
                    )

                congratulation_date_str = AddressBook.date_to_string(birthday_this_year)
                upcoming_birthdays.append(
                    {
                        "name": name,
                        "congratulation_date": congratulation_date_str,
                    }
                )
        return upcoming_birthdays

    def __str__(self):
        return "\n".join(str(self.data[record]) for record in self.data)


def input_error(func: Callable):
    def inner(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ValueError:
            return "Give me name and phone or birthday please."
        except IndexError:
            return "Enter user name."
        except KeyError:
            return "User name not found."
        except AttributeError:
            return "Record not found"

    return inner


@input_error
def parse_input(user_input: str):
    """Function parse string to get command and other arguments"""
    cmd, *args = user_input.split()
    cmd = cmd.strip().lower()
    return cmd, *args


@input_error
def add_contact(args: list[str], book: AddressBook):
    """Function add phone to contacts by name"""
    name, phone = args
    record = book.find(name)
    message = "Contact updated."
    if record is None:
        record = Record(name)
        book.add_record(record)
        message = "Contact added."
    if phone:
        record.add_phone(phone)
    return message


@input_error
def change_contact(args: list[str], book: AddressBook):
    """Function change phone to contacts by name"""
    name, old_phone, new_phone = args
    record = book.find(name)
    record.edit_phone(old_phone, new_phone)
    return "Contact updated."


@input_error
def show_phone(args: list[str], book: AddressBook):
    """Function show phone to contacts by name"""
    name = args[0]
    record = book.find(name)
    return record.show_phones()


def show_all(book: AddressBook):
    """Function show all contacts formatted"""
    return str(book)


@input_error
def add_birthday(args: list[str], book: AddressBook):
    name, birthday = args
    record = book.find(name)
    if record is None:
        record = Record(name)
        book.add_record(record)
    record.add_birthday(birthday)
    return "Birthday added."


@input_error
def show_birthday(args: list[str], book: AddressBook):
    name = args[0]
    record = book.find(name)
    return record.birthday.value


@input_error
def birthdays(book: AddressBook):
    upcoming_birthdays = book.get_upcoming_birthdays()
    if not upcoming_birthdays:
        return "No one upcoming birthdays"
    return "\n".join(
        [
            f"Congratulation date of {birthday['name']}: {birthday['congratulation_date']}"
            for birthday in upcoming_birthdays
        ]
    )


def save_data(book: AddressBook, filename: str = "address_book.pkl"):
    """Function save address book to file"""
    with open(filename, "wb") as f:
        pickle.dump(book, f)


def load_data(filename: str = "address_book.pkl"):
    """Function load address book from file"""
    try:
        with open(filename, "rb") as f:
            return pickle.load(f)
    except FileNotFoundError:
        return AddressBook()


def main():
    """Function get user input and calls other functions by commands"""
    book = load_data()
    print("Welcome to the assistant bot!")
    while True:
        user_input = input("Enter a command: ")
        command, *args = parse_input(user_input)

        if command in ["close", "exit"]:
            print("Good bye!")
            break
        elif command == "hello":
            print("How can I help you?")
        elif command == "add":
            print(add_contact(args, book))
        elif command == "change":
            print(change_contact(args, book))
        elif command == "phone":
            print(show_phone(args, book))
        elif command == "all":
            print(show_all(book))
        elif command == "add-birthday":
            print(add_birthday(args, book))
        elif command == "show-birthday":
            print(show_birthday(args, book))
        elif command == "birthdays":
            print(birthdays(book))
        else:
            print("Invalid command.")

    save_data(book)


def check_work():
    # Створення нової адресної книги
    book = AddressBook()

    # Створення запису для John
    john_record = Record("John")
    john_record.add_phone("1234567890")
    john_record.add_phone("5555555555")

    # Додавання запису John до адресної книги
    book.add_record(john_record)
    add_birthday(["John", "15.04.1990"], book)

    # Створення та додавання нового запису для Jane
    jane_record = Record("Jane")
    jane_record.add_phone("9876543210")
    book.add_record(jane_record)
    add_birthday(["Jane", "18.04.1990"], book)

    # Виведення всіх записів у книзі

    print(birthdays(book))

    print(book)

    # Знаходження та редагування телефону для John
    john = book.find("John")
    john.edit_phone("1234567890", "1112223333")

    print(john)  # Виведення: Contact name: John, phones: 1112223333; 5555555555

    # Пошук конкретного телефону у записі John
    found_phone = john.find_phone("5555555555")
    print(f"{john.name}: {found_phone}")  # Виведення: John: 5555555555

    # Видалення запису Jane
    book.delete("Jane")
    # return book


if __name__ == "__main__":
    check_work()
    main()
