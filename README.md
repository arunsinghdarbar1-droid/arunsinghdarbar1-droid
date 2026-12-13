![Arun Singh Panwar • Machine learning, NLP and recommender systems](./assets/arun-portfolio.svg)

I'm **Arun**, a B.Tech student studying Artificial Intelligence and Machine Learning in Madhya Pradesh, India. I build Python applications that help people compare options, from job descriptions to movies.

**Why did this result rank first?** That question connects my projects. In RoleLens, I show which skills influenced the match. In my movie recommender, I test how high a film ranks when I hide it from a user's rating history.

[LinkedIn](https://www.linkedin.com/in/arunsinghpanwar1/) · [All repositories](https://github.com/arunsinghdarbar1-droid?tab=repositories) · [Portfolio automation](https://github.com/arunsinghdarbar1-droid/arunsinghdarbar1-droid/blob/main/bot.py)

## Featured work

### [RoleLens · AI Resume Analyzer & Job Matcher](https://github.com/arunsinghdarbar1-droid/AI-Resume-Analyzer-Job-Matcher)

Import a resume, check the extracted profile and compare it with **12 sample roles** or a job description of your own. The dashboard highlights missing skills and suggests a project to practice them.

The score combines skill coverage with TF-IDF cosine similarity. A resume can mention four of five required skills and still score below 80% because the rest of the wording matters too.

[Try it locally](https://github.com/arunsinghdarbar1-droid/AI-Resume-Analyzer-Job-Matcher#start) · [Browser tests](https://github.com/arunsinghdarbar1-droid/AI-Resume-Analyzer-Job-Matcher/blob/main/browser_test.py) · [Test runs](https://github.com/arunsinghdarbar1-droid/AI-Resume-Analyzer-Job-Matcher/actions/workflows/rolelens.yml)

### [Hybrid Movie Recommender](https://github.com/arunsinghdarbar1-droid/Hybrid-AI-Movie-Recommendation-System)

I combine movie metadata with patterns in MovieLens ratings using sparse matrices and truncated SVD. A FastAPI service delivers recommendations to a Streamlit dashboard.

I use **Hit Rate@10** to check whether a held-out movie appears in the top ten and **NDCG@10** to see how close it gets to the top.

[Evaluation code](https://github.com/arunsinghdarbar1-droid/Hybrid-AI-Movie-Recommendation-System/blob/main/evaluate.py) · [Test runs](https://github.com/arunsinghdarbar1-droid/Hybrid-AI-Movie-Recommendation-System/actions/workflows/ci.yml)

## More projects

| Project | What you can explore |
| --- | --- |
| [Iris Flower Classifier](https://github.com/arunsinghdarbar1-droid/AI-Iris-Flower-Classifier) | A Random Forest classifier evaluated on a stratified holdout set. |
| [Student Performance Analyzer](https://github.com/arunsinghdarbar1-droid/Student-Performance-Analyzer) | A Tkinter desktop app for recording marks, calculating grades and generating reports from CSV data. |
| [Infinity Racers](https://github.com/arunsinghdarbar1-droid/Infinity-Racers-Speed-Clash) | A browser racing game where I experiment with driving controls and browser testing. |

## How I work

I use **Python, NumPy, pandas and scikit-learn** for data and modeling, **FastAPI, Streamlit and JavaScript** for interfaces, and **pytest and GitHub Actions** to check changes. I use AI assistance during development and review the code through examples and tests.

I'm currently exploring how to evaluate recommendation quality and explain ranking errors. I welcome feedback on my projects and conversations about **AI/ML internships**.
