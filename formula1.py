import argparse
from io import StringIO
from pathlib import Path
from urllib.request import Request, urlopen

import pandas as pd
from lxml import html


ROOT = Path(__file__).resolve().parent
SOURCE = (
    "https://en.wikipedia.org/wiki/"
    "List_of_Formula_One_World_Drivers%27_Champions"
)


def load_champions(online):
    if online:
        headers = {"User-Agent": "Lab04DataAnalysis/1.0"}
        request = Request(SOURCE, headers=headers)
        with urlopen(request, timeout=30) as response:
            page = html.fromstring(response.read())
    else:
        page = html.parse(ROOT / "data" / "f1_by_season.html")

    table = page.xpath("//table[caption[contains(., 'Champions by season')]]")[0]
    for note in table.xpath(".//sup"):
        note.drop_tree()

    data = pd.read_html(StringIO(html.tostring(table, encoding="unicode")))[0]
    data.columns = data.columns.get_level_values(-1)
    season = pd.to_numeric(data["Season"], errors="coerce")
    # У строк из подвала вместо года стоят повторные заголовки или пропуски.
    data = data.loc[season.notna()].copy()
    data["Season"] = season.dropna().astype(int)
    numbers = [
        "Age", "Poles", "Wins", "Podiums", "Fastest laps", "Points",
        "# of rounds remaining", "Margin", "% Margin",
    ]
    data[numbers] = data[numbers].apply(pd.to_numeric, errors="coerce")
    shares = data["% Points"].str.extract(r"^([\d.]+)(?:\s*\(([\d.]+)\))?")
    data["% Points"] = pd.to_numeric(shares[0])
    data["% Points outright"] = pd.to_numeric(shares[1])
    races = data["Clinched"].str.extract(r"of\s+(\d+)", expand=False)
    data["Races"] = races.astype(int)
    return data


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--online", action="store_true", help="Загрузить таблицу с Wikipedia"
    )
    args = parser.parse_args()
    data = load_champions(args.online)
    print("1–3. Первые строки после очистки")
    print(data.head().to_string(index=False))
    print("\nТипы данных")
    print(data.dtypes)

    # Титул Фанхио 1954 года записан за двумя конструкторами.
    champions = data.drop_duplicates("Season").sort_values("Season")
    print(f"\nСезоны: {champions['Season'].min()}–{champions['Season'].max()}, "
          f"титулов: {len(champions)}")
    print("\n4.1. Средний, минимальный и максимальный возраст")
    print(champions["Age"].agg(["mean", "min", "max"]).round(2))

    titles_by_team = data.groupby("Chassis")["Season"].nunique()
    print("\n4.2. Конструкторы с максимальным числом титулов")
    print(titles_by_team[titles_by_team.eq(titles_by_team.max())])

    titles_by_driver = champions["Driver"].value_counts()
    print("\n4.3. Гонщики с максимальным числом титулов")
    print(titles_by_driver[titles_by_driver.eq(titles_by_driver.max())])

    win_share = champions["Wins"].div(champions["Races"])
    columns = ["Season", "Driver", "Wins", "Races"]
    few_wins = champions.loc[win_share.lt(0.30), columns]
    print("\n4.4. Чемпионы, выигравшие менее 30% гонок")
    few_wins = few_wins.assign(Процент=win_share.mul(100).round(2))
    print(few_wins.to_string(index=False))

    driver_years = champions.groupby("Driver")["Season"]
    gap = driver_years.diff()
    former = driver_years.shift()
    longest = champions.loc[gap.eq(gap.max()), ["Driver", "Season"]]
    print("\n4.5. Максимальный перерыв между титулами")
    print(longest.assign(Предыдущий=former.astype("Int64"),
                         Перерыв=gap.astype("Int64")).to_string(index=False))


if __name__ == "__main__":
    main()
