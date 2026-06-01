from typing import Callable
from components import *
from tabulate import tabulate



def input_error(func: Callable) -> Callable:
    """
    Декоратор для обробки помилок введення користувача.
    """
    def inner(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ValueError:
            return "Please input correct value."
        except KeyError:
            return "Contact not found."
        except IndexError:
            return "Enter the argument for the command."
        except DateTypeError:
            return "Invalid date format. Use DD.MM.YYYY"
        except NoBirthdayError:
            return "No birthday set for this contact."
        except NoUpcomingBirthdayError:
            return "No upcoming birthdays."
        except NumLenError:
            return "Phone number len is not 10"
        except NumNotDigitError:
            return "Phone number must contain only digits."
        except PhoneExistError:
            return "Phone already exists"
        except PhoneNotExistError:
            return "Phone not found"
        except RecordNotFound:
            return "Record not found"

    return inner


def parse_input(user_input: str) -> tuple[str, list[str]]:
    """
    Розбирає введення користувача на команду та аргументи.
    """
    parts = user_input.split()

    if not parts:
        return "", []

    command, *args = parts
    return command.lower(), args


@input_error
def add_contact(args: list[str], book: AddressBook):

    name, phone = args
    record : Record = book.find(name.capitalize())

    if book.check_phone(phone):
        if record is None:
            temp_record = Record(name)
            temp_record.add_phone(phone)  
            book.add_record(temp_record)   
            return "Contact added."
        record.add_phone(phone)
        return "Contact updated."
    raise PhoneExistError

@input_error
def show_birthday(args : list[str], book: AddressBook) -> datetime:
    name = args[0]
    record: Record = book.find(name.capitalize())
    if record:

        return record.get_birthday()
    raise RecordNotFound

@input_error  
def add_birthday(args, book: AddressBook): 

    name, date = args
    record : Record = book.find(name.capitalize())
    if record:
        record.add_birthday(date)
        return "Birthday added"
    raise RecordNotFound


@input_error
def change_contact(args: list[str], book: AddressBook) -> str:
    """
    Змінює номер існуючого контакту.
    """

    # 1. Перевірка кількості аргументів
    if len(args) != 3:
        raise IndexError("Need name, old phone, new phone")

    name, old_phone, new_phone = args

    record: Record = book.find(name.capitalize())
    if record is None:
        raise RecordNotFound

    if not record.find_phone(old_phone):
        raise PhoneNotExistError

    record.edit_phone(old_phone, new_phone)

    return "Contact updated."

@input_error
def birthdays(_, book: AddressBook):
    upcomming_birthday = book.get_upcoming_birthday()
    if not upcomming_birthday:
        raise NoUpcomingBirthdayError

    table =  []
    for item in upcomming_birthday:

        table.append([
            item["name"],
            item["birthday"]])
        
    return tabulate(
        table,
        headers=["Name","Birthday"],
        tablefmt="grid")

@input_error
def show_phone(args: list[str], book: AddressBook) -> str:
    """
    Показує номер контакту.
    """
    
    name = args[0]
    record = book.data.get(name.capitalize())
    if record:
        return ", ".join(p.value for p in record.phones)
    raise RecordNotFound



@input_error
def show_all(_: list[str], book: AddressBook) -> str:
    """
    Показує всі контакти у вигляді таблиці.
    """

    if not book.data:
        return "No contacts found."

    table = []

    for record in book.data.values():

        phones = ", ".join(phone.value for phone in record.phones)

        birthday = (
            record.birthday.value
            if record.birthday is not None
            else "Not set"
        )

        table.append([
            record.name.value,
            phones,
            birthday
        ])

    return tabulate(
        table,
        headers=["Name", "Phones", "Birthday"],
        tablefmt="grid"
        
    )

def main() -> None:
    """
    Основна функція запуску бота.
    """
    contacts: AddressBook = AddressBook()

    print("Welcome to assistant bot!")

    while True:
        user_input = input("Enter a command: ")
        command, args = parse_input(user_input)

        if command in ("close", "exit"):
            print("Good bye!")
            break

        if command == "hello":
            print("How can I help you?")
        elif command == "add":
            print(add_contact(args, contacts))
        elif command == "change":
            print(change_contact(args, contacts))
        elif command == "phone":
            print(show_phone(args, contacts))
        elif command == "all":
            print(show_all(args, contacts))
        elif command == "add-birthday":
            print(add_birthday(args,contacts))
        elif command == "show-birthday":
            print(show_birthday(args,contacts))
        elif command == "birthdays":
            print(birthdays(args,contacts))
            
        else:
            print("Invalid command.")


if __name__ == "__main__":
    main()