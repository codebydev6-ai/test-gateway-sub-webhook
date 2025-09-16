from pymongo import MongoClient

client = MongoClient("mongodb+srv://logindb:logindb@cluster0.khjboto.mongodb.net/?retryWrites=true&w=majority&appName=Cluster0")
db= client.payu_subscription
collection_name = db["test_subscription_webhook"]