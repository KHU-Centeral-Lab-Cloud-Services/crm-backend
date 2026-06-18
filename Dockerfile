FROM python:3.13-slim-bookworm

ENV TZ=Asia/Tehran
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

RUN ln -snf /usr/share/zoneinfo/$TZ /etc/localtime && echo $TZ > /etc/timezone

WORKDIR /opt/app

RUN apt-get update && apt-get install -y --no-install-recommends \
    vim \
    iputils-ping \
    net-tools \
    curl \
    build-essential \
    gcc \
    pkg-config \
    default-libmysqlclient-dev \
    && rm -rf /var/lib/apt/lists/*


# Create virtual environment
RUN python3 -m venv venv

ENV PATH="/opt/app/venv/bin:$PATH"

COPY requirements-prod.txt .

RUN pip install --upgrade pip && pip install -r requirements-prod.txt

COPY . .

# RUN python3 manage.py collectstatic --no-input

# Entrypoint
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

ENTRYPOINT ["/entrypoint.sh"]
CMD ["gunicorn", "labs_customer_service.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "9"]

