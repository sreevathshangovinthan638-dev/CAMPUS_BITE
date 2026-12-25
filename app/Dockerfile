FROM python:3.14-slim
ENV OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 CLOUD_DEMO=1
RUN useradd -m -u 1000 demo
WORKDIR /home/demo/app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY --chown=demo:demo . .
RUN mkdir -p staticfiles && chown demo:demo staticfiles
USER demo
CMD ["sh","start.sh"]
