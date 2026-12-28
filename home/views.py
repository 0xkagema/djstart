from django.contrib.auth.decorators import login_required


from config.mixins import render_page



@login_required
def home(request):
  

    context = {
        
    }
    return render_page(request, "home/index.html", context)
