import random

MERCHANTS: dict[str, list[str]] = {
    "Groceries": ["WOOLWORTHS", "CHECKERS", "PICK N PAY", "SPAR", "SHOPRITE",
                  "FOOD LOVERS MARKET", "BOXER SUPERSTORES", "OK FOODS"],
    "Dining": ["KFC", "NANDOS", "STEERS", "MCDONALDS", "WIMPY", "DEBONIAIRS PIZZA",
               "OCEAN BASKET", "SPUR", "ROMANS PIZZA", "MUGG AND BEAN",
               "VIDA E CAFFE", "MR D FOOD", "SEATTLE COFFEE", "TASHAS"],
    "Transport & Fuel": ["UBER", "BOLT", "ENGEN", "SHELL", "BP", "SASOL", "TOTAL",
                         "GAUTRAIN", "SANRAL", "PUMA ENERGY"],
    "Subscriptions": ["NETFLIX", "SHOWMAX", "SPOTIFY", "DSTV", "YOUTUBE PREMIUM",
                      "APPLE.COM BILL", "MICROSOFT 365", "GOOGLE STORAGE"],
    "Airtime & Data": ["VODACOM", "MTN", "TELKOM", "CELL C", "AFRIHOST", "RAIN DATA",
                       "FIBRE ISP"],
    "Shopping": ["TAKEALOT", "AMAZON", "SHEIN", "MR PRICE", "TRUWORTHS", "FOSCHINI",
                 "PEP STORES", "ACKERMANS", "GAME STORES", "SPORTSCENE", "BUILDERS WAREHOUSE"],
    "Health & Pharmacy": ["CLICKS PHARMACY", "DISCHEM", "NETCARE", "MEDICLINIC",
                          "LIFE HEALTHCARE", "PATHCARE", "DR SMITH PRACTICE"],
    "Utilities": ["ESKOM PREPAID", "CITY OF TSHWANE", "CITY OF JOHANNESBURG",
                  "CITY POWER", "RAND WATER", "MUNICIPALITY RATES", "PREPAID ELECTRICITY"],
    "Insurance": ["OUTSURANCE", "DISCOVERY INSURE", "SANLAM", "OLD MUTUAL",
                  "MOMENTUM", "HOLLARD", "SANTAM"],
    "Education": ["NORTH WEST UNIVERSITY", "UNISA", "UDEMY", "COURSERA",
                  "UNIVERSITY OF PRETORIA", "VARSITY BOOKS", "TUITION FEES"],
    "Entertainment": ["NU METRO CINEMAS", "CINEMA NOUVEAU", "COMPUTICKET",
                      "WEBTICKETS", "STEAM GAMES", "PLAYSTATION STORE", "DISCOVERY PLACE"],
    "Bank Fees": ["ACCOUNT FEE", "SERVICE FEE", "MONTHLY ADMIN FEE",
                  "CASH WITHDRAWAL FEE", "SMS NOTIFICATION FEE", "ATM FEE"],
}

PREFIXES = ["", "", "POS PURCHASE ", "CARD PURCHASE ", "DEBIT ORDER ", "PAYMENT TO ", "ONLINE "]
SUFFIXES = ["", "", " SANDTON", " PRETORIA", " JHB", " CENTURION", " MENLYN",
            " 4412", " 8830", " ZA", " ONLINE", " HATFIELD"]


def build_dataset(variants_per_merchant: int = 12, seed: int = 42):
    rng = random.Random(seed)
    texts, labels = [], []
    for category, merchants in MERCHANTS.items():
        for merchant in merchants:
            for _ in range(variants_per_merchant):
                texts.append(f"{rng.choice(PREFIXES)}{merchant}{rng.choice(SUFFIXES)}")
                labels.append(category)
    return texts, labels