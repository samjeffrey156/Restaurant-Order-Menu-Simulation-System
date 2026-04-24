from django.shortcuts import render, redirect
from django.urls import reverse
from .engine import (
    MenuCatalog, DineInOrder, TakeawayOrder, DeliveryOrder,
    DISCOUNTS, init_order_counter, save_order_to_csv,
    BaseOrder
)

# Instantiate the menu globally for the app
menu = MenuCatalog()
init_order_counter()

def init_cart(request):
    if 'cart' not in request.session:
        request.session['cart'] = []

def home_view(request):
    return render(request, 'simulation/home.html')

def menu_view(request):
    items = menu.get_all_items()
    categorized = {}
    for item in items:
        cat = item.get_category()
        if cat not in categorized:
            categorized[cat] = []
        categorized[cat].append(item)
    
    return render(request, 'simulation/menu.html', {'categorized_menu': categorized})

def add_to_cart_view(request, item_id):
    init_cart(request)
    item = menu.get_item(item_id)
    if item:
        cart = request.session['cart']
        cart.append(item_id)
        request.session['cart'] = cart
    return redirect('menu')

def cart_view(request):
    init_cart(request)
    cart_ids = request.session['cart']
    cart_items = []
    subtotal = 0
    
    for idx, item_id in enumerate(cart_ids):
        item = menu.get_item(item_id)
        if item:
            cart_items.append({'index': idx, 'item': item})
            subtotal += item.get_price()
            
    return render(request, 'simulation/cart.html', {
        'cart_items': cart_items,
        'subtotal': round(subtotal, 2),
        'cart_count': len(cart_ids)
    })

def remove_from_cart_view(request, index):
    init_cart(request)
    cart = request.session['cart']
    if 0 <= index < len(cart):
        cart.pop(index)
        request.session['cart'] = cart
    return redirect('cart')

def checkout_view(request):
    init_cart(request)
    cart_ids = request.session['cart']
    if not cart_ids:
        return redirect('menu')

    if request.method == 'POST':
        customer_name = request.POST.get('customer_name', 'Guest').strip() or 'Guest'
        order_type = request.POST.get('order_type')
        discount_type = request.POST.get('discount_type', '1')
        
        discount = DISCOUNTS.get(discount_type, DISCOUNTS['1'])
        
        order = None
        if order_type == '1':
            table_no = int(request.POST.get('table_no', 1))
            order = DineInOrder(customer_name, table_no, discount)
        elif order_type == '2':
            order = TakeawayOrder(customer_name, discount)
        elif order_type == '3':
            address = request.POST.get('address', 'Not Provided').strip() or 'Not Provided'
            order = DeliveryOrder(customer_name, address, discount)
        
        if order:
            for item_id in cart_ids:
                item = menu.get_item(item_id)
                if item:
                    order.add_item(item)
            
            save_order_to_csv(order)
            
            # Save invoice to session
            bill = order.calculate_bill()
            # serialize the items because BaseMenuItem is not JSON serializable easily in sessions
            bill['items'] = [i.to_dict() for i in bill['items']]
            request.session['invoice'] = bill
            request.session['cart'] = [] # clear cart
            
            return redirect('invoice')

    return render(request, 'simulation/checkout.html', {
        'cart_count': len(cart_ids),
        'discounts': DISCOUNTS
    })

def invoice_view(request):
    invoice = request.session.get('invoice')
    if not invoice:
        return redirect('home')
        
    return render(request, 'simulation/invoice.html', {'bill': invoice})
