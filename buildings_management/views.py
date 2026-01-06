# buildings_management/views.py

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .forms import VisitorPreRegistrationForm
from .models import Visitor

@login_required
def pre_register_visitor(request):
    if request.method == 'POST':
        form = VisitorPreRegistrationForm(request.POST)
        if form.is_valid():
            visitor = form.save(commit=False)
            visitor.pre_registered_by_resident = request.user
            # Here you can generate a QR code and save its data to visitor.qr_code_data
            # For now, we will leave this part blank.
            visitor.save()
            # You can add a success message here
            return redirect('dashboard')  # Redirect to the resident dashboard
    else:
        form = VisitorPreRegistrationForm()

    context = {
        'form': form
    }
    return render(request, 'buildings_management/pre_register_visitor.html', context)