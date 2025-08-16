from django.shortcuts import render, redirect
from django.views import View
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.utils import timezone
from django.contrib import messages
from urllib.parse import urlparse
from .forms import WebsiteForm, RegisterForm, LoginForm, UserUpdateForm, ProfileUpdateForm
from .models import ScanResult, Profile
from .utils import scan_website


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
                    plugins=scan_data['plugins'],  # Directly assign list

                    # Add user if authenticated
                    user=request.user if request.user.is_authenticated else None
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


def about(request):
    """
    Renders a dynamic About page with statistics and insights.
    Features:
    - Real-time scan statistics
    - Popular CMS detection trends
    - Recent scan highlights
    - Team commitment metrics
    """
    # Calculate Real-time statistics
    total_scans = ScanResult.objects.count()
    distinct_themes = ScanResult.objects.exclude(theme__exact='').values('theme').distinct().count()

    # Get most popular CMS platforms (top 3)
    popular_cms = (
        ScanResult.objects
        .exclude(cms__exact='')
        .values('cms')
        .annotate(total=Count('cms'))
        .order_by('-total')[:3]
    )

    # Get recent scan highlights(last 5 scans) using 'timestamp' field
    recent_scans =ScanResult.objects.select_related('user').order_by('-timestamp')[:24]

    # Calculate accuracy rate (placeholder - would be real data in production)
    accuracy_rate = 95 # This would come from actual accuracy measurements

    # Prepare data for rendering
    context = {
        'total_scans': total_scans,
        'distinct_themes': distinct_themes,
        'popular_cms': popular_cms,
        'recent_scans': recent_scans,
        'accuracy_rate': accuracy_rate,
        'current_year': timezone.now().year,
    }

    return render(request, 'detector/about.html', context)