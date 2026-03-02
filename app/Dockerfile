# Base Image
FROM python:3.10

# Working directory
WORKDIR /app

# Copy requirements first (for layer caching)
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy project files
COPY . .

# Expose Flask port
EXPOSE 5000

# Run with Gunicorn (Production WSGI)
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app"]