# RoleLens — AI Resume Analyzer & Job Matcher

A local Python app that compares one resume with six illustrative role descriptions and an optional job listing pasted by the user. Built by Arun Singh Panwar.

## Run
Use Python 3.10–3.13. On Windows double-click Start.bat. The first setup needs internet for packages. Alternatively, inside a virtual environment run:

```sh
python -m pip install -r requirements.txt
python -m unittest -v
python app.py
```

Open http://127.0.0.1:8765 and choose **Try sample** or upload a resume. **Save report** exports a plain-text summary. Stop with Ctrl+C.

## Method
- Extract text with pypdf or python-docx, including Word tables. TXT uses UTF-8.
- Normalize aliases and match a curated vocabulary with explicit boundaries so JavaScript does not imply Java.
- Fit scikit-learn TF-IDF on each document pair with unigrams and bigrams. The dot product of L2-normalized vectors gives cosine similarity.
- Score = 70% fraction of recognized job skills mentioned + 30% text similarity. Without known job skills only text similarity is used. Weights are heuristic and uncalibrated. Adding a job leaves existing rankings relative to each other unchanged.

## Scope and privacy
Use trusted local files up to 3 MB. No OCR, encrypted PDFs, job scraping or cloud inference. Reports omit the raw resume. The server processes documents in memory without a database. Keep the server on loopback and never commit real resumes. Keyword mentions can miss synonyms, context, negation, experience level and proficiency. Use this for self-review only. A match score is not an ATS score or a hiring prediction.
