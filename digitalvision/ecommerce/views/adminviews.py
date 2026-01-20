from django.shortcuts import render,redirect,get_object_or_404
from ..models import Category, Product, Cart, CartItem, Order, OrderItem,orderDetails,OrderStatus
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Sum, F, FloatField
from django.core.paginator import Paginator

@staff_member_required
def admin_views(request):
    orders = Order.objects.filter(status = OrderStatus.DELIVERED)
    total_earnings = orders.aggregate(
        total=Sum(F("total_amount"), output_field=FloatField())
    )["total"] or 0 
    categories = Category.objects.all()
    return render(request, 'admin/admin_dashboard.html', {
        'categories': categories,
        'products': Product.objects.all()[:10],
        'carts': Cart.objects.all(),
        'orders': Order.objects.all().order_by('-created_at'),
        'total_earnings':total_earnings
        })

@staff_member_required
def admin_products(request):
    products = Product.objects.all()
    categories = Category.objects.all()

    # --- Filters ---
    category_id = request.GET.get('category')
    if category_id:
        products = products.filter(category_id=category_id)
    
    min_price = request.GET.get('min_price')
    if min_price:
        products = products.filter(price__gte=min_price)
    
    max_price = request.GET.get('max_price')
    if max_price:
        products = products.filter(price__lte=max_price)

    query = request.GET.get('q')
    if query:
        products = products.filter(name__icontains=query)

    # --- Pagination ---
    paginator = Paginator(products, 10)  # 10 products per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(
        request,
        'admin/products.html',
        {
            'page_obj': page_obj,
            'products':products,
            'categories': categories
        }
    )

@staff_member_required
def add_product(request):
    if request.method == "POST":
        name = request.POST.get('name')
        description = request.POST.get('description')
        price = request.POST.get('price')
        stock = request.POST.get('stock')
        category_name = request.POST.get('category')
        image = request.FILES.get('image')
        category, created = Category.objects.get_or_create(name=category_name)
        product = Product.objects.create(
            name=name,
            description=description,
            price=price,
            stock=stock,
            category=category,
            image = image
        )
        product.save()
        return redirect('admin_dashboard')

    categories = Category.objects.all()
    return redirect('admin_dashboard', {'categories': categories})
@staff_member_required
def delete_product(request,product_id):
    product = get_object_or_404(Product,id = product_id)
    product.delete()
    return redirect('admin_dashboard')

@staff_member_required
def edit_product(request,product_id):
    product = get_object_or_404(Product,id=product_id)

    if request.method == "POST":
        product.name = request.POST.get("name") or product.name
        product.description = request.POST.get("description") or product.description
        product.price = request.POST.get("price") or product.price
        product.stock = request.POST.get("stock") or product.stock
        product.category_id = request.POST.get("category") or product.category_id

        if "image" in request.FILES:
            product.image = request.FILES["image"]

        product.save()
        
    return redirect("admin_single_product", product_id=product.id)

        
@staff_member_required
def admin_single_product(request,product_id):
    product = get_object_or_404(Product,id = product_id)
    return render(request,"admin/admin_single_product.html",{'product':product})

@staff_member_required
def single_orders(request,order_id):
    order = get_object_or_404(Order,id = order_id)
    if request.method == "POST":
        order_status = request.POST.get('order_status') 
        order.status = order_status
        order.save()
        return redirect("single_view_order", order_id=order.id)
        

    
    order_items = OrderItem.objects.filter(order=order)
    order_details = orderDetails.objects.filter(order=order)

    content = {'order':order,'order_items':order_items,'order_details':order_details,"order_status_choices":OrderStatus.choices}
    
    return render(request,"admin/orders.html",content)

@staff_member_required
def orders(request):
    # get status from the URL (?status=DELIVERED)
    status = request.GET.get("status")

    if status:
        orders_qs = Order.objects.filter(status=status)
    else:
        orders_qs = Order.objects.all()

    # calculate total earnings
    total_earnings = orders_qs.filter(status=OrderStatus.DELIVERED).aggregate(
        total=Sum("total_amount", output_field=FloatField())
    )["total"] or 0

    # apply pagination
    paginator = Paginator(orders_qs.order_by("-created_at"), 10)  # 10 orders per page
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(request, "admin/allorders.html", {
        "categories": Category.objects.all(),
        "products": Product.objects.all()[:10],
        "carts": Cart.objects.all(),
        "orders": page_obj,  # ✅ use paginated orders
        "total_earnings": total_earnings,
        "page_obj": page_obj,  # ✅ send page_obj for pagination controls
    })

def delete_order(request,order_id):
    order = get_object_or_404(Order,id = order_id)
    if order:
        order.delete()
    return redirect('view_orders')