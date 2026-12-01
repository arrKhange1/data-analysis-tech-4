from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parent
MINUTES = ["Total day minutes", "Total eve minutes", "Total night minutes"]
CALLS = ["Total day calls", "Total eve calls", "Total night calls"]
SUPPORT = "Customer service calls"
ROAMING = "International plan"
COLUMNS = [
    "State", "Area code", ROAMING, "Number vmail messages",
    *MINUTES, *CALLS, SUPPORT, "Churn",
]
AVERAGE = "Средняя длительность звонка"
PREDICTED = "Прогнозируемый отток"


def churn_table(groups, churn):
    counts = pd.crosstab(groups, churn)
    counts = counts.reindex(columns=[False, True], fill_value=0)
    share = counts[True].div(counts.sum(axis=1)).mul(100)
    return counts.assign(Отток_проц=share)


def main():
    clients = pd.read_csv(ROOT / "data" / "telecom_churn.csv", usecols=COLUMNS)
    print("1. Общая информация")
    clients.info(show_counts=True)
    print("Всего пропусков:", clients.isna().sum().sum())

    churn = clients["Churn"]
    counts = churn.value_counts().sort_index()
    shares = churn.value_counts(normalize=True).sort_index().mul(100)
    print("\n2. Активные и потерянные клиенты")
    print(pd.DataFrame({"Клиенты": counts, "Доля_проц": shares.round(2)}))

    print("\n3. Десять наибольших средних длительностей")
    minutes = clients[MINUTES].sum(axis=1)
    calls = clients[CALLS].sum(axis=1)
    clients[AVERAGE] = minutes.div(calls.where(calls.gt(0)))
    print(clients.nlargest(10, AVERAGE).round(3).to_string())

    by_churn = clients.groupby("Churn")
    print("\n4. Средняя длительность звонка, мин")
    print(by_churn[AVERAGE].mean().round(3))
    print("\n5. Среднее число звонков в поддержку")
    print(by_churn[SUPPORT].mean().round(3))

    support_table = churn_table(clients[SUPPORT], churn)
    print("\n6. Отток по числу звонков в поддержку")
    print(support_table.round(2))
    threshold = support_table.index[support_table["Отток_проц"].gt(40)].min()
    print("Первое значение с оттоком выше 40%:", threshold)

    print("\n7. Отток по наличию роуминга")
    print(churn_table(clients[ROAMING], churn).round(2))

    # Считаем клиента в группе риска, если сработало хотя бы одно условие.
    frequent_calls = clients[SUPPORT].ge(threshold)
    clients[PREDICTED] = frequent_calls | clients[ROAMING].eq("Yes")
    matrix = pd.crosstab(churn, clients[PREDICTED]).reindex(
        index=[False, True], columns=[False, True], fill_value=0
    )
    fp = matrix.loc[False, True]
    fn = matrix.loc[True, False]
    print("\n8. Строки — факт, столбцы — прогноз")
    print(matrix)
    fp_rate = fp / counts[False]
    print(f"Ложноположительные: {fp} из {counts[False]} ({fp_rate:.2%})")
    fn_rate = fn / counts[True]
    print(f"Ложноотрицательные: {fn} из {counts[True]} ({fn_rate:.2%})")


if __name__ == "__main__":
    main()
