import os
try:
    from dotenv import load_dotenv
    load_dotenv(override=True)
except: pass


DATABASE_DICT: dict[str, str] = {}

for env_name, env_value in os.environ.items():
    if env_name.startswith('DATABASE_URL_'):
        DATABASE_DICT[env_name.removeprefix('DATABASE_URL_').lower()] = env_value

DATABASE_URLS = os.getenv('DATABASE_URLS', 'sqlite:///./.db').split(',')


CACHE_URL = os.getenv('CACHE_URL', 'redis://localhost:6379/0')
SLAVE_CACHE_URL = os.getenv('SLAVE_CACHE_URL', 'redis://localhost:6379/0')


RABBIT_URL = os.getenv('RABBIT_URL', 'amqp://guest:guest@localhost:5672/')


try:
    with open(JWT_PRIVATE_FILE_PATH, 'r') as f:
        JWT_PRIVATE_KEY = f.read().strip()
except FileNotFoundError:
    print(f"Error: Private key file {JWT_PRIVATE_FILE_PATH} not found.")
    JWT_PRIVATE_KEY = ""


JWT_PUBLIC_FILE_PATH = os.getenv('JWT_PUBLIC_FILE')

try:
    with open(JWT_PUBLIC_FILE_PATH, 'r') as f:
        JWT_PUBLIC_KEY = f.read().strip()
except FileNotFoundError:
    print(f"Error: Private key file {JWT_PUBLIC_FILE_PATH} not found.")
    JWT_PUBLIC_KEY = ""



PAGE = os.getenv('PAGE', 1)
PAGE_SIZE = os.getenv('PAGE_SIZE', 10)
MIN_PAGE_SIZE: int = os.getenv('MIN_PAGE_SIZE', 1)
MAX_PAGE_SIZE: int = os.getenv('MAX_PAGE_SIZE', 100)


LOGGING_FORMAT = os.getenv("LOGGING_FORMAT", "json")

LIMITER_CONFIG = {
    "GLOBAL_THROTTLE_RATES": {
        "limit_times": os.getenv('GLOBAL_LIMIT_TIMES'),
        "limit_seconds": os.getenv('GLOBAL_LIMIT_SECONDS')
    }
}


ENV = os.getenv('ENV', 'dev')

JWT_SECRET = os.getenv('JWT_SECRET')

QUICK_KEY = os.getenv('QUICK_KEY')

SERVER_LAYER = int(os.getenv('SERVER_LAYER'))
SERVER_APP_LAYER = int(os.getenv('SERVER_APP_LAYER'))

TASK_WORKER = os.getenv('TASK_WORKER', 'TaskWorker')
PULL_WORKER = os.getenv('PULL_WORKER', 'PullWorker')



