from pathlib import Path

import pandas as pd
from matplotlib.figure import Figure


ROOT = Path(__file__).resolve().parent


def main():
    athletes = pd.read_csv(ROOT / "data" / "athlete_events.csv")
    counts = pd.DataFrame({
        "Заполнено": athletes.count(),
        "Пропуски": athletes.isna().sum(),
    })
    print("1. Размер таблицы:", athletes.shape)
    print("\n2. Заполненность данных")
    print(counts)
    print("Больше всего пропусков:", counts["Пропуски"].idxmax())

    print("\n3. Статистика по возрасту, росту и весу")
    print(athletes[["Age", "Height", "Weight"]].describe().round(2))

    games_1992 = athletes.loc[athletes["Year"].eq(1992)]
    youngest = games_1992.loc[games_1992["Age"].eq(games_1992["Age"].min())]
    print("\n4.1. Самые молодые участники в 1992 году")
    youngest_events = youngest[["Name", "Age", "Event"]].drop_duplicates()
    print(youngest_events.to_string(index=False))

    sports = sorted(athletes["Sport"].dropna().unique())
    print(f"\n4.2. Виды спорта ({len(sports)})")
    print(", ".join(sports))

    tennis = athletes.loc[
        athletes["Year"].eq(2000)
        & athletes["Sex"].eq("F")
        & athletes["Sport"].eq("Tennis")
    ]
    # Участница одиночного и парного турниров считается один раз.
    unique_tennis = tennis.drop_duplicates("ID")
    mean_height = unique_tennis["Height"].mean()
    print(f"\n4.3. Средний рост теннисисток: {mean_height:.2f} см")
    print(f"Если считать по строкам: {tennis['Height'].mean():.2f} см")

    gold = athletes.loc[
        athletes["Year"].eq(2008)
        & athletes["NOC"].eq("CHN")
        & athletes["Sport"].eq("Table Tennis")
        & athletes["Medal"].eq("Gold")
    ]
    print(f"\n4.4. Золото Китая: {gold['Event'].nunique()} дисциплины, "
          f"{len(gold)} медальных записей")

    summer = athletes.loc[athletes["Season"].eq("Summer")]
    sport_counts = summer.groupby("Year")["Sport"].nunique().loc[[1988, 2004]]
    print("\n4.5. Число видов спорта на летних играх")
    print(sport_counts)
    print("Изменение:", sport_counts.loc[2004] - sport_counts.loc[1988])

    curlers = athletes.loc[
        athletes["Year"].eq(2014) & athletes["Sex"].eq("M")
        & athletes["Sport"].eq("Curling")
    ].drop_duplicates("ID")
    ages = curlers["Age"].dropna()
    print(f"\n4.6. Возраст известен для {len(ages)} из {len(curlers)} "
          "керлингистов")
    results = ROOT / "results"
    results.mkdir(exist_ok=True)
    figure = Figure(figsize=(7, 3.5), layout="constrained")
    axis = figure.subplots()
    axis.hist(ages, color="#426a90", edgecolor="white")
    axis.set(xlabel="Возраст, лет", ylabel="Спортсмены")
    axis.grid(axis="y", alpha=0.25)
    figure.savefig(results / "curling_2014.png", dpi=180)

    winter_2006 = athletes.loc[athletes["Games"].eq("2006 Winter")]
    by_country = winter_2006.groupby("NOC").agg(
        Медали=("Medal", "count"),
        Средний_возраст=("Age", "mean"),
    )
    print("\n4.7. Медальные записи и средний возраст по странам")
    print(by_country.loc[by_country["Медали"].gt(0)].round(2))

    # В командных дисциплинах медаль записана на каждого спортсмена.
    medals = winter_2006.dropna(subset=["Medal"]).pivot_table(
        index="NOC", columns="Medal", values="ID", aggfunc="count", fill_value=0
    )
    print("\n4.8. Число медальных записей по достоинству")
    print(medals[["Gold", "Silver", "Bronze"]])


if __name__ == "__main__":
    main()
