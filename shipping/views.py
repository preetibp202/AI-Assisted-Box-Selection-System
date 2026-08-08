import json
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from shipping.models import Box, Product
from shipping.services import RecommendationService


@require_http_methods(["GET"])
def simulator_ui_view(request):
    """
    Renders the interactive Warehouse Box Selection Simulator Web UI.
    """
    products = Product.objects.all()
    boxes = Box.objects.filter(is_active=True)
    return render(request, 'shipping/index.html', {
        'products': products,
        'boxes': boxes
    })


@csrf_exempt
@require_http_methods(["POST"])
def recommend_box_api(request):
    """
    API Endpoint: POST /api/boxes/recommend/
    Submits order payload and returns recommended box recommendation & diagnostics.
    """
    try:
        if not request.body:
            return JsonResponse({"error": "Request body cannot be empty."}, status=400)
        payload = json.loads(request.body.decode('utf-8'))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"error": "Malformed JSON payload in request body."}, status=400)

    response_data, status_code = RecommendationService.recommend_for_payload(payload)
    return JsonResponse(response_data, status=status_code)


@require_http_methods(["GET"])
def list_boxes_api(request):
    """
    API Endpoint: GET /api/boxes/
    Returns list of all shipping boxes in the catalog.
    """
    boxes = Box.objects.all()
    data = [
        {
            "id": b.id,
            "code": b.code,
            "name": b.name,
            "internal_dimensions_cm": {
                "length": b.internal_length,
                "width": b.internal_width,
                "height": b.internal_height
            },
            "internal_volume_cm3": b.internal_volume,
            "max_weight_capacity_kg": b.max_weight_capacity,
            "cost": float(b.cost),
            "is_active": b.is_active
        }
        for b in boxes
    ]
    return JsonResponse({"boxes": data}, status=200)


@require_http_methods(["GET"])
def list_products_api(request):
    """
    API Endpoint: GET /api/products/
    Returns list of all catalog products.
    """
    products = Product.objects.all()
    data = [
        {
            "id": p.id,
            "sku": p.sku,
            "name": p.name,
            "dimensions_cm": {
                "length": p.length,
                "width": p.width,
                "height": p.height
            },
            "volume_cm3": p.volume,
            "weight_kg": p.weight
        }
        for p in products
    ]
    return JsonResponse({"products": data}, status=200)
