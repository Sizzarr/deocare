from supabase import create_client
import os
from dotenv import load_dotenv
load_dotenv()
url = os.environ.get('SUPABASE_URL') or ""
key = os.environ.get('SUPABASE_KEY') or ""
supabase = create_client(url, key)
try:
    res = supabase.table('admins').select('*').execute()
    print('Admins:', res.data)
except Exception as e:
    print('Error:', e)
