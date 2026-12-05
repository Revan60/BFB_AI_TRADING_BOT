from trading.portfolio import (
    get_detailed_portfolio
)

positions = get_detailed_portfolio()

for position in positions:

    print()

    print("Səhm:", position[0])
    print("Miqdar:", position[1])

    print(
        "Orta Qiymət:",
        position[2]
    )

    print(
        "Mövqe Dəyəri:",
        position[3]
    )