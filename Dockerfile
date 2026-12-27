FROM python:3.12-slim
WORKDIR /opt/codelens
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
ENV CODELENS_DATA=/tmp/codelens PYTHONDONTWRITEBYTECODE=1
USER 65532:65532
ENTRYPOINT ["python","export.py"]
CMD ["demo","/out/report.html","--stages"]
