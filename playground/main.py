"""Run the practice shop:  python3 main.py"""

from inventory import find_item, load_items
from pricing import order_total
from report import category_summary, price_list, stock_report


def main():
    items = load_items()

    print("STOCK")
    print(stock_report(items))
    print()

    print("PRICES (with tax)")
    print(price_list(items))
    print()

    print(category_summary(items, "fruit"))
    print(category_summary(items, "dairy"))
    print()

    apple = find_item(items, "apple")
    milk = find_item(items, "milk")
    basket = [(apple.price, 12), (milk.price, 2)]
    print(f"Basket total: {order_total(basket):.2f}")


if __name__ == "__main__":
    main()
