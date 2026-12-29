# A statistical-validity lab: run many simulated experiments and check that the test's false-positive
# rate sits near alpha under the null and that it has power to detect a real effect. CPU only.
FROM python:3.13-slim

WORKDIR /app
COPY pyproject.toml README.md LICENSE ./
COPY src ./src
RUN pip install --no-cache-dir ".[measure]"

COPY lab/run_lab.sh /usr/local/bin/run_lab.sh
RUN chmod +x /usr/local/bin/run_lab.sh

WORKDIR /work
CMD ["/usr/local/bin/run_lab.sh"]
