FROM arm64v8/python:3.9-slim-bookworm

RUN python --version

RUN apt-get update && \
    apt-get install -y libgdal-dev ffmpeg libsm6 libxext6 && \
    pip install --upgrade pip && \
    pip install GDAL==3.2.2.1

RUN pip install --upgrade pip && pip install inference opencv-python pySerial

COPY . .

CMD [ "python3", "-u", "test.py" ]
