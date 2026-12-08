
FROM python:3.13-slim

WORKDIR /code

# Install available security updates for Debian packages
RUN apt-get update && \
    apt-get upgrade -y && \
    rm -rf /var/lib/apt/lists/*

# Install application dependencies
COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# Update packages identified by Docker Scout
RUN python -m pip install --no-cache-dir --upgrade \
    "msgpack>=1.2.3" \
    "urllib3>=2.8.0" \
    "setuptools>=78.1.1"
    RUN python -m pip uninstall -y pip

# Copy application source code
COPY . .

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
