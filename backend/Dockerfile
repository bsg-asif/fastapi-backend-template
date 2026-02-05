FROM python:3.12

WORKDIR /backend-template/app/

RUN ls -lha
COPY ./requirements.txt requirements.txt
RUN python -m pip install --upgrade pip
RUN apt-get update && apt-get install -y libgl1-mesa-glx
RUN python -m pip install -r requirements.txt
RUN ls -lha

WORKDIR /backend-template/
COPY . .

ENV PYTHONPATH=/backend-template

CMD alembic upgrade head && python main.py
