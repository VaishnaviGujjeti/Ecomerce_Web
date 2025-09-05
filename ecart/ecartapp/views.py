from django.shortcuts import render,redirect,HttpResponse
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from ecartapp.models import product, Cart, Order
from django.db.models import Q
import random
import razorpay
from django.core.mail import send_mail

# Create your views here.
def home(request):
    userid=request.user.id
    uname=request.user.username
    print("User id is:",userid)
    print("Username:",uname)
    print("Result is:",request.user.is_authenticated)
    context={}
    p=product.objects.filter(is_active=True)
    context['products']=p
    print(p)
    return render(request,'index.html',context)

def catfilter(request,cv):
    q1=Q(is_active=True)
    q2=Q(cat=cv)
    p=product.objects.filter(q1 & q2)
    print(p)
    context={}
    context['products']=p
    return render(request,'index.html',context)

def sort(request,sv):
    if sv=='0':
        col='price'
    else:
        col='-price'

    p=product.objects.filter(is_active=True).order_by(col)
    context={}
    context['products']=p
    return render(request,'index.html',context)

def range(request):
    min=request.GET['min']
    max=request.GET['max']
    q1=Q(price__gte=min)
    q2=Q(price__lte=max)
    q3=Q(is_active=True)
    p=product.objects.filter(q1 & q2 & q3)
    context={}
    context['products']=p
    return render(request,'index.html',context)


def pdetails(request,pid):
    p=product.objects.filter(id=pid)
    context={}
    context['products']=p
    return render(request,'product_details.html',context)

def addtocart(request,pid):
    if request.user.is_authenticated:

        userid=request.user.id
        #print(userid)
        #print(pid)
        u=User.objects.filter(id=userid)
        print(u[0])
        p=product.objects.filter(id=pid)
        print(p[0])
        q1=Q(uid=u[0])
        q2=Q(pid=p[0])
        c=Cart.objects.filter(q1 & q2)
        n=len(c)
        print(n)
        context={}
        context['products']=p
        if n==1:
            context['msg']="Product already exists in the cart!!"
        else:
            c=Cart.objects.create(uid=u[0],pid=p[0])
            c.save()
            context['success']="Product Successfully Added to Cart!!"
        return render(request,"product_details.html",context)
    else:
        return redirect('/login')

def viewcart(request):
    c=Cart.objects.filter(uid=request.user.id)
    #print(c)     #It gives cart items added by user
    print(c[0])
    print(c[0].pid)
    print(c[0].pid.name)
    print(c[0].pid.price)
    s=0
    for x in c:
        print(x)                #jeans|nike
        print(x.pid.price)      #800|10000
        s=s+x.pid.price*x.qty
    print(s)
    np=len(c)
    print(np)
    context={}
    context['items']=np
    context['total']=s
    context['data']=c
    return render(request,'viewcart.html',context)

def updateqty(request,qv,cid):
    c=Cart.objects.filter(id=cid)
    print(c)
    print(c[0])
    print(c[0].qty)
    if qv=='1':
        t=c[0].qty+1
        c.update(qty=t)
    else:
        if c[0].qty>1:
            t=c[0].qty-1
            c.update(qty=t)
    return redirect('/viewcart')

def placeorder(request):
    userid=request.user.id
    c=Cart.objects.filter(uid=userid)
    #print(c)
    oid=random.randrange(1000,9999)
    print(oid)
    for x in c:
        o=Order.objects.create(order_id=oid,pid=x.pid,uid=x.uid,qty=x.qty)
        o.save()
        
    orders=Order.objects.filter(uid=userid)
    context={}
    context['data']=orders
    s=0
    for x in orders:
        s=s+x.pid.price*x.qty
    np=len(orders)
    context['items']=np
    context['total']=s
    return render(request,'placeorder.html',context)

def remove(request,uid):
    c=Cart.objects.filter(id=uid)
    c.delete()
    return redirect('/viewcart')
    
def register(request):
    if request.method=='POST':
        uname=request.POST['uname']
        upass=request.POST['upass']
        ucpass=request.POST['ucpass']
        print(uname,upass,ucpass)
        context={}
        if uname=="" or upass=="" or ucpass=="":
            context['errmsg']="Feilds cannot be empty"
            return render(request,'register.html',context)
        elif upass!=ucpass:
            context['errmsg']="password and confirm password not matched"
            return render(request,'register.html',context)
        else:
            try:
                u = User.objects.create_user(username=uname, password=upass)
                u.set_password(upass)
                u.save()
                context['success'] = "User registered Successfully!!"
                return render(request, 'register.html', context)
            except Exception:
                context['errmsg'] ="User Aleary Registered, use a different Id!"
                return render(request, 'register.html',context)
    else:
        return render(request,'register.html')

def user_login(request):
    if request.method=="POST":
        uname=request.POST['uname']
        upass=request.POST['upass']
        context={}
        if uname == "" or upass == "":
            context['errmsg'] = "Fields cannot be empty"
            return render(request, 'login.html', context)
        else:
            u = authenticate(username=uname, password=upass)
        if u is not None:
            login(request,u)
            return redirect('/home')
        else:
            context['errmsg'] = "Invalid username/password"
            return render(request, 'login.html', context)

    else:
        return render(request,'login.html')
def ulogout(request):
    logout(request)
    return redirect('/home')

def makepayment(request):
    orders=Order.objects.filter(uid=request.user.id)
    s=0
    np=len(orders)
    for x in orders:
        s=s+x.pid.price*x.qty
        oid=x.order_id
    client = razorpay.Client(auth=("rzp_test_ossGJq0rnw7VWd", "vdXl0mXPPwwTwjIkL9aLdNS2"))

    data = { "amount": s*100, "currency": "INR", "receipt": "order_rcptid_11" }
    payment = client.order.create(data=data)
    print(payment)
    context={}
    context['data']=payment
    uemail=request.user.username
    #context['uemail']=uemail
    return render(request,'pay.html',context)

def sendusermail(request):
    send_mail(
    "Ecart-Order Placed Successfully!!",
    "Order Placed. Shop with us again!",
    "vaishnavi.gujjeti55@gmail.com",
    ["pavitra.gujjeti@gmail.com"],
    fail_silently=False,
    )
    return HttpResponse("Order Placed Mail Sent!")