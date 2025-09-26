"""
Configuration Module
"""
import os
from dotenv import load_dotenv

# This function loads variables from a .env file into your environment
load_dotenv() 

# It's best practice to load your MongoDB URI from an environment variable.
# 1. Create a file named ".env" in the root of your project.
# 2. In that file, add this line (replace with your actual connection string):
#    MONGO_URI="mongodb+srv://<user>:<password>@<cluster-url>/myFirstDatabase?retryWrites=true&w=majority"
MONGO_URI = os.getenv("MONGO_URI")

if not MONGO_URI:
    raise Exception("MONGO_URI environment variable not set. Please create a .env file.")

