from django import template

register = template.Library()


@register.filter
def multiply(value, arg):
    return float(value) * float(arg)


@register.filter
def calculate_total(order_group, products):
    total = 0
    for order_item in order_group:
        for product in products:
            if order_item["product_id"] == product["id"]:
                total += float(product["cost"]) * order_item["quantity"]
                break
    return f"{total:.2f}"
