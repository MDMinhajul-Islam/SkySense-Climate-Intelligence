FROM python:3.10-slim
WORKDIR /app
COPY requirements.txt pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir -r requirements.txt && pip install --no-build-isolation .
COPY dashboard ./dashboard
COPY data/processed ./data/processed
COPY reports ./reports
EXPOSE 8501
CMD ["streamlit", "run", "dashboard/app.py", "--server.address=0.0.0.0"]

