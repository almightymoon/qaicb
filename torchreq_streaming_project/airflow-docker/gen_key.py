# torchreq_streaming_project/airflow-docker/gen_key.py

from cryptography.fernet import Fernet
print(Fernet.generate_key().decode())