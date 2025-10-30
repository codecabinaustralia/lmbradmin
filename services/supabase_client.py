from supabase import create_client
import os
from dotenv import load_dotenv

load_dotenv()

SUPABASE_URL = "https://cmxaisygylwpofyjsfly.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImNteGFpc3lneWx3cG9meWpzZmx5Iiwicm9sZSI6InNlcnZpY2Vfcm9sZSIsImlhdCI6MTc1NTA3NzcxOCwiZXhwIjoyMDcwNjUzNzE4fQ.NXnVJNTh6XvtyHCM7x2-Bcz_2JTOJzPehvqEgmrctiQ"
supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

def fetch_table(table):
    return supabase.table(table).select("*").execute().data

def insert_row(table, data):
    return supabase.table(table).insert(data).execute()

def update_row(table, id, data):
    return supabase.table(table).update(data).eq("id", id).execute()

def delete_row(table, id):
    return supabase.table(table).delete().eq("id", id).execute()
