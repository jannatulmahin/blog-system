import re
from functools import wraps

from django.contrib import messages
from django.shortcuts import render, redirect
from django.contrib.auth.hashers import make_password,check_password

from blog.models import BlogPost, Author

regex = r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,7}"


def author_login_required(view_func):
    @wraps(view_func)
    def wrapper(request, *arg, **kwargs):
        print(request.session.get("author_id"))
        if "author_id" not in request.session:
            messages.error(request, "You have to login for access")
            return redirect('login')
        return view_func(request, *arg, **kwargs)
    return wrapper


def index(request):
    # request.author
    # print(f"expecting request author:{request.author.email}")
    posts = BlogPost.objects.filter(status="published").order_by("-created_at")
    return render(request, 'blog/index.html', context={"posts": posts})


def about(request):
    return render(request, 'blog/about.html')


def author_login(request):
    if request.method == "POST":
        email = request.POST.get('email')
        password = request.POST.get('password')
        is_authenticated = False

        try:
            author = Author.objects.get(email=email)
            if check_password(password, author.password):
                is_authenticated = True
        except Author.DoesNotExist:
            print("Login failed! Invalid credentials!!")

        if is_authenticated:
            request.session["author_id"] = author.id
            request.session["email"] = author.email
            request.session["author_first_name"] = author.first_name
            messages.success(request, "Login Successful")
            return redirect('dashboard')
        else:
            messages.error(request, "Login Failed!! Invalid credentials!!")

    return render(request, 'blog/login.html',{})


def author_logout(request):
    request.session.flush()
    messages.success(request, "Logout successfully!")
    return redirect('login')


@author_login_required
def author_dashboard(request):
    author_id = request.session.get("author_id")
    print(author_id)
    author = Author.objects.get(id=author_id)
    posts = BlogPost.objects.filter(
        author=author
    ).order_by('-created_at')

    print("expecting request author:{author.email}")

    context = {
        "posts": posts,
        "author": author
    }
    request.user = AnonymousUser
    return render(request, 'blog/dashboard.html', context)


def create_blog(request):
    return render(request, 'blog/blog_form.html')


def author_register(request):
    if request.method == "POST":
        first_name = request.POST.get("first_name")
        last_name = request.POST.get("last_name")
        email = request.POST.get("email")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")

        if not re.fullmatch(regex, email):
            messages.error(request, "first name not found")
            return render(request, 'blog/register.html')
        
        if not first_name:
            messages.error(request, "This is not a valid email address!")
            return render(request, 'blog/register.html') 

        if password != confirm_password:
            messages.error(request, "Confirm password is not matching with Password!!")
        else:
            has_pass = make_password(password)
            author = Author.objects.create(
                first_name=first_name,
                last_name=last_name,
                email=email,
                password=has_pass
            )
            return redirect('dashboard')
    return render(request, 'blog/register.html')
