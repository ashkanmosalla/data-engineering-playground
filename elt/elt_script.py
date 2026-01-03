import subprocess
import time
import os

def wait_for_postgres(host, max_retries=5, delay_seconds=5):
    retries = 0
    while retries < max_retries:
        try:
            result = subprocess.run(
                ["pg_isready", "-h", host],
                check=True,
                capture_output=True,
                text=True
            )
            if "accepting connections" in result.stdout:
                print("Successfully connected to Postgres")
                return True
        except subprocess.CalledProcessError:
            retries += 1
            print(f"Retrying in {delay_seconds} seconds ...(Attempt {retries}/{max_retries})")
            time.sleep(delay_seconds)
    print("Max retries reached. Exiting")
    return False

if not wait_for_postgres(host="source_postgres"):
    exit(1)

print("Starting ELT Script...")

source_config = {
    'dbname': 'source_db',
    'user': 'postgres',
    'password': 'secret',
    'host': 'source_postgres'
}

destination_config = {
    'dbname': 'destination_db',
    'user': 'postgres',
    'password': 'secret',
    'host': 'destination_postgres'
}

# -------- Dump --------
dump_command = [
    'pg_dump',
    '-h', source_config['host'],
    '-U', source_config['user'],
    '-d', source_config['dbname'],
    '-f', 'data_dump.sql'
]

dump_env = os.environ.copy()
dump_env['PGPASSWORD'] = source_config['password']

subprocess.run(dump_command, env=dump_env, check=True)
print("Dump completed")

# -------- Load --------
load_command = [
    'psql',
    '-h', destination_config['host'],
    '-U', destination_config['user'],
    '-d', destination_config['dbname'],
    '-f', 'data_dump.sql'
]

load_env = os.environ.copy()
load_env['PGPASSWORD'] = destination_config['password']

subprocess.run(load_command, env=load_env, check=True)
print("Load completed")

print("Ending ELT Script")
