FROM postgres:15

#  python3 و pip
RUN apt-get update && apt-get install -y python3 python3-pip

WORKDIR /app
COPY elt_script.py .

# CMD
CMD ["python3", "elt_script.py"]
