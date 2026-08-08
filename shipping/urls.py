from django.urls import path
from . import views

urlpatterns = [
    path('', views.simulator_ui_view, name='ui_simulator'),
    path('api/boxes/recommend/', views.recommend_box_api, name='recommend_box_api'),
    path('api/boxes/', views.list_boxes_api, name='list_boxes_api'),
    path('api/products/', views.list_products_api, name='list_products_api'),
]
