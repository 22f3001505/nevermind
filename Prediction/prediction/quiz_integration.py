"""Run after training with manage.py test prediction.quiz_integration."""

from django.test import TestCase

from .models import QuizAttempt


class TrainedQuizTests(TestCase):
    def test_full_quiz_matches_saved_skills_and_roadmap(self):
        response = self.client.get("/api/quiz/questions/")
        self.assertEqual(response.status_code, 200)
        questions = response.json()["questions"]
        self.assertEqual(len(questions), 20)
        answers = [
            {"question_id": q["id"], "selected_option": q["options"][i % 4]["index"]}
            for i, q in enumerate(questions)
        ]
        response = self.client.post(
            "/api/quiz/submit/", {"answers": answers}, content_type="application/json"
        )
        self.assertEqual(response.status_code, 200, response.content)
        data = response.json()
        self.assertEqual(len(data["skills"]), 10)
        self.assertEqual(len({r["career"] for r in data["all_careers"]}), 15)
        self.assertEqual(len(data["top_careers"]), 3)
        first = data["top_careers"][0]["career"]
        self.assertEqual(data["roadmap"]["career"], first)

        attempt = QuizAttempt.objects.get(pk=data["quiz_id"])
        self.assertEqual(attempt.skill_profile.to_dict(), data["skills"])
        self.assertEqual(attempt.career_result.top_career, first)
