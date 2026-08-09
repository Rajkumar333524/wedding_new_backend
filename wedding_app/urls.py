from django.urls import path
from . import views


urlpatterns = [

    path("", views.home, name="home"),
    path("test_api/", views.test_api, name="test_api"),

    # Authentication
    path("register/", views.register, name="register"),
    path("login/", views.login, name="login"),

    # Weddings
    path("get_weddings/", views.get_weddings, name="get_weddings"),
    path("add_wedding/", views.add_wedding, name="add_wedding"),
    path("delete_wedding/<int:id>/", views.delete_wedding, name="delete_wedding"),

    # Guests
    path("get_guests/<int:wedding_id>/", views.get_guests, name="get_guests"),
    path("add_guest/", views.add_guest, name="add_guest"),
    path("update_guest/<int:id>/", views.update_guest, name="update_guest"),
    path("delete_guest/<int:id>/", views.delete_guest, name="delete_guest"),

    # Taken money
    path(
        "get_taken_money/<int:wedding_id>/",
        views.get_taken_money,
        name="get_taken_money",
    ),

    path(
        "add_taken_money/",
        views.add_taken_money,
        name="add_taken_money",
    ),

    path(
        "delete_taken_money/<int:id>/",
        views.delete_taken_money,
        name="delete_taken_money",
    ),
]