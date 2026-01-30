from sys import prefix
from urllib import request
from django.shortcuts import render , redirect ,get_object_or_404
from .models import UserProfile
from django.contrib.auth.models import User

from django.contrib.auth import authenticate, login as auth_login
# Create your views here.


ROLE_HIERARCHY = {
    'Superadmin': ['Subadmin', 'Admin', 'Miniadmin', 'Master', 'Super', 'Agent', 'Client'],
    'Subadmin': ['Admin', 'Miniadmin', 'Master', 'Super', 'Agent', 'Client'],
    'Admin': ['Miniadmin', 'Master', 'Super', 'Agent', 'Client'],
    'Miniadmin': ['Master', 'Super', 'Agent', 'Client'],
    'Master': ['Super', 'Agent', 'Client'],
    'Super': ['Agent', 'Client'],
    'Agent': ['Client'],
    'Client': [],
}

ROLE_PREFIX = {
    'Subadmin': 'SUB',
    'Admin': 'AD',
    'Miniadmin': 'MADMIN',
    'Master': 'MA',
    'Super': 'SA',
    'Agent': 'A',
    'Client': 'C',
}

def login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        print(username, password)
        user = authenticate(request, username=username, password=password)
        print(user)
        if user is not None:
            print("User authenticated successfully")
            auth_login(request, user)
            return redirect('dashboard')  # change to your page
        else:
            return render(request, 'login.html', {
                'error': 'Invalid username or password'
            })

    return render(request, 'login.html')







def dashboard(request):
    user_profile = get_object_or_404(UserProfile, user=request.user)

    # Get all roles that this user can see/manage
    possible_roles = ROLE_HIERARCHY.get(user_profile.role, [])

    # Filter only roles that exist in their downline
    existing_downline_roles = (
        UserProfile.objects
        .filter(created_by=user_profile, role__in=possible_roles)
        .values_list('role', flat=True)
        .distinct()
    )
    downline_roles = ROLE_HIERARCHY.get(user_profile.role, [])
    context = {
        'role': user_profile.role,
        'downline_roles': downline_roles
    }
    return render(request, 'dashboard.html', context)

from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from django.contrib.auth.models import User
from .models import UserProfile
import json

# views.py
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse

@csrf_exempt
def generate_username(request):
    if request.method == "POST":
        data = json.loads(request.body)
        role = data.get("role")
        prefix = ROLE_PREFIX.get(role)
        if not prefix:
            return JsonResponse({"error": "Invalid role prefix"}, status=400)

        # Generate unique username
        counter = 1
        while True:
            username = f"{prefix}{counter}"
            if not User.objects.filter(username=username).exists():
                break
            counter += 1

        return JsonResponse({"username": username})


@csrf_exempt
def create_user(request):
    if request.method == "GET":
        # Return creator info for frontend
        creator_profile = UserProfile.objects.get(user=request.user)
        return JsonResponse({
            "creator_name": creator_profile.name,
            "creator_username": creator_profile.user.username,
            "creator_role": creator_profile.role,
            "creator_share": creator_profile.share,
            "creator_match_commission": creator_profile.matchCommission,
            "creator_session_commission": creator_profile.sessionCommission,
            "creator_commission_type": creator_profile.commissionType
        })

    if request.method == "POST":
        creator_profile = UserProfile.objects.get(user=request.user)

        try:
            data = json.loads(request.body)
            role = data.get("role")
            password = data.get("password")
            name = data.get("name", "")
            coins = data.get("coins", 0)
            share = data.get("share", 0)
            commission_type = data.get("commissionType", "")
            match_commission = data.get("matchCommission", 0)
            session_commission = data.get("sessionCommission", 0)
        except Exception as e:
            return JsonResponse({"error": "Invalid data", "details": str(e)}, status=400)

        # Check if role is allowed for creator
        allowed_roles = ROLE_HIERARCHY.get(creator_profile.role, [])
        if role not in allowed_roles:
            return JsonResponse({"error": "You are not allowed to create this role"}, status=403)
        if share > creator_profile.share:
            return JsonResponse({"error": f"Share cannot exceed creator's share ({creator_profile.share}%)"}, status=400)
        if match_commission > creator_profile.matchCommission:
            return JsonResponse({"error": f"Match Commission cannot exceed creator's match commission ({creator_profile.matchCommission}%)"}, status=400)
        if session_commission > creator_profile.sessionCommission:
            return JsonResponse({"error": f"Session Commission cannot exceed creator's session commission ({creator_profile.sessionCommission}%)"}, status=400)
        # Generate username automatically
        prefix = ROLE_PREFIX.get(role)
        if not prefix:
            return JsonResponse({"error": "Invalid role prefix"}, status=400)

        # Count existing users of this role
        counter = 1
        while True:
            username = f"{prefix}{counter}"
            if not User.objects.filter(username=username).exists():
                break
            counter += 1

        # Create User
        user = User.objects.create_user(username=username, password=password)

        # Create UserProfile
        UserProfile.objects.create(
            user=user,
            name=name,
            coins=coins,
            role=role,
            share = share,
            commissionType=commission_type,
            matchCommission=match_commission,
            sessionCommission=session_commission,
            created_by=creator_profile
        )

        return JsonResponse({"success": f"User '{username}' with role '{role}' created successfully", "username": username})

@csrf_exempt
def generate_username(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            role = data.get("role")
        except Exception:
            return JsonResponse({"error": "Invalid data"}, status=400)

        prefix = ROLE_PREFIX.get(role)
        if not prefix:
            return JsonResponse({"error": "Invalid role"}, status=400)

        counter = 1
        while True:
            username = f"{prefix}{counter}"
            if not User.objects.filter(username=username).exists():
                break
            counter += 1

        return JsonResponse({"username": username})
