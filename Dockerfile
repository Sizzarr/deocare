FROM python:3.10-slim

WORKDIR /app

# Copy requirements from the backend folder
COPY deocare-backend/requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy all backend files
COPY deocare-backend/ .

# Expose the port that Hugging Face Spaces uses (7860 by default)
EXPOSE 7860

# Command to run the application
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "7860"]
