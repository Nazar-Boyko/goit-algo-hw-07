from collections import UserDict
from datetime import datetime, date, timedelta 
from typing import List

class Field:
    def __init__(self, value):
        self.value = value
    
    def __str__(self):
        return str(self.value)

class Name(Field):

    def __init__(self, value: str):
        value = value.strip().casefold().capitalize()
        super().__init__(value)

class Phone(Field):

    def __init__( self, value):
        if not value.isdigit():
            raise NumNotDigitError
        if len(value) != 10:
            raise NumLenError
        super().__init__(value)


class Birthday(Field):

    def __init__(self, value):
        try:    
            datetime.strptime(value, "%d.%m.%Y").date()
            super().__init__(value)
        except ValueError:
            raise DateTypeError

class Record:
    def __init__(self, name : str):
        self.name = Name(name)
        self.phones : List[Phone] = []
        self.birthday : datetime = None
    
    def add_phone(self, phone: str):
        if self.find_phone(phone):
            raise PhoneExistError
        self.phones.append(Phone(phone))

    def remove_phone(self, phone : str):
        found_phone = self.find_phone(phone)
        if found_phone:
            self.phones.remove(found_phone)
        else:
            raise PhoneNotExistError
        
    def edit_phone(self, old_phone : str, new_phone: str):

        found_phone = self.find_phone(old_phone)
        
        if found_phone is None:
            raise PhoneNotExistError
        
        Phone(new_phone) #validation
        found_phone.value = new_phone

    def find_phone(self, phone : str):

        for item in self.phones:
            if item.value == phone:
                return item
        return None
    
    def add_birthday(self, user_birthday):
        if self.birthday is not None:
            raise NoBirthdayError
        self.birthday = Birthday(user_birthday)
        
    
    def get_birthday(self):

        if self.birthday is None:
            raise NoBirthdayError

        return datetime.strptime(self.birthday.value, "%d.%m.%Y").date()
        
    def __str__(self):
        return f"Contact name: {self.name.value}, phones: {'; '.join(p.value for p in self.phones)}"

class AddressBook(UserDict):

    def add_record(self, record : Record):
        self.data[record.name.value] = record
    
    def find(self, name : str):
        return self.data.get(name)

    def delete(self, name : str):
        if name in self.data:
            del self.data[name]

    def check_phone(self, phone: str):
        for record in self.data.values():
            for record_phone in record.phones:
                if record_phone.value == phone:
                    return False
        return True
    
    def adjust_for_weekend(self,birthday : datetime):

        if birthday.weekday() == 5:
            return birthday + timedelta(days = 2)
        
        if birthday.weekday() == 6:
            return birthday + timedelta(days = 1)
        return birthday
    
    def get_upcoming_birthday(self, days: int = 7):

        if days < 0:
            raise ValueError("Days cannot be negative")

        upcoming_birthdays = []
        today = date.today()
        end_date = today + timedelta(days=days)

        for record in self.data.values():

            try:
                birthday = record.get_birthday()
            except:
                continue

            birthday_this_year = birthday.replace(year=today.year)

            if birthday_this_year < today:
                birthday_this_year = birthday_this_year.replace(year=today.year + 1)

            if today <= birthday_this_year <= end_date:

                birthday_this_year = self.adjust_for_weekend(birthday_this_year)

                upcoming_birthdays.append({
                    "name": record.name.value,
                    "birthday": birthday_this_year
                })

        return upcoming_birthdays
    
    def __str__(self):
        return "\n".join(str(record) for record in self.data.values())



# EROORS


class NoBirthdayError(Exception):
    pass

class DateTypeError(Exception):
    pass

class NoUpcomingBirthdayError(Exception):
    pass

class NumNotDigitError(Exception):
    pass

class NumLenError(Exception):
    pass

class PhoneExistError(Exception):
    pass

class PhoneNotExistError(Exception):
    pass

class RecordNotFound(Exception):
    pass