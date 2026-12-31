# Never Mind · Career explorer

[Run locally](#run-locally) · [Build and quiz checks](https://github.com/22f3001505/nevermind/actions/workflows/verify.yml) · [Standalone Django API](https://github.com/22f3001505/nevermind-api)

Never Mind turns a 20-question quiz into a skills profile, three suggested IT roles and a learning plan for the top match. The React client shows how ten skills compare on a [radar chart](Frontend/src/components/charts/SkillRadar.jsx). You can explore the rankings for all 15 roles.

## Quiz result

![A local quiz ranks Full Stack Developer, Mobile App Developer and Data Analyst beside the ten-skill radar chart](skill-profile.png)

This example uses the repeating answer sequence A, B, C, D across 20 questions. The [integration test](Prediction/prediction/quiz_integration.py) submits the same choices. The hosted API is offline, so use the [local setup](#run-locally) for the interactive quiz.

## Follow an answer

1. The [React quiz](Frontend/src/hooks/useQuiz.js) fetches questions from `GET /api/quiz/questions/`. It sends question IDs and option indexes to `POST /api/quiz/submit/`.
2. [Django validation](Prediction/prediction/serializers.py) rejects duplicates, invalid options and submissions with fewer than ten answers. The [skill engine](Prediction/utils/skill_engine.py) maps accepted answers to ten scores.
3. The [model](Prediction/ml_models/predict.py) ranks careers. A [rule engine](Prediction/utils/rule_engine.py) refines the top three. The [roadmap engine](Prediction/utils/roadmap_engine.py) builds a learning plan for the first role.

**Interpreting the results:** The [training data](Prediction/datasets/careers.csv) contains 2,100 [synthetic profiles](Prediction/datasets/generate_data.py). The [trainer](Prediction/ml_models/train_model.py) compares a random forest, gradient boosting and a weighted combination of both. Scores reflect patterns in those profiles. They do not estimate someone's chances of getting a job.

## Run locally

Use Python 3.12 and Node.js 22. **Train the model before submitting a quiz.** The three generated files in `Prediction/ml_models/` are excluded from Git.

### Django API

```sh
git clone https://github.com/22f3001505/nevermind.git
cd nevermind/Prediction
python3.12 -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
python manage.py test prediction.tests
python ml_models/train_model.py
python manage.py test prediction.quiz_integration
python manage.py migrate
python manage.py runserver 127.0.0.1:8000
```

The [validation tests](Prediction/prediction/tests.py) run without model files. The [integration test](Prediction/prediction/quiz_integration.py) submits all 20 answers to the trained model, checks the 15 roles and verifies that the stored skills and suggested roadmap agree with the response. It uses a temporary test database.

### React client

From the repository root in a second terminal:

```sh
cd Frontend
npm ci --ignore-scripts
VITE_API_URL=http://127.0.0.1:8000/api npm run dev -- --port 5173 --strictPort
```

Open [the local app](http://localhost:5173), create a local account and try a quiz. The [API client](Frontend/src/services/api.js) uses the local default only on port 5173. Set `VITE_API_URL` to override it, including the `/api` suffix.

### Web and Android builds

Run `npm run build` inside `Frontend` to create the production web bundle. For Android, use the Android SDK and a JDK compatible with the [Android project](Frontend/android). Set a device-accessible API URL before building the web bundle, then run:

```sh
npx cap sync android
cd android
./gradlew assembleDebug
```

## License

MIT License — Built for career guidance and education.
