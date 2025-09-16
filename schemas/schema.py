from pydantic import BaseModel

class subscription_payment(BaseModel):
    amount : float
    email : str
    firstname : str
    phone :  str| None = None
    plan: str   # gold, silver, platinum