from django.test import TestCase
from datetime import date, timedelta

from .scoring import analyze_tasks


class ScoringTests(TestCase):
    def test_urgent_beats_non_urgent(self):
        today = date.today()
        tasks = [
            {
                "id": "urgent",
                "title": "Urgent task",
                "due_date": today + timedelta(days=1),
                "estimated_hours": 2,
                "importance": 5,
                "dependencies": [],
            },
            {
                "id": "later",
                "title": "Later task",
                "due_date": today + timedelta(days=10),
                "estimated_hours": 2,
                "importance": 5,
                "dependencies": [],
            },
        ]
        scored = analyze_tasks(tasks, strategy="smart_balance")
        self.assertEqual(scored[0]["id"], "urgent")

    def test_importance_affects_score(self):
        today = date.today()
        tasks = [
            {
                "id": "low",
                "title": "Low importance",
                "due_date": today + timedelta(days=3),
                "estimated_hours": 2,
                "importance": 3,
                "dependencies": [],
            },
            {
                "id": "high",
                "title": "High importance",
                "due_date": today + timedelta(days=3),
                "estimated_hours": 2,
                "importance": 9,
                "dependencies": [],
            },
        ]
        scored = analyze_tasks(tasks, strategy="high_impact")
        self.assertEqual(scored[0]["id"], "high")

    def test_dependency_boost(self):
        today = date.today()
        tasks = [
            {
                "id": "core",
                "title": "Core task",
                "due_date": today + timedelta(days=5),
                "estimated_hours": 3,
                "importance": 6,
                "dependencies": [],
            },
            {
                "id": "blocked1",
                "title": "Blocked 1",
                "due_date": today + timedelta(days=5),
                "estimated_hours": 3,
                "importance": 6,
                "dependencies": ["core"],
            },
            {
                "id": "blocked2",
                "title": "Blocked 2",
                "due_date": today + timedelta(days=5),
                "estimated_hours": 3,
                "importance": 6,
                "dependencies": ["core"],
            },
        ]
        scored = analyze_tasks(tasks, strategy="smart_balance")
        self.assertEqual(scored[0]["id"], "core")
