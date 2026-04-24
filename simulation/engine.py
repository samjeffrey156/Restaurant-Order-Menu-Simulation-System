import csv
import os
from abc import ABC, abstractmethod
from datetime import datetime

# ─────────────────────────────────────────────
# Abstract Base & Menu Item Models
# ─────────────────────────────────────────────

class BaseMenuItem(ABC):

    def __init__(self, name: str, base_cost: float, tax_rate: float, category: str):
        self.__id        = BaseMenuItem._id_counter
        BaseMenuItem._id_counter += 1
        self.__name      = name
        self.__base_cost = base_cost      # private — encapsulated
        self.__tax_rate  = tax_rate       # private — encapsulated
        self._category   = category
        self._dietary_tags = []

    def get_id(self):       return self.__id
    def get_name(self):     return self.__name
    def get_category(self): return self._category
    def get_tags(self):     return self._dietary_tags

    def get_price(self):
        return round(self.__base_cost * (1 + self.__tax_rate), 2)

    @abstractmethod
    def describe(self) -> str:
        pass

    def to_dict(self):
        return {
            "id": self.get_id(),
            "name": self.get_name(),
            "price": self.get_price(),
            "category": self.get_category(),
            "tags": self.get_tags(),
            "description": self.describe()
        }

# ── Subclasses ────────────────────────────────

class Appetizer(BaseMenuItem):
    def __init__(self, name, base_cost, is_spicy=False):
        super().__init__(name, base_cost, tax_rate=0.05, category="Appetizer")
        self.__is_spicy = is_spicy
        self._dietary_tags.append("Spicy" if is_spicy else "Mild")

    def describe(self):
        return f"Starter | {'Spicy' if self.__is_spicy else 'Mild'}"

class MainCourse(BaseMenuItem):
    def __init__(self, name, base_cost, cuisine, is_veg=False):
        super().__init__(name, base_cost, tax_rate=0.12, category="Main Course")
        self.__cuisine = cuisine
        self._dietary_tags.append("Veg" if is_veg else "Non-Veg")

    def describe(self):
        return f"Main | {self.__cuisine}"

class Beverage(BaseMenuItem):
    def __init__(self, name, base_cost, is_alcoholic=False):
        super().__init__(name, base_cost,
                         tax_rate=0.18 if is_alcoholic else 0.05,
                         category="Beverage")
        self.__is_alcoholic = is_alcoholic
        self._dietary_tags.append("Alcoholic" if is_alcoholic else "Non-Alcoholic")

    def describe(self):
        return f"Drink | {'Alcoholic' if self.__is_alcoholic else 'Non-Alcoholic'}"

class Dessert(BaseMenuItem):
    def __init__(self, name, base_cost):
        super().__init__(name, base_cost, tax_rate=0.05, category="Dessert")
        self._dietary_tags.append("Sweet")

    def describe(self):
        return f"Dessert"

# ─────────────────────────────────────────────
# Menu Catalog
# ─────────────────────────────────────────────

class MenuCatalog:
    def __init__(self):
        BaseMenuItem._id_counter = 1
        self._items: list[BaseMenuItem] = [
            Appetizer("Veg Spring Roll",       80,   is_spicy=False),
            Appetizer("Chilli Paneer",         120,  is_spicy=True),
            Appetizer("Chicken Wings",         150,  is_spicy=True),
            MainCourse("Paneer Butter Masala", 280,  "Indian",      is_veg=True),
            MainCourse("Dal Tadka",            180,  "Indian",      is_veg=True),
            MainCourse("Chicken Biryani",      320,  "Indian",      is_veg=False),
            MainCourse("Grilled Salmon",       480,  "Continental", is_veg=False),
            MainCourse("Pasta Arrabiata",      260,  "Italian",     is_veg=True),
            Beverage("Fresh Lime Soda",        60,   is_alcoholic=False),
            Beverage("Mango Lassi",            80,   is_alcoholic=False),
            Beverage("Kingfisher Beer",        140,  is_alcoholic=True),
            Dessert("Gulab Jamun",             90),
            Dessert("Chocolate Brownie",       130),
        ]

    def get_all_items(self):
        return self._items

    def get_item(self, item_id: int):
        for item in self._items:
            if item.get_id() == item_id:
                return item
        return None

# ─────────────────────────────────────────────
# Discount Strategy (Polymorphism)
# ─────────────────────────────────────────────

class BaseDiscount(ABC):
    @abstractmethod
    def apply(self, subtotal: float) -> float: pass
    @abstractmethod
    def label(self) -> str: pass

class NoDiscount(BaseDiscount):
    def apply(self, subtotal): return 0.0
    def label(self):           return "No Discount"

class HappyHourDiscount(BaseDiscount):
    def apply(self, subtotal): return round(subtotal * 0.15, 2)
    def label(self):           return "Happy Hour (15%)"

class LoyaltyDiscount(BaseDiscount):
    def apply(self, subtotal): return round(subtotal * 0.10, 2)
    def label(self):           return "Loyalty Member (10%)"

class StudentDiscount(BaseDiscount):
    def apply(self, subtotal): return round(subtotal * 0.05, 2)
    def label(self):           return "Student Discount (5%)"

DISCOUNTS = {
    "1": NoDiscount(),
    "2": HappyHourDiscount(),
    "3": LoyaltyDiscount(),
    "4": StudentDiscount(),
}

# ─────────────────────────────────────────────
# Base Order & Polymorphic Subclasses
# ─────────────────────────────────────────────

class BaseOrder(ABC):
    _order_counter = 1001

    def __init__(self, customer_name: str, discount: BaseDiscount = None):
        self.__order_id  = BaseOrder._order_counter
        BaseOrder._order_counter += 1
        self.__customer  = customer_name
        self.__items: list[BaseMenuItem] = []
        self.__timestamp = datetime.now()
        self._discount   = discount or NoDiscount()

    def get_order_id(self):  return self.__order_id
    def get_customer(self):  return self.__customer

    def add_item(self, item: BaseMenuItem):
        self.__items.append(item)

    def _subtotal(self):
        return round(sum(i.get_price() for i in self.__items), 2)

    def item_count(self):
        return len(self.__items)

    @abstractmethod
    def _extra_charge(self) -> tuple[str, float]: pass

    @abstractmethod
    def order_type(self) -> str: pass

    def calculate_bill(self) -> dict:
        subtotal              = self._subtotal()
        extra_label, extra_amt = self._extra_charge()
        discount_amt          = self._discount.apply(subtotal)
        total                 = round(subtotal + extra_amt - discount_amt, 2)
        return {
            "order_id":    self.__order_id,
            "customer":    self.__customer,
            "order_type":  self.order_type(),
            "timestamp":   self.__timestamp.strftime("%d %b %Y %H:%M"),
            "items":       self.__items,
            "subtotal":    subtotal,
            "extra_label": extra_label,
            "extra_amt":   extra_amt,
            "discount":    self._discount.label(),
            "discount_amt":discount_amt,
            "total":       total,
        }

class DineInOrder(BaseOrder):
    def __init__(self, customer_name, table_no, discount=None):
        super().__init__(customer_name, discount)
        self.__table_no = table_no

    def order_type(self):
        return f"Dine-In (Table {self.__table_no})"

    def _extra_charge(self):
        return ("Service Charge (10%)", round(self._subtotal() * 0.10, 2))

class TakeawayOrder(BaseOrder):
    def order_type(self):  return "Takeaway"
    def _extra_charge(self): return ("Packaging Fee", 30.0)

class DeliveryOrder(BaseOrder):
    def __init__(self, customer_name, address, discount=None):
        super().__init__(customer_name, discount)
        self.__address = address

    def order_type(self):
        return f"Delivery (Address: {self.__address})"

    def _extra_charge(self):
        return ("Delivery Fee", 60.0)

# ─────────────────────────────────────────────
# GET LAST ORDER ID
# ─────────────────────────────────────────────

FILE_PATH = r"C:\Users\samje\OneDrive\Desktop\Reference\orders.csv"

def get_last_order_id():

    # If file doesn't exist
    if not os.path.exists(FILE_PATH):
        return 1000

    last_id = 1000

    try:
        with open(FILE_PATH, "r", encoding="utf-8") as file:

            reader = csv.reader(file)

            next(reader, None)

            for row in reader:

                if not row:
                    continue

                order_id = row[0].strip()

                if order_id != "":
                    last_id = max(last_id, int(order_id))

        return last_id

    except Exception as e:
        print("Error:", e)
        return 1000

# ─────────────────────────────────────────────
# INITIALIZE COUNTER
# ─────────────────────────────────────────────

def init_order_counter():

    BaseOrder._order_counter = get_last_order_id() + 1

# ─────────────────────────────────────────────
# SAVE ORDER
# ─────────────────────────────────────────────

def save_order_to_csv(order: BaseOrder):

    file_exists = os.path.isfile(FILE_PATH)

    with open(FILE_PATH, "a", newline="", encoding="utf-8") as file:

        writer = csv.writer(file)

        if not file_exists:

            writer.writerow([
                "Order ID", "Customer", "Order Type",
                "Item Name", "Category", "Price",
                "Subtotal", "Extra Charges",
                "Discount", "Total", "Date"
            ])

        bill = order.calculate_bill()

        items = bill["items"]

        for idx, item in enumerate(items):

            if idx == 0:

                row = [
                    bill["order_id"],
                    bill["customer"],
                    bill["order_type"],
                    item.get_name(),
                    item.get_category(),
                    item.get_price(),
                    bill["subtotal"],
                    bill["extra_amt"],
                    bill["discount"],
                    bill["total"],
                    bill["timestamp"]
                ]

            else:

                row = [
                    "", "", "",
                    item.get_name(),
                    item.get_category(),
                    item.get_price(),
                    "", "", "", "", ""
                ]

            writer.writerow(row)
