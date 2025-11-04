
from django.urls import path
from . import views

urlpatterns = [
    path('', views.index,name="HomePage"),
    path('about/', views.about, name="about"),
    path('contact/', views.contact, name="contact"),
    path('tracker/', views.tracker, name="tracker"),
    path('search/', views.search, name="search"),
    path('productview/<int:myid>', views.productview, name="productview"),
    path('checkout/', views.checkout, name="checkout"),
    path('cart/', views.cart, name="cart"),
    path('profile/', views.profile, name="profile"),
    path('handlerequest/', views.handlerequest, name="handlerequest"),
    path('signup/', views.handleSignup, name="signup"),
    path('login/', views.handlelogin, name="handlelogin"),
    path('logout/', views.handlelogout, name="handlelogout"),
]
