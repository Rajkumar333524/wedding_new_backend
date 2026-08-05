from django.urls import path
from . import views

urlpatterns = [
    path('test_api/', views.test_api),

    path('get_weddings/', views.get_weddings),
    path('add_wedding/', views.add_wedding),

    path('get_guests/<int:wedding_id>/', views.get_guests),
    path('add_guest/', views.add_guest),
    path('update_guest/<int:id>/', views.update_guest),

    path('delete_guest/<int:id>/', views.delete_guest),
    path('delete_wedding/<int:id>/', views.delete_wedding),
]
