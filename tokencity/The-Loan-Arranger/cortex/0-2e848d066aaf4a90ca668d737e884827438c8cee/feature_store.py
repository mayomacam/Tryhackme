import redis
from pipeline_utils import fnv32, FEATURE_NAMES, FEATURE_ORDER

r = redis.Redis(host='localhost', port=6379, decode_responses=True)

def store_preference(user_id, key, value):
    hashed_key = fnv32(key)
    r.hset(f'user:{user_id}:features', hashed_key, value)

def get_feature_vector(user_id):
    raw = r.hgetall(f'user:{user_id}:features')
    return [float(raw.get(h, 0)) for h in FEATURE_ORDER]

def seed_user(user_id):
    defaults = {
        fnv32('credit_duii'): '612',          
        fnv32('months_employed'): '18',        
        fnv32('loan_default_flag'): '0',      
        fnv32('num_late_payments'): '1',       
        fnv32('debt_to_income'): '0.35',      
        fnv32('notification_freq'): 'weekly',
        fnv32('theme'): 'dark',
        fnv32('timezone'): 'America/New_York'
    }
    for k, v in defaults.items():
        r.hset(f'user:{user_id}:features', k, v)
