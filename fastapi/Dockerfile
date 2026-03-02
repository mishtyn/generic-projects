FROM python:3.12

COPY . /home/<your-username>/<your-project-name>
WORKDIR /home/<your-username>/<your-project-name>

RUN pip install --upgrade pip
RUN pip3 install pipenv
pipenv requirements --keep-outdated > requirements.txt; \

RUN pip3 install --ignore-installed -r requirements.txt

EXPOSE 8000
ENV PYTHONPATH='../'

CMD ["bash", "start.sh"]
