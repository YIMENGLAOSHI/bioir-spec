FROM python:3.12-slim
WORKDIR /app
COPY . .
CMD ["python", "tools/bioir_check.py", "selftest"]
