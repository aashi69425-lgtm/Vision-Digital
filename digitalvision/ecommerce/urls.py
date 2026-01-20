from django.urls import path
from .views.views import home,cart,checkout,remove_from_cart,your_orders,single_product,products,product_suggestions,searched_products,cancel_order,about
from .views.adminviews import admin_views,add_product,admin_single_product,admin_products,delete_product,edit_product,single_orders,orders,delete_order
urlpatterns = [
    path('', home, name='home'),
    path("cart/", cart, name="cart"),
    path('checkout/<int:cart_id>/', checkout, name='checkout'),
    path('remove-from-cart/<int:item_id>/', remove_from_cart, name='remove_from_cart'),

    path('your-orders/', your_orders, name='your_orders'),
    path('cancel-order/<int:product_id>/', cancel_order, name='cancel_order'),
    path('product/<int:product_id>/', single_product, name='single_product'),
    path('products/', products, name='products'),
    path('api/suggestions/', product_suggestions, name='product_suggestions'),
    path('searched-products/', searched_products, name='searched_products'),
    path('about/',about,name='about'),

    path("add_product/",add_product , name="add_product"),
    path('admin-dasboard/', admin_views, name='admin_dashboard'),
    path('admin-products',admin_products,name="admin_products"),
    path('admin-single-page/<int:product_id>',admin_single_product,name="admin_single_product"),
    path('delete-prodcut/<int:product_id>',delete_product,name="delete_product"),
    path('edit-prodcut/<int:product_id>',edit_product,name="edit_product"),
    path('view-order/<int:order_id>',single_orders,name='single_view_order'),
    path('view-orders/',orders,name="view_orders"),
    path('delete-order/<int:order_id>',delete_order,name='delete_order')


]