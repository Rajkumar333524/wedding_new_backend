from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
from .models import Wedding, Guest


# ====================================================
# 🧪 Test API
# ====================================================
def test_api(request):
    return JsonResponse({"status": "connected"})


# ====================================================
# 💍 Get all weddings
# ====================================================
def get_weddings(request):
    weddings = Wedding.objects.all().order_by('-id')

    data = []
    for w in weddings:
        guests = Guest.objects.filter(wedding=w)

        data.append({
            'id': w.id,
            'bride_name': w.bride_name,
            'groom_name': w.groom_name,
            'location': w.location,
            'date': w.date,
            'total_amount': sum(g.amount for g in guests),
            'guest_count': guests.count(),
        })

    return JsonResponse({'weddings': data})


# ====================================================
# ➕ Add wedding
# ====================================================
@csrf_exempt
def add_wedding(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'POST only'}, status=405)

    data = json.loads(request.body)

    bride_name = data.get('bride_name', '')
    groom_name = data.get('groom_name', '')
    location = data.get('location', '')
    date = data.get('date', '')

    w = Wedding.objects.create(
        bride_name=bride_name,
        groom_name=groom_name,
        location=location,
        date=date
    )

    return JsonResponse({'success': True, 'id': w.id})


# ====================================================
# 👥 Get guests of wedding
# ====================================================
def get_guests(request, wedding_id):
    guests = Guest.objects.filter(wedding_id=wedding_id)

    data = []
    for g in guests:
        data.append({
            'id': g.id,
            'wedding_id': g.wedding_id,
            'name': g.name,
            'address': g.address,
            'gift': g.gift,
            'amount': g.amount,
        })

    return JsonResponse({'guests': data})


# ====================================================
# ➕ Add guest  ✅ SAFE FIX
# ====================================================
@csrf_exempt
def add_guest(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'POST only'}, status=405)

    data = json.loads(request.body)

    wedding_id = data.get('wedding_id')
    name = data.get('name', '')
    address = data.get('address', '')
    gift = data.get('gift', '')
    amount = float(data.get('amount', 0))

    guest = Guest.objects.create(
        wedding_id=wedding_id,
        name=name,
        address=address,
        gift=gift,
        amount=amount,
    )

    return JsonResponse({'success': True, 'id': guest.id})


# ====================================================
# ✏️ Update guest  🆕 ADDED (was missing)
# ====================================================
@csrf_exempt
def update_guest(request, id):
    if request.method != 'PUT':
        return JsonResponse({'error': 'PUT only'}, status=405)

    data = json.loads(request.body)

    try:
        g = Guest.objects.get(id=id)
    except Guest.DoesNotExist:
        return JsonResponse({'error': 'Guest not found'}, status=404)

    g.name = data.get('name', g.name)
    g.address = data.get('address', g.address)
    g.gift = data.get('gift', g.gift)
    g.amount = float(data.get('amount', g.amount))
    g.save()

    return JsonResponse({'success': True})


# ====================================================
# 🗑 Delete guest
# ====================================================
@csrf_exempt
def delete_guest(request, id):
    if request.method != 'DELETE':
        return JsonResponse({'error': 'DELETE only'}, status=405)

    Guest.objects.filter(id=id).delete()
    return JsonResponse({'success': True})


# ====================================================
# 🗑 Delete wedding
# ====================================================
@csrf_exempt
def delete_wedding(request, id):
    if request.method != 'DELETE':
        return JsonResponse({'error': 'DELETE only'}, status=405)

    Wedding.objects.filter(id=id).delete()
    return JsonResponse({'success': True})
