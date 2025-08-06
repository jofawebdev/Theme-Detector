from django.shortcuts import render, redirect
from django.views import View
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from .forms import WebsiteForm, RegisterForm, LoginForm, UserUpdateForm, ProfileUpdateForm
from .models import ScanResult, Profile
from .utils import scan_website
from urllib.parse import urlparse
from django.contrib import messages

def home(request):
    """Home view with scan form"""
    if request.method == 'POST':
        form = WebsiteForm(request.POST)
        if form.is_valid():
            url = form.cleaned_data['url']
            
            # Normalize URL
            parsed = urlparse(url)
            if not parsed.scheme:
                url = 'https://' + url
            
            # Check for existing scan results
            existing = ScanResult.objects.filter(url=url).first()
            if existing:
                return redirect('results', scan_id=existing.id)
            
            # Perform new scan
            scan_data = scan_website(url)
            
            if scan_data:
                result = ScanResult(
                    url=url,
                    cms=scan_data['cms'],
                    theme=scan_data['theme'],
                    plugins=scan_data['plugins']  # Directly assign list
                )
                result.save()
                return redirect('results', scan_id=result.id)
            
            # Handle scan failure
            messages.error(request, 'Could not scan website. Please check the URL and try again.')
    else:
        form = WebsiteForm()
    
    return render(request, 'detector/home.html', {'form': form})

def results(request, scan_id):
    """Display scan results"""
    try:
        result = ScanResult.objects.get(id=scan_id)
    except ScanResult.DoesNotExist:
        messages.error(request, 'Scan results not found')
        return redirect('home')
    
    # Get plugins directly from JSONField
    plugins = result.plugins or []
    
    return render(request, 'detector/results.html', {
        'result': result,
        'plugins': plugins
    })


class RegisterView(View):
    """
    Handles User Registration
    GET: Displays registration form
    POST: Processes registration data and creates new user
    """
    template_name = 'registration/register.html'
    form_class = RegisterForm

    def get(self, request):
        """
        Redirect authenticated users away from registration page
        """
        if request.user.is_authenticated:
            return redirect('home')
        form = self.form_class()
        return render(request, self.template_name, {'form': form})
    
    def post(self, request):
        """
        Validate form and create new user account
        """
        form = self.form_class(request.POST)
        if form.is_valid():
            user = form.save()
            # Create profile for new user
            Profile.objects.get_or_create(user=user)
            login(request, user)
            messages.success(request, "Registration successful!")
            return redirect('home')
        return render(request, self.template_name, {'form': form})
    


class LoginView(View):
    """
    Handles user authentication
    GET: Displays login form
    POST: Validates credentials and logs in user
    """
    template_name = 'registration/login.html'
    form_class = LoginForm

    def get(self, request):
        """
        Redirect authenticated users away from login page
        """
        if request.user.is_authenticated:
            return redirect('home')
        form = self.form_class()
        return render(request, self.template_name, {'form': form})
    
    def post(self, request):
        """
        Authenticate user and create session
        """
        form = self.form_class(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)

            if user is not None:
                login(request, user)
                messages.success(request, f"Welcome back, {username}!")
                return redirect('home')
        return render(request, self.template_name, {'form': form})


def logout_view(request):
    """
    Handles user logout
    1. Ends user session
    2. Displays logout message
    3. Redirects to home page
    """
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('home')


@login_required
def profile(request):
    #Get or create profile
    profile, created = Profile.objects.get_or_create(user=request.user)

    if request.method =='POST':
        u_form = UserUpdateForm(request.POST, instance=request.user)
        p_form = ProfileUpdateForm(request.POST, request.FILES, instance=profile)

        if u_form.is_valid() and p_form.is_valid():
            u_form.save()
            p_form.save()
            messages.success(request, 'Your acount has been updated!')
            return redirect('profile')
    else:
        u_form = UserUpdateForm(instance=request.user)
        p_form = ProfileUpdateForm(instance=profile)

    context = {
        'u_form': u_form,
        'p_form': p_form
    }

    return render(request, 'registration/profile.html', context)