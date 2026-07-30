from enum import Enum

class Gender(Enum):
    MALE = "male"
    FEMALE = "female"
    ANY = "any"


class TypeDrink(Enum):
    BEER = "beer"
    COCKTAILS = "cocktails"
    WINE = "wine"
    SPIRITS = "spirits"
    NON_ALCOHOLIC = "non_alcoholic"


class TypePlaces(Enum):
    PUBS = "pubs"
    COCKTAIL_BARS = "cocktail_bars"
    WINE_LOUNGE = "wine_lounge"
    PARTY_CLUBS = "party_clubs"
    GASTRO_BISTRO = "gastro_bistro"

class TypeCommunication(Enum):
    HEART_TO_HEART = "heart_to_heart"
    FUN_PARTY = "fun_party"
    NETWORKING = "networking"
    HOBBIES = "hobbies"
    DATING = "dating"


class PriceSegment(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class Action(Enum):
    LIKE = "like"
    DISLIKE = "dislike"