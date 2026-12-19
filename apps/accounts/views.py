
from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib import messages

from .forms import RegistrationForm


def register(request):

    if request.method == "POST":
        form = RegistrationForm(request.POST)

        if form.is_valid():
            user = form.save()

            login(request, user)

            messages.success(
                request,
                "Welcome to CampusLink! Your account has been created."
            )

            return redirect("accounts:register")

    else:
        form = RegistrationForm()

    return render(
        request,
        "accounts/register.html",
        {"form": form}
    )

from django.contrib.auth import authenticate, login
from django.shortcuts import render, redirect
from django.contrib import messages

def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)
            return redirect("accounts:login")

        messages.error(request, "Invalid username or password.")

    return render(request, "accounts/login.html")
