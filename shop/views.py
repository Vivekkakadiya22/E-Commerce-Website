from math import ceil
from django.conf import settings
from django.shortcuts import render, redirect
from django.http import HttpResponse
from .models import Product,Contact,Order,OrderUpdate
from paytmchecksum import PaytmChecksum
from django.views.decorators.csrf import csrf_exempt
import json
from .PayTm import Checksum
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
MERCHANT_KEY = "EAf_iZOj19wu#B5q"

def index(request):
    product =  Product.objects.all()
    # n = len(product)
   # nslides = n//4 + ceil((n/4) - (n//4))
    allp = []
    catp = Product.objects.values('category')
    cats = {items['category'] for items in catp}
    for cat in cats:
        prod = Product.objects.filter(category=cat)
        n = len(prod)
        nslides = n // 4 + ceil((n / 4) - (n // 4))
        allp.append([prod,range(1,nslides),nslides])

    params = {"allp": allp}
    return render(request, 'shop/index.html',params)

def searchmatch(query,item):
    if query in item.desc.lower() or query in item.name.lower() or query in item.category.lower():
        return True
    else:
        return False


def search(request):
    query = request.GET.get('search')
    allp = []
    catp = Product.objects.values('category')
    cats = {items['category'] for items in catp}
    for cat in cats:
        prodtemp = Product.objects.filter(category=cat)
        prod = [item for item in prodtemp if searchmatch(query, item)]
        n = len(prod)
        nslides = n // 4 + ceil((n / 4) - (n // 4))
        if len(prod) != 0:
            allp.append([prod, range(1, nslides), nslides])
    params = {"allp": allp, "msg": ""}
    if len(allp) == 0 or len(query) < 4:
        params = {"msg" : "please make sure your search query is correct."}
    return render(request, 'shop/search.html', params)


def about(request):
    return render(request, 'shop/about.html')

def contact(request):
    thanks = False
    id = None
    if request.method == "POST":
      name = request.POST.get('name','')
      email = request.POST.get('email','')
      phone = request.POST.get('phone','')
      message = request.POST.get('message','')
      contacts = Contact(name=name,email=email,phone=phone,message=message)
      contacts.save()
      thanks = True
      id = contacts.p_id
    return render(request, 'shop/contact.html',{'thanks':thanks,'id':id})

def tracker(request):
    if request.method == "POST":
      orderid = request.POST.get('orderid','')
      email = request.POST.get('email','')
      try:
          od = Order.objects.filter(p_id=orderid,email=email)
          if len(od)>0:
              update = OrderUpdate.objects.filter(order_id=orderid)
              updates = []
              for item in update:
                  updates.append({'text': item.update_desc,'time': item.timestamp})
                  response = json.dumps({"status": "success", "updates": updates, "itemjson": od[0].item_json},default=str)
              return HttpResponse(response)
          else:
              return HttpResponse('{"status": "no item"}')
      except Exception as e:
          return HttpResponse('{"status": "error"}')
    return render(request, 'shop/tracker.html')


def productview(request,myid):
    product = Product.objects.filter(p_id=myid)
    return render(request, 'shop/prodview.html',{'product':product[0]})

def checkout(request):
    thank = False  # default value
    id = None
    if request.method == "POST":
      items = request.POST.get('items','')
      amount = request.POST.get('amount','')
      name = request.POST.get('name','')
      email = request.POST.get('email','')
      address = request.POST.get('add1','') + ' ' + request.POST.get('add2','')
      city = request.POST.get('city','')
      state = request.POST.get('state','')
      zipcode = request.POST.get('zip','')
      phone = request.POST.get('p_no','')
      orders = Order(item_json=items,amount=amount,name=name,email=email,address=address,city=city,state=state,zipcode=zipcode,phone=phone)
      orders.save()
      ou = OrderUpdate(order_id= orders.p_id,update_desc='order has been placed')
      ou.save()
      #id = orders.p_id
      #thank = True
      param_dict = {

          'MID': 'hDSsMm33439078158954',
          'ORDER_ID': str(orders.p_id),
          'TXN_AMOUNT': str(amount),
          'CUST_ID': email,
          'INDUSTRY_TYPE_ID': 'Retail',
          'WEBSITE': 'WEBSTAGING',
          'CHANNEL_ID': 'WEB',
          'CALLBACK_URL': 'http://127.0.0.1:8000/shop/handlerequest/',

      }
      param_dict['CHECKSUMHASH'] = Checksum.generate_checksum(param_dict,MERCHANT_KEY)
      return render(request, 'shop/paytm.html', {'param_dict': param_dict})
    return render(request, 'shop/checkout.html')
       # return render(request, 'shop/checkout.html',{'thank':thank,'id':id})


def cart(request):
    return HttpResponse("<h1>cart</h1>")

def profile(request):
    return HttpResponse("<h1>profile</h1>")

@csrf_exempt
def handlerequest(request):
    form = request.POST
    response_dict = {}
    for i in form.keys():
        response_dict[i] = form[i]
        if i == 'CHECKSUMHASH':
            checksum = form[i]

    verify = Checksum.verify_checksum(response_dict, MERCHANT_KEY, checksum)
    if verify:
        if response_dict['RESPCODE'] == '01':
            print('order successful')
        else:
            print('order was not successful because' + response_dict['RESPMSG'])
    return render(request, 'shop/paymentstatus.html', {'response': response_dict})

def handleSignup(request):
    if request.method == 'POST':
        username = request.POST.get('username', '')
        fname = request.POST.get('fname', '')
        lname = request.POST.get('lname', '')
        email = request.POST.get('email', '')
        pwd1 = request.POST.get('pwd1', '')
        pwd2 = request.POST.get('pwd2', '')

        if len(username) > 10:
            messages.error(request, "username cannot be more than 10 characters !")
            return redirect('HomePage')

        if not username.isalnum():
            messages.error(request, "username must contain only letters !")
            return redirect('HomePage')

        if pwd1 != pwd2:
            messages.error(request, "passwords don't match")
            return redirect('HomePage')

        myuser = User.objects.create_user(username, email, pwd1)
        myuser.first_name = fname
        myuser.last_name = lname
        myuser.save()
        messages.success(request, "Your account has been created successfully !")
        return redirect('HomePage')
    else:
        return HttpResponse("404 - Not found")


def handlelogin(request):
    if request.method == 'POST':
        loginusername = request.POST.get('loginusername', '')
        loginpassword = request.POST.get('loginpwd', '')

        user = authenticate(username=loginusername, password=loginpassword)
        if user is not None:
            login(request, user)
            messages.success(request, "Successfully Logged In")
            return redirect('HomePage')
        else:
            messages.error(request, "Invalid credentials! Please try again")
            return redirect('HomePage')

    return HttpResponse("404 - Not found")

def handlelogout(request):
    logout(request)
    messages.success(request, "Successfully logged out")
    return redirect('HomePage')