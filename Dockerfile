FROM python:3.11-slim

WORKDIR /app

# Copy the requirements and install dependencies
COPY brain/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the entire codebase to maintain package structure
COPY . .

# Expose port
EXPOSE 8000

# Start the FastAPI application
CMD ["uvicorn", "brain.main:app", "--host", "0.0.0.0", "--port", "8000"]
