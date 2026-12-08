Create environment Commands:

python -m venv env
.\env\Scripts\Activate.ps1

Download Libraries 

pip install -r requirements.txt


To query into DB with programs

cd backend

python manage.py import_programs


Weather API call endpoint:

program/weather?location=CITY,%20COUNTRY