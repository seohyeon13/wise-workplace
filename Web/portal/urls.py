from django.urls import path
from academy import views

urlpatterns=[
    path('',views.home),
    path('api/alive',views.alive),
    path('api/session',views.session),
    path('api/history',views.ledger),
    path('api/exam-types',views.set_types),
    path('api/exam/<uuid:pk>',views.show),
    path('api/exam/<uuid:pk>/draft',views.draft),
    path('api/report/<uuid:pk>',views.review),
    path('api/report/<uuid:pk>/publish',views.publish),
    path('api/report/<uuid:pk>/edition/<int:version>',views.edition),
    path('api/native',views.native),
]
