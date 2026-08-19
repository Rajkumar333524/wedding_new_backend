import json
from decimal import Decimal, InvalidOperation

from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.authentication import JWTAuthentication

from .models import Wedding, Guest


# ============================================================
# COMMON HELPERS
# ============================================================

def json_body(request):
    try:
        return json.loads(request.body or "{}")
    except json.JSONDecodeError:
        return {}


def number(value, default=0):
    try:
        return Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        return Decimal(default)


def get_authenticated_user(request):
    """
    Read JWT access token from:
    Authorization: Bearer <token>
    """
    try:
        result = JWTAuthentication().authenticate(request)

        if result is None:
            return None

        user, token = result
        return user

    except Exception:
        return None


def auth_error():
    return JsonResponse(
        {
            "success": False,
            "message": "Authentication required",
        },
        status=401,
    )


# ============================================================
# HOME / TEST
# ============================================================

def home(request):
    return JsonResponse({
        "success": True,
        "message": "Wedding Register Backend is running",
        "status": "connected",
    })


def test_api(request):
    return JsonResponse({
        "success": True,
        "status": "connected",
    })


# ============================================================
# AUTH
# ============================================================

@csrf_exempt
def register(request):
    if request.method != "POST":
        return JsonResponse(
            {"error": "POST only"},
            status=405,
        )

    data = json_body(request)

    phone = str(
        data.get("phone", "")
    ).strip()

    password = str(
        data.get("password", "")
    )

    if not phone or not password:
        return JsonResponse(
            {
                "success": False,
                "message": "Phone and password are required",
            },
            status=400,
        )

    if len(password) < 6:
        return JsonResponse(
            {
                "success": False,
                "message": "Password must be at least 6 characters",
            },
            status=400,
        )

    if User.objects.filter(
        username=phone
    ).exists():
        return JsonResponse(
            {
                "success": False,
                "message": "User already exists",
            },
            status=409,
        )

    user = User.objects.create_user(
        username=phone,
        password=password,
    )

    return JsonResponse({
        "success": True,
        "message": "Registration successful",
        "user_id": user.id,
    })


@csrf_exempt
def login(request):
    if request.method != "POST":
        return JsonResponse(
            {"error": "POST only"},
            status=405,
        )

    data = json_body(request)

    phone = str(
        data.get("phone", "")
    ).strip()

    password = str(
        data.get("password", "")
    )

    user = authenticate(
        username=phone,
        password=password,
    )

    if user is None:
        return JsonResponse(
            {
                "success": False,
                "message": "Invalid phone or password",
            },
            status=401,
        )

    refresh = RefreshToken.for_user(user)

    return JsonResponse({
        "success": True,

        "user": {
            "id": user.id,
            "phone": user.username,
        },

        "access": str(
            refresh.access_token
        ),

        "refresh": str(refresh),
    })


# ============================================================
# WEDDINGS
# ============================================================

def get_weddings(request):

    user = get_authenticated_user(request)

    if user is None:
        return auth_error()

    weddings = (
        Wedding.objects
        .filter(owner=user)
        .order_by("-id")
    )

    data = []

    for w in weddings:

        guests = Guest.objects.filter(
            wedding=w
        )

        data.append({
            "id": w.id,

            "bride_name": w.bride_name,
            "groom_name": w.groom_name,

            "bride_name_en": w.bride_name,
            "groom_name_en": w.groom_name,

            "bride_name_hi": w.bride_name,
            "groom_name_hi": w.groom_name,

            "location": w.location,
            "date": w.date,

            "total_amount": float(
                sum(
                    (
                        g.given
                        for g in guests
                    ),
                    Decimal("0"),
                )
            ),

            "guest_count": guests.count(),
        })

    return JsonResponse({
        "weddings": data
    })


@csrf_exempt
def add_wedding(request):

    if request.method != "POST":
        return JsonResponse(
            {"error": "POST only"},
            status=405,
        )

    user = get_authenticated_user(request)

    if user is None:
        return auth_error()

    data = json_body(request)

    bride_name = str(
        data.get("bride_name")
        or data.get("bride_name_en")
        or data.get("bride_name_hi")
        or ""
    )

    groom_name = str(
        data.get("groom_name")
        or data.get("groom_name_en")
        or data.get("groom_name_hi")
        or ""
    )

    location = str(
        data.get("location", "")
    )

    date = str(
        data.get("date", "")
    )

    w = Wedding.objects.create(
        owner=user,
        bride_name=bride_name,
        groom_name=groom_name,
        location=location,
        date=date,
    )

    return JsonResponse({
        "success": True,
        "id": w.id,
    })


@csrf_exempt
def delete_wedding(request, id):

    if request.method != "DELETE":
        return JsonResponse(
            {"error": "DELETE only"},
            status=405,
        )

    user = get_authenticated_user(request)

    if user is None:
        return auth_error()

    try:
        wedding = Wedding.objects.get(
            id=id,
            owner=user,
        )
    except Wedding.DoesNotExist:
        return JsonResponse(
            {
                "success": False,
                "message": "Wedding not found",
            },
            status=404,
        )

    wedding.delete()

    return JsonResponse({
        "success": True
    })


# ============================================================
# GUESTS
# ============================================================

def guest_json(g):

    return {
        "id": g.id,
        "wedding_id": g.wedding_id,

        "name_en": g.name_en,
        "name_hi": g.name_hi,

        "address_en": g.address_en,
        "address_hi": g.address_hi,

        "gift_en": g.gift_en,
        "gift_hi": g.gift_hi,

        "given": float(g.given),
        "taken": float(g.taken),

        "type": g.type,
        "date": g.date.isoformat(),
    }


def get_guests(request, wedding_id):

    user = get_authenticated_user(request)

    if user is None:
        return auth_error()

    try:
        wedding = Wedding.objects.get(
            id=wedding_id,
            owner=user,
        )
    except Wedding.DoesNotExist:
        return JsonResponse(
            {
                "success": False,
                "message": "Wedding not found",
            },
            status=404,
        )

    guests = (
        Guest.objects
        .filter(wedding=wedding)
        .order_by("-id")
    )

    return JsonResponse({
        "guests": [
            guest_json(g)
            for g in guests
        ]
    })


@csrf_exempt
def add_guest(request):

    if request.method != "POST":
        return JsonResponse(
            {"error": "POST only"},
            status=405,
        )

   user = get_authenticated_user(request)

    if user is None:
        return auth_error()

    data = json_body(request)

    wedding_id = data.get(
        "wedding_id"
    )

    if not wedding_id:
        return JsonResponse(
            {
                "success": False,
                "message": "wedding_id is required",
            },
            status=400,
        )

    try:
        wedding = Wedding.objects.get(
            id=wedding_id,
            owner=user,
        )
    except Wedding.DoesNotExist:
        return JsonResponse(
            {
                "success": False,
                "message": "Wedding not found",
            },
            status=404,
        )

    guest = Guest.objects.create(
        wedding=wedding,

        name_en=str(
            data.get("name_en", "")
        ),

        name_hi=str(
            data.get("name_hi", "")
        ),

        address_en=str(
            data.get("address_en", "")
        ),

        address_hi=str(
            data.get("address_hi", "")
        ),

        gift_en=str(
            data.get("gift_en", "")
        ),

        gift_hi=str(
            data.get("gift_hi", "")
        ),

        given=number(
            data.get("given", 0)
        ),

        taken=number(
            data.get("taken", 0)
        ),

        type=str(
            data.get("type", "Given")
        ),
    )

    return JsonResponse({
        "success": True,
        "guest": guest_json(guest),
    })


@csrf_exempt
def update_guest(request, id):

    if request.method != "PUT":
        return JsonResponse(
            {"error": "PUT only"},
            status=405,
        )

   user = get_authenticated_user(request)

    if user is None:
        return auth_error()

    try:
        guest = Guest.objects.select_related(
            "wedding"
        ).get(
            id=id,
            wedding__owner=user,
        )

    except Guest.DoesNotExist:
        return JsonResponse(
            {
                "success": False,
                "message": "Guest not found",
            },
            status=404,
        )

    data = json_body(request)

    guest.name_en = str(
        data.get(
            "name_en",
            guest.name_en,
        )
    )

    guest.name_hi = str(
        data.get(
            "name_hi",
            guest.name_hi,
        )
    )

    guest.address_en = str(
        data.get(
            "address_en",
            guest.address_en,
        )
    )

    guest.address_hi = str(
        data.get(
            "address_hi",
            guest.address_hi,
        )
    )

    guest.gift_en = str(
        data.get(
            "gift_en",
            guest.gift_en,
        )
    )

    guest.gift_hi = str(
        data.get(
            "gift_hi",
            guest.gift_hi,
        )
    )

    guest.given = number(
        data.get(
            "given",
            guest.given,
        )
    )

    guest.taken = number(
        data.get(
            "taken",
            guest.taken,
        )
    )

    guest.type = str(
        data.get(
            "type",
            guest.type,
        )
    )

    guest.save()

    return JsonResponse({
        "success": True,
        "guest": guest_json(guest),
    })


@csrf_exempt
def delete_guest(request, id):

    if request.method != "DELETE":
        return JsonResponse(
            {"error": "DELETE only"},
            status=405,
        )

    user = get_authenticated_user(request)

    if user is None:
        return auth_error()

    try:
        guest = Guest.objects.get(
            id=id,
            wedding__owner=user,
        )
    except Guest.DoesNotExist:
        return JsonResponse(
            {
                "success": False,
                "message": "Guest not found",
            },
            status=404,
        )

    guest.delete()

    return JsonResponse({
        "success": True
    })


# ============================================================
# TAKEN MONEY
# ============================================================

def get_taken_money(
    request,
    wedding_id,
):

    user = get_authenticated_user(request)

    if user is None:
        return auth_error()

    try:
        wedding = Wedding.objects.get(
            id=wedding_id,
            owner=user,
        )
    except Wedding.DoesNotExist:
        return JsonResponse(
            {
                "success": False,
                "message": "Wedding not found",
            },
            status=404,
        )

    guests = (
        Guest.objects
        .filter(
            wedding=wedding,
            taken__gt=0,
        )
        .order_by("-id")
    )

    data = []

    for g in guests:

        data.append({
            "id": g.id,
            "wedding_id": g.wedding_id,

            "person_name_en": g.name_en,
            "person_name_hi": g.name_hi,

            "address_en": g.address_en,
            "address_hi": g.address_hi,

            "amount": float(g.taken),
        })

    return JsonResponse({
        "money": data
    })


@csrf_exempt
def add_taken_money(request):

    if request.method != "POST":
        return JsonResponse(
            {"error": "POST only"},
            status=405,
        )

   user = get_authenticated_user(request)

    if user is None:
        return auth_error()

    data = json_body(request)

    wedding_id = data.get(
        "wedding_id"
    )

    amount = number(
        data.get("amount", 0)
    )

    try:
        guest = Guest.objects.get(
            id=data.get("guest_id"),
            wedding_id=wedding_id,
            wedding__owner=user,
        )

    except Guest.DoesNotExist:
        return JsonResponse(
            {
                "success": False,
                "message": "Guest not found",
            },
            status=404,
        )

    guest.taken = amount

    guest.save(
        update_fields=["taken"]
    )

    return JsonResponse({
        "success": True,
        "id": guest.id,
    })


@csrf_exempt
def delete_taken_money(
    request,
    id,
):

    if request.method != "DELETE":
        return JsonResponse(
            {"error": "DELETE only"},
            status=405,
        )

    user = get_authenticated_user(request)

    if user is None:
        return auth_error()

    try:
        guest = Guest.objects.get(
            id=id,
            wedding__owner=user,
        )

    except Guest.DoesNotExist:
        return JsonResponse(
            {
                "success": False,
                "message": "Guest not found",
            },
            status=404,
        )

    guest.taken = 0

    guest.save(
        update_fields=["taken"]
    )

    return JsonResponse({
        "success": True
    })
