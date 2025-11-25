import json
from urllib.parse import unquote

from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from .serializers import TaskInputSerializer, TaskOutputSerializer
from .scoring import analyze_tasks


@api_view(["POST"])
def analyze_view(request):
    data = request.data
    tasks = data.get("tasks", [])
    strategy = data.get("strategy", "smart_balance")

    if not isinstance(tasks, list) or len(tasks) == 0:
        return Response(
            {"detail": "Provide a non-empty 'tasks' list."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    input_serializer = TaskInputSerializer(data=tasks, many=True)
    if not input_serializer.is_valid():
        return Response(input_serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    validated_tasks = input_serializer.validated_data
    scored = analyze_tasks(validated_tasks, strategy=strategy)

    output_serializer = TaskOutputSerializer(scored, many=True)
    return Response(
        {
            "strategy": strategy,
            "count": len(scored),
            "tasks": output_serializer.data,
        }
    )


@api_view(["GET"])
def suggest_view(request):
    strategy = request.query_params.get("strategy", "smart_balance")
    tasks_param = request.query_params.get("tasks")

    if not tasks_param:
        return Response(
            {
                "detail": "Provide 'tasks' as URL-encoded JSON array in query string."
            },
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        tasks_json = unquote(tasks_param)
        tasks = json.loads(tasks_json)
    except Exception:
        return Response(
            {"detail": "Invalid JSON in 'tasks' parameter."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    input_serializer = TaskInputSerializer(data=tasks, many=True)
    if not input_serializer.is_valid():
        return Response(input_serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    validated_tasks = input_serializer.validated_data
    scored = analyze_tasks(validated_tasks, strategy=strategy)
    top3 = scored[:3]

    output_serializer = TaskOutputSerializer(top3, many=True)
    return Response(
        {
            "strategy": strategy,
            "suggested_count": len(top3),
            "tasks": output_serializer.data,
        }
    )
