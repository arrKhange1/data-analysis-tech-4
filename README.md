# Лабораторная работа №4. Использование библиотеки pandas

Дисциплина — Технологии анализа данных Datamining.

## Как запустить

Установить Python и выполнить команды из папки проекта. Исходные файлы лежат в папке `data`.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python olympics.py
python telecom.py
python formula1.py
```

## Задания

- `olympics.py` считает статистику по олимпийцам, выводит таблицы по медалям и сохраняет гистограмму возраста керлингистов в `results/curling_2014.png`.
- `telecom.py` сравнивает активных и ушедших клиентов, строит простой прогноз оттока и считает ошибки.
- `formula1.py` разбирает таблицу чемпионов по сезонам. По умолчанию используется копия таблицы от 2 декабря 2026 года. Чтобы взять свежие данные, запустить `python formula1.py --online`. [Источник таблицы](https://en.wikipedia.org/wiki/List_of_Formula_One_World_Drivers%27_Champions#By_season)

Отчёт доступен в форматах [PDF](report/ХалиловАА_Отчет_ЛР4.pdf) и [Word](report/ХалиловАА_Отчет_ЛР4.docx).
