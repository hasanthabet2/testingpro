from django.contrib import admin
from django.urls import include, path

from members.views import about_view, home_view

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home_view, name='home'),
    path('about/', about_view, name='about'),
    path('accounts/', include('accounts.urls')),
    path('members/', include('members.urls')),
    path('memberships/', include('memberships.urls')),
]
