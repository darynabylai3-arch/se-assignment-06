import sys

from . import check_order


def main(argv):
    if len(argv) != 3:
        print("Usage: python -m orderchecker <item_name> <requested_qty> <stock_qty>")
        return 2
    item, requested_raw, stock_raw = argv
    print(check_order(item, requested_raw, stock_raw))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
