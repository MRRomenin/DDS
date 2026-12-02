FROM python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

WORKDIR /DDS

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN python manage.py collectstatic --noinput

ENTRYPOINT ["sh", "-c", "python manage.py makemigrations && python manage.py migrate --noinput && exec gunicorn DDS_project.wsgi:application --bind 0.0.0.0:8000"]