from django.shortcuts import render,get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from ..models import Category, Product, Cart, CartItem, Order, OrderItem,orderDetails,OrderStatus
from django.contrib import messages
from django.contrib import messages
from django.contrib.auth import get_user_model
import random
from django.http import JsonResponse
from django.core.paginator import Paginator

def home(request):
    # 1️⃣ Get all products
    products = Product.objects.all()
    
    # 2️⃣ Filter by category if provided
    category_id = request.GET.get('category')
    if category_id:
        products = products.filter(category_id=category_id)
    
    # 3️⃣ Filter by price range
    min_price = request.GET.get('min_price')
    if min_price:
        products = products.filter(price__gte=min_price)
    
    max_price = request.GET.get('max_price')
    if max_price:
        products = products.filter(price__lte=max_price)
    
    # 4️⃣ Filter by search query
    query = request.GET.get('q')
    if query:
        products = products.filter(name__icontains=query)
        
    # 5️⃣ Latest 10 products
    latest_products = Product.objects.order_by('-created_at')[:4]  # Assuming you have 'created_at' field
    
    # 6️⃣ Random 10–20 products
    all_products_ids = list(Product.objects.values_list('id', flat=True))
    random_ids = random.sample(all_products_ids, min(len(all_products_ids), random.randint(10, 15)))
    random_products = Product.objects.filter(id__in=random_ids)
    
    # 7️⃣ Categories
    categories = Category.objects.all()
    products = products[:6]
    return render(request, 'home.html', {
        'latest_products': latest_products,
        'random_products': random_products,
        'filtered_products': products,  # Category/price/search filtered products
        'categories': categories
    })

@login_required
def cart(request):
    """
    Handles both GET and POST for the cart.
    GET: Display all cart items
    POST: Add a product to the cart (or increase quantity)
    """

    # 1️⃣ Ensure a Cart exists
    if request.user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(user=request.user)
    else:
        cart_id = request.session.get('cart_id')
        if cart_id:
            cart = Cart.objects.filter(id=cart_id).first()
            if not cart:
                cart = Cart.objects.create()
                request.session['cart_id'] = cart.id
        else:
            cart = Cart.objects.create()
            request.session['cart_id'] = cart.id

    # 2️⃣ Handle POST: Add product to cart
    if request.method == "POST":
        product_id = request.POST.get("product_id")
        if not product_id:
            return redirect('cart')  # No product provided

        product = get_object_or_404(Product, id=product_id)

        # ✅ Ensure CartItem always has a cart assigned
        cart_item, created = CartItem.objects.get_or_create(
            cart=cart,
            product=product
        )

        if not created:
            # Increase quantity if stock allows
            if cart_item.quantity < product.stock:
                cart_item.quantity += 1
        else:
            cart_item.quantity = 1

        cart_item.save()
        return redirect('cart')

    # 3️⃣ GET: Show cart items
    cart_items = cart.items.all()
    total_price = cart.total_price() if hasattr(cart, "total_price") else 0

    return render(request, 'cart.html', {
        'cart': cart,
        'cart_items': cart_items,
        'total_price': total_price
    })



User = get_user_model()

@login_required
def checkout(request, cart_id):
    cart = get_object_or_404(Cart, id=cart_id)

    if request.method == "POST":
        if not cart.items.exists():
            messages.error(request, "Your cart is empty.")
            return redirect('cart')

        address = request.POST.get('address')
        phone = request.POST.get('phone')
        full_name = request.POST.get('full_name')
        
        order = Order.objects.create(
            user=request.user if request.user.is_authenticated else None,
            total_amount=cart.total_price()
        )
        order_details = orderDetails.objects.create(
            order=order,
            address=address,
            phone=phone,
            full_name=full_name
        )
        order_details.save()

        # 2️⃣ Move cart items to order items
        for item in cart.items.all():
            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
                price=item.product.price,
            )

        # 3️⃣ Clear the cart
        cart.items.all().delete()

        messages.success(request, "Order placed successfully!")
        return redirect('cart')

    return redirect('cart')


def remove_from_cart(request, item_id):
    if request.method == "POST":
        if request.user.is_authenticated:
            cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
        else:
            cart_id = request.session.get('cart_id')
            if not cart_id:
                messages.error(request, "No cart found.")
                return redirect('cart')
            cart_item = get_object_or_404(CartItem, id=item_id, cart__id=cart_id)

        cart_item.delete()
        messages.success(request, "Item removed from cart.")
        return redirect('cart')
    else:
        messages.error(request, "Invalid request method.")
        return redirect('cart')

def your_orders(request):
    if request.user.is_authenticated:
        orders = Order.objects.filter(user=request.user)
        order_items = OrderItem.objects.filter(order__in=orders)

        for order in orders:
            # Recalculate total from order_items
            total = sum(item.price * item.quantity for item in order.order_items.all())
            order.total_amount = total
            order.save()

            # Delete order if it has no items
            if not order.order_items.exists():
                order.delete()

        return render(request, 'user_orders.html', {'orders': orders, 'order_items': order_items})

    else:
        messages.error(request, "You need to be logged in to view your orders.")
        return redirect('account_login')


def cancel_order(request, product_id):
    if request.method == "POST":

        order_item = OrderItem.objects.filter(product_id=product_id, order__status=OrderStatus.PENDING).first()
        print(order_item)
        if order_item is None:
            messages.error(request, "Order cannot be canceled.")
            return redirect('your_orders')
        
        order_item.delete()
        messages.success(request, "Order canceled successfully.")

        return redirect('your_orders')
    
def single_product(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    return render(request, 'single_product.html', {'product': product})

def products(request):
    products_qs = Product.objects.all()
    categories = Category.objects.all()

    # Filter by category
    category_id = request.GET.get('category')
    if category_id:
        products_qs = products_qs.filter(category_id=category_id)
    
    # Filter by min price
    min_price = request.GET.get('min_price')
    if min_price:
        products_qs = products_qs.filter(price__gte=min_price)
    
    # Filter by max price
    max_price = request.GET.get('max_price')
    if max_price:
        products_qs = products_qs.filter(price__lte=max_price)

    # Search filter
    query = request.GET.get('q')
    if query:
        products_qs = products_qs.filter(name__icontains=query)

    # ✅ Add pagination
    paginator = Paginator(products_qs, 12)  # 12 products per page
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(request, "products.html", {
        "products": page_obj,   # paginated products
        "categories": categories,
        "page_obj": page_obj,   # for pagination controls
    })

def product_suggestions(request):
    """
    Returns up to 5 product suggestions matching the query parameter 'q'.
    """
    query = request.GET.get('q', '').strip()
    suggestions = []

    if query:
        products = Product.objects.filter(name__icontains=query)[:5]  # Limit to 5 suggestions
        suggestions = list(products.values('id', 'name'))  # Return only id and name

    return JsonResponse(suggestions, safe=False)

def searched_products(request):
    """
    Returns a list of products matching the search query.
    """
    query = request.GET.get('q', '').strip()
    products = []

    if query:
        products = Product.objects.filter(name__icontains=query)

    return render(request, 'searched_products.html', {'products': products, 'query': query})

def about(request):
    return render(request,'about.html')