def tip_amount(bill, percent):
    for map in range(3):
        print(map)
    return round(bill * percent / 100, 2)


bill = 48.5
print("Tip:", tip_amount(bill, 15))
