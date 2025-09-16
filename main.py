import hashlib, os, uuid, json, requests
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse,RedirectResponse
from dotenv import load_dotenv
from config.database import collection_name
from fastapi.staticfiles import StaticFiles
from schemas.schema import subscription_payment
from fastapi.templating import Jinja2Templates
from fastapi import BackgroundTasks
import datetime
import requests, json, hashlib, os

load_dotenv()
# Load templates
templates = Jinja2Templates(directory="templates")
app = FastAPI()

MERCHANT_KEY = os.getenv("MERCHANT_KEY")
MERCHANT_SALT = os.getenv("MERCHANT_SALT")
PAYU_URL = "https://test.payu.in/_payment"  # sandbox
PAYU_API = "https://subscriptiontest.citruspay.com/api/sub/v1/merchant/subscriptions"  # recurring API
print("MERCHANT_KEY:", MERCHANT_KEY)
print("MERCHANT_SALT:", MERCHANT_SALT)


today = datetime.date.today()
one_year = today.replace(year=today.year + 1)


# Define plans
PLANS = {
    "gold": 100,
    "silver": 200,
    "platinum": 500
}

app.mount("/static", StaticFiles(directory="static"), name="static")

# generate hash 
def generate_hash(hash_seq: str) -> str:
    return hashlib.sha512(hash_seq.encode("utf-8")).hexdigest().lower()



@app.get("/",include_in_schema=False)
def home():
    return RedirectResponse(url="http://localhost:8501/")

# # 1️⃣ Create Subscription Mandate
# @app.post("/create-subscription")
# async def create_subscription(request:subscription_payment):
#     txnid = str(uuid.uuid4())[:10]
#     amount = "{:.2f}".format(PLANS.get(request.plan.lower(), 100))
#     productinfo = "Plan Subscription"

#     # Hash string for normal transaction
#     hash_seq = (
#     f"{MERCHANT_KEY}|{txnid}|{amount}|{productinfo}|"
#     f"{request.firstname}|{request.email}|||||||||||{MERCHANT_SALT}"
#     )

#     print("Hash String:", hash_seq)
#     print("Pipes Count:", hash_seq.count("|"))
#     print("Hash Value:", generate_hash(hash_seq))

  
#     data= {
#         "key" : MERCHANT_KEY,
#         "txnid" : txnid,
#         "amount" : amount,
#         "productinfo" : productinfo,
#         "firstname" : request.firstname,
#         "email" : request.email,
#         "phone" : request.phone,
#         "surl": "http://5c0938629ce7.ngrok-free.app/success",
#         "furl": "http://5c0938629ce7.ngrok-free.app/failure",
#         "hash": generate_hash(hash_seq),
#     }
#     print("Form Data Sent to PayU:", data)

#     collection_name.insert_one({
#         "email": request.email,
#         "txnid": txnid,
#         "plan": request.plan,
#         "amount": amount,
#         "status": "pending"
#     })

#     return {"payu_url": PAYU_API , "params": data}

# # # webhook handler
# @app.post("/payu-webhook")
# async def payu_webhook(request: Request):
#     form = await request.form()
#     status = form.get("status")
#     txnid = form.get("txnid")
#     authpayuid = form.get("mihpayid")  # this is used as mandate ID

#     if status == "success":
#         collection_name.update_one(
#             {"txnid": txnid},
#             {"$set": {"status": "active", "authpayuid": authpayuid}}
#         )
#     else:
#         collection_name.update_one(
#             {"txnid": txnid},
#             {"$set": {"status": "failed"}}
#         )
#     return {"message": "webhook received"}


# # @app.post("/success")
# # async def success_page(request: Request):
# #     # return HTMLResponse("<h2 style='color:green;'>✅ Subscription Activated!</h2>")
# #     return templates.TemplateResponse("success.html",{"request": request})


# # @app.post("/failure")
# # async def failure_page(request:Request ):
# #     # return HTMLResponse("<h2 style='color:red;'>❌ Subscription Failed!</h2>")
# #         return templates.TemplateResponse("success.html",{"request": request})
# @app.post("/success")
# async def payment_success(request: Request):
#     form = await request.form()
#     form_data = dict(form)
#     print("PayU Success Callback:", form_data)

#     txnid = form_data.get("txnid")
#     status = form_data.get("status")
#     mihpayid = form_data.get("mihpayid")

#     if status == "success":
#         collection_name.update_one(
#             {"txnid": txnid},
#             {"$set": {"status": "success", "authpayuid": mihpayid}}
#         )
#         return templates.TemplateResponse("success.html", {"request": request})
#     else:
#         collection_name.update_one(
#             {"txnid": txnid},
#             {"$set": {"status": "failed"}}
#         )
#         return templates.TemplateResponse("failure.html", {"request": request})
    

# # @app.post("/failure")
# # async def payment_failure(request: Request):
# #     form = await request.form()
# #     form_data = dict(form)
# #     print("PayU Failure Callback:", form_data)

# #     txnid = form_data.get("txnid")

# #     collection_name.update_one(
# #         {"txnid": txnid},
# #         {"$set": {"status": "failed"}}
# #     )

# #     return templates.TemplateResponse("failure.html", {"request": request})


# # 🔹 Recurring debit API
# @app.post("/charge-subscription/{email}")
# async def charge_subscription(email: str):
#     user = collection_name.find_one({"email": email})
#     if not user or "authpayuid" not in user:
#         return {"error": "No active subscription for this user"}
#     print("userrrrrrrrrrrrrrrrrr",user)

#     amount = user["amount"]
#     txnid = str(uuid.uuid4())[:10]

#     payload = {
#         "command": "si_transaction",
#         "var1": json.dumps({
#             "authpayuid": user["authpayuid"],
#             "txnid": txnid,
#             "amount": amount,
#             "invoiceDisplayNumber": f"INV-{txnid}",
#             "email": user["email"],
#             "phone": user.get("phone", "")
#         }),
#         "key": MERCHANT_KEY
#     }

#     hash_seq = f"{MERCHANT_KEY}|si_transaction|{payload['var1']}|{MERCHANT_SALT}"
#     payload["hash"] = generate_hash(hash_seq)

#     res = requests.post(PAYU_API, data=payload)
#     return res.json()

# 1️⃣ Create Subscription Mandate
# @app.post("/create-subscription")
# async def create_subscription(request: subscription_payment):
#     txnid = str(uuid.uuid4())[:10]
#     amount = "{:.2f}".format(PLANS.get(request.plan.lower(), 100))

#     # Build subscription payload
#     payload = {
#         "command": "create_subscription",
#         "var1": json.dumps({
#             "accountNumber": str(uuid.uuid4())[:8],  # Unique ID for customer
#             "amountType": "FIXED",                   # FIXED or VARIABLE
#             "billingAmount": amount,
#             "billingCurrency": "INR",
#             "billingCycle": "MONTH",               # DAILY, WEEKLY, MONTHLY, YEARLY
#             "billingInterval": "1",                  # Every 1 month
#             "billingLimit": "12",     # charge for 12 months
#             "billingRule": "MAX",
#             "startDate":  today.strftime("%Y-%m-%d"),
#             "firstname": request.firstname,
#             "email": request.email,
#             "phone": request.phone,
#             "surl": "https://2411a70d8721.ngrok-free.app/success",
#             "furl": "https://2411a70d8721.ngrok-free.app/failure"
#         }),
#         "key": MERCHANT_KEY
#     }


#     # Generate hash for subscription_create
#     hash_seq = f"{MERCHANT_KEY}|create_subscription|{payload['var1']}|{MERCHANT_SALT}"
#     payload["hash"] = generate_hash(hash_seq)
#     print(hash_seq)
#     print("Pipe count:", hash_seq.count("|"))

#     print("Subscription Create Payload:", payload)

#     res = requests.post(PAYU_API, data=payload)
#     try:
#         result = res.json()
#     except Exception:
#         return {"status": "error", "details": res.text}
#     print("PayU Subscription Response:", result)

#     if result.get("status") == 1:  # success
#         authpayuid = result.get("subscriptionId")  # mandate ID
#         collection_name.insert_one({
#             "email": request.email,
#             "txnid": txnid,
#             "plan": request.plan,
#             "amount": amount,
#             "status": "active",
#             "authpayuid": authpayuid
#         })
#         return {"message": "Subscription created", "authpayuid": authpayuid}
#     else:
#         return {"error": "Subscription creation failed", "details": result}
@app.post("/create-subscription")
async def create_subscription(request: subscription_payment):
    txnid = str(uuid.uuid4())[:10]
    amount = "{:.2f}".format(PLANS.get(request.plan.lower(), 100))

    # Build subscription payload according to PayU API
    payload = {
        "merchantId": os.getenv("MERCHANT_ID"),  # Your PayU merchant ID
        "subscriberEmail": request.email,
        "subscriberMobile": request.phone,
        "subscriptionPlans": [
            {
                "planCode": request.plan.lower(),
                "planName": request.plan.capitalize(),
                "billingAmount": amount,
                "billingCurrency": "INR",
                "billingCycle": "MONTH",
                "billingInterval": "1",
                "billingLimit": "12",
                "billingRule": "MAX"
            }
        ]
    }

    print("Subscription Payload:", json.dumps(payload, indent=2))

    # Call PayU sandbox Define Subscription API
    payload_str = json.dumps(payload, separators=(",", ":"))
    signature = hashlib.sha512((payload_str + os.getenv("MERCHANT_SALT")).encode("utf-8")).hexdigest()
    # SUBSCRIPTION_API = "https://subscriptiontest.citruspay.com/api/sub/v1/merchant/subscriptions"
    headers = {
        "Content-Type": "application/json",
        "X-PayU-Subscription-Signature": signature
    }

    try:
        res = requests.post(PAYU_API, headers=headers, data=payload_str)
        result = res.json()
        print("PayU Subscription Response:", result)
    except Exception as e:
        return {"status": "error", "details": str(e)}

    # Check if subscription creation was successful
    if result.get("status") == 1:
        subscription_id = result.get("subscriptionId")
        # Save subscription in MongoDB
        collection_name.insert_one({
            "email": request.email,
            "txnid": txnid,
            "plan": request.plan,
            "amount": amount,
            "status": "pending",  # Will update after consent/payment
            "subscriptionId": subscription_id
        })
        return {"message": "Subscription created", "subscriptionId": subscription_id}
    else:
        return {"error": "Subscription creation failed", "details": result}


# 2️⃣ Recurring Debit API
@app.post("/charge-subscription/{email}")
async def charge_subscription(email: str):
    user = collection_name.find_one({"email": email})
    if not user or "authpayuid" not in user:
        return {"error": "No active subscription for this user"}

    amount = user["amount"]
    txnid = str(uuid.uuid4())[:10]

    payload = {
        "command": "si_transaction",
        "var1": json.dumps({
            "authpayuid": user["authpayuid"],
            "txnid": txnid,
            "amount": amount,
            "invoiceDisplayNumber": f"INV-{txnid}",
            "email": user["email"],
            "phone": user.get("phone", "")
        }),
        "key": MERCHANT_KEY
    }

    hash_seq = f"{MERCHANT_KEY}|si_transaction|{payload['var1']}|{MERCHANT_SALT}"
    payload["hash"] = generate_hash(hash_seq)

    print("Recurring Charge Payload:", payload)

    res = requests.post(PAYU_API, data=payload)
    result = res.json()
    print("Recurring Charge Response:", result)

    return result


from fastapi import BackgroundTasks

@app.post("/payu-webhook")
async def payu_webhook(request: Request, background_tasks: BackgroundTasks):
    try:
        data = await request.form()  # PayU sends data in form format
        payload = dict(data)

        print("Webhook Received:", payload)

        # ✅ Verify hash (security)
        received_hash = payload.get("hash")
        payload_without_hash = "|".join([
            payload.get("key", ""),
            payload.get("txnid", ""),
            payload.get("amount", ""),
            payload.get("productinfo", ""),
            payload.get("firstname", ""),
            payload.get("email", ""),
            MERCHANT_SALT
        ])
        generated_hash = generate_hash(payload_without_hash)

        if received_hash != generated_hash:
            return {"status": "error", "message": "Invalid hash"}

        # ✅ Update database asynchronously
        def update_db():
            collection_name.update_one(
                {"txnid": payload.get("txnid")},
                {"$set": {
                    "status": payload.get("status"),  # success / failure
                    "mihpayid": payload.get("mihpayid"),
                    "addedon": payload.get("addedon")
                }}
            )

        background_tasks.add_task(update_db)

        return {"status": "ok"}
    except Exception as e:
        print("Webhook error:", str(e))
        return {"status": "error", "message": str(e)}
    

@app.get("/subscription_db/users")
async def get_user_subscription(email: str):
    user = collection_name.find_one({"email": email}, {"_id": 0})
    if not user:
        return {"error": "User not found"}
    return user