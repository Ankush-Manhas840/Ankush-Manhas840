<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:0f2027,50:203a43,100:2c5364&height=200&section=header&text=Hi%2C%20I'm%20Ankush&fontSize=48&fontColor=ffffff&animation=fadeIn&fontAlignY=38&desc=Machine%20learning%20systems%20and%20GenAI%20in%20Python&descAlignY=58&descSize=18" width="100%" alt="Header banner" />

<a href="https://ankush-manhas840.github.io/"><img src="https://img.shields.io/badge/View%20my%20portfolio-ankush--manhas840.github.io-0071e3?style=for-the-badge&logo=googlechrome&logoColor=white" alt="View my portfolio" height="40" /></a>
<a href="https://www.linkedin.com/in/ankush-manhas840"><img src="https://img.shields.io/badge/LinkedIn-ankush--manhas840-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white" alt="LinkedIn" height="40" /></a>

<br/><br/>

<a href="https://github.com/Ankush-Manhas840/fraud-detection-realtime">
  <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=600&size=22&pause=1200&color=58A6FF&center=true&vCenter=true&width=700&lines=AI%2FML+engineer+and+AI+trainer;Real-time+fraud+detection+with+Kafka+and+Redis;Now+building%3A+a+RAG+agent+over+annual+reports;Measuring+error+before+trusting+a+model" alt="Typing animation" />
</a>

<br/>

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-150458?style=for-the-badge&logo=pandas&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![Jupyter](https://img.shields.io/badge/Jupyter-F37626?style=for-the-badge&logo=jupyter&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![Kafka](https://img.shields.io/badge/Kafka-231F20?style=for-the-badge&logo=apachekafka&logoColor=white)
![Redis](https://img.shields.io/badge/Redis-DC382D?style=for-the-badge&logo=redis&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-1C3C3C?style=for-the-badge&logo=langchain&logoColor=white)
![Gemini](https://img.shields.io/badge/Gemini-8E75B2?style=for-the-badge&logo=googlegemini&logoColor=white)

[![Fraud detection demo](https://img.shields.io/badge/Live%20demo-Fraud%20Check-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://fraud-check.streamlit.app/)
[![Used car demo](https://img.shields.io/badge/Live%20demo-Used%20Car%20Price-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://usedcarchecker.streamlit.app/)
[![Crop yield demo](https://img.shields.io/badge/Live%20demo-Crop%20Yield%20Predictor-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://crop-yield-prediction-wpnuufdz2fc9tmbm4k8t3y.streamlit.app/)

</div>

---

## About me

```python
class Ankush:
    def __init__(self):
        self.role = "AI/ML engineer and AI trainer"
        self.education = "B.Tech, Computer Science, Chandigarh University (2026)"
        self.language = "Python"
        self.tools = ["pandas", "scikit-learn", "FastAPI", "Kafka", "Redis", "Docker", "LangChain", "Gemini"]
        self.featured_project = "Real-Time Fraud Detection"
        self.currently_building = "FinSight: a RAG agent over Indian annual reports"
        self.approach = "build a weak baseline first, measure error per group, fix what the breakdown shows"
```

---

## Experience

**AI Evaluation Task Author (contract), Handshake AI** · Remote · Nov 2026 to present

- Built 3 expert-level tasks (chemistry, mechanical engineering, astrophysics) that test frontier AI coding agents: the agent must repair a legacy scientific Python program and pass 10 hidden test cases. All 3 cleared the full multi-stage review.
- Wrote each task's reference solution, data generator and sandboxed checker (Python, NumPy, SciPy, FEniCSx, Astropy, Docker), and tuned difficulty so sound methods pass and shortcuts fail.

---

## Projects

| Project | What it does | Stack | Links |
|---|---|---|---|
| **Real-Time Fraud Detection** | Streams card purchases through Kafka, keeps each card's history in Redis, scores them with a model behind FastAPI and explains every alert. Replaying 180,000 purchases from unseen customers caught 33 of 78 frauds. | Kafka, Redis, FastAPI, Docker, Streamlit | [Demo](https://fraud-check.streamlit.app/) · [Code](https://github.com/Ankush-Manhas840/fraud-detection-realtime) |
| **Used Car Price Predictor** | Predicts used car prices in India from ~15,400 CarDekho listings. Random forest with test R² 0.94, against 0.79 for a linear baseline. | scikit-learn, Flask, Streamlit | [Demo](https://usedcarchecker.streamlit.app/) · [Code](https://github.com/Ankush-Manhas840/used-car-price-predictor) |
| **Crop Yield Predictor** | Predicts crop yield for four crops across Indian states from 246,091 government rows. Error 2.04 t/ha against 107.63 for a linear baseline, after finding a hidden units trap in the data. | pandas, scikit-learn, Streamlit | [Demo](https://crop-yield-prediction-wpnuufdz2fc9tmbm4k8t3y.streamlit.app/) · [Code](https://github.com/Ankush-Manhas840/crop-yield-prediction) |

### Currently building: FinSight (Nov–Dec 2026)

[**Source code**](https://github.com/Ankush-Manhas840/finsight): an agent that answers questions about Indian companies' annual reports with page citations, numbers calculated by code instead of guessed by the language model, and an evaluation set that measures accuracy at every version. Planned stack: Gemini, LangGraph and Qdrant. Done so far: a hand-checked answer key from the real reports, a measured fix for finance short forms in search, and a first working RAG over all 12 reports that answers with page citations (2 of 4 right on its first check, with both misses traced to search).

---

## Featured project: Real-Time Fraud Detection

[**Live demo**](https://fraud-check.streamlit.app/) | [**Source code**](https://github.com/Ankush-Manhas840/fraud-detection-realtime)

A small version of a payment company's fraud pipeline, running live in the cloud. Purchases stream through Kafka, a consumer loads each card's history from Redis, builds 9 features and calls a FastAPI model, and every decision is logged, checked for drift and explained on a Streamlit dashboard.

<div align="center">

<img src="https://raw.githubusercontent.com/Ankush-Manhas840/fraud-detection-realtime/main/docs/img/architecture.svg" width="95%" alt="Seven stages from data to dashboard, all built: data, features, model, API, streaming, monitoring and dashboard" />

</div>

| | |
|---|---|
| **Data** | IBM TabFormer: 24.4 million synthetic card purchases, about 12 frauds per 10,000 |
| **Model** | scikit-learn logistic regression with balanced class weights, split by time |
| **Result** | 199 frauds in the top 1,000 alerts (random finds about 1); held on 253 unseen people (177 in the top 1,000) |
| **Live** | Aiven Kafka, Redis Cloud and Streamlit Community Cloud, one purchase per second; 8 tests run on every push |

### What made it interesting

- **A strong feature that made the model worse.** Whether a purchase was online looked like a great clue, yet adding it cut frauds in the top 1,000 alerts from 150 to 17. Online fraud fell from 66 to 0 per 10,000 after April 2017 while online purchases stayed flat: concept drift. I removed the feature.
- **A dataset that leaked the answer.** In the first dataset (PaySim), 49.8% of fraud rows left the receiver's balance unchanged against 0.06% of normal ones, which gives the answer away, and almost no sender ever repeats, so per-card history was impossible. I switched datasets.
- **Live features must equal training features.** Replaying one card's 5,011 purchases through the live Redis code reproduced the training features, and that check is now a test.
- **Real bugs from running it.** Port exhaustion from opening a new connection per purchase, and a duplicate replay that pushed a caught fraud from 0.987 to 0.929, below the threshold.

---

## GitHub

<div align="center">

<img src="https://streak-stats.demolab.com?user=Ankush-Manhas840&theme=tokyonight&hide_border=true" alt="Streak stats" />

<br/><br/>

![Followers](https://img.shields.io/github/followers/Ankush-Manhas840?style=for-the-badge&logo=github&color=58A6FF)
![Last commit](https://img.shields.io/github/last-commit/Ankush-Manhas840/finsight?style=for-the-badge&logo=git&logoColor=white&color=58A6FF)

<br/>

<img src="https://ghchart.rshah.org/58a6ff/Ankush-Manhas840" width="100%" alt="Contribution heatmap" />

</div>

---

<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:2c5364,50:203a43,100:0f2027&height=120&section=footer" width="100%" alt="Footer banner" />

</div>
