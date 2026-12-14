from django.shortcuts import render, redirect
from .models import Shop
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods


@login_required()
@require_http_methods(["GET"])
def shops_list(request):
    shops = Shop.objects.all()
    return render(request, "shops/index.html", {"shops": shops})


@login_required()
@require_http_methods(["GET", "POST"])
def create_shop(request):

    current_step = request.GET.get("step", "1")  # Default to step 1 if not provided
    if request.method == "POST":
        name = request.POST.get("name")
        description = request.POST.get("description")
        Shop.objects.create(name=name, description=description)
        return redirect("shops:shops_list")

    return render(request, "shops/new.html", {"current_step": current_step})


@login_required()
@require_http_methods(["GET", "PUT", "DELETE", "PATCH"])
def shop_detail(request, shop_id):
    shop = Shop.objects.get(id=shop_id)
    return render(request, "shops/detail.html", {"shop": shop})
