<div align="center">

<a href="https://ankush-manhas840.github.io/"><img src="assets/banner.svg" width="100%" alt="Ankush Manhas. AI/ML engineer: RAG, streaming ML and AI evaluation. Open to work." /></a>

<img src="assets/menu-head.svg" width="100%" alt="Select a file to open" />
<a href="#user-content-profile"><img src="assets/menu-1.svg" width="100%" alt="01 Profile" /></a>
<a href="#user-content-projects"><img src="assets/menu-2.svg" width="100%" alt="02 Projects" /></a>
<a href="#user-content-skills"><img src="assets/menu-3.svg" width="100%" alt="03 Skills" /></a>
<a href="#user-content-experience"><img src="assets/menu-4.svg" width="100%" alt="04 Experience" /></a>
<a href="#user-content-contact"><img src="assets/menu-5.svg" width="100%" alt="05 Contact" /></a>
<a href="https://ankush-manhas840.github.io/"><img src="assets/menu-6.svg" width="100%" alt="06 Full experience: the portfolio site with music and sound" /></a>

</div>

<a name="profile"></a>
<img src="assets/h-profile.svg" width="100%" alt="01 Profile" />

<img align="right" width="45%" src="assets/core.svg" alt="Neural core: a small network scoring a demo stream of card transactions. Operator record: 24.4M transactions streamed, 199 frauds in the top 1,000 alerts, 3 of 3 expert AI tasks accepted, 24 hand-checked answer values, 3 live apps." />

**AI/ML engineer and AI trainer.** I build machine learning systems end to end, then measure them before I trust them.

- Built a **live fraud pipeline**: purchases stream through Kafka, each card's history lives in Redis, and a FastAPI model scores one purchase per second.
- Building **FinSight**, an agent that answers questions about Indian annual reports with page citations.
- Write **expert-level tasks that test frontier AI coding agents** for Handshake AI.

**How I work:** build a weak baseline first, measure the error for each group, then fix what the breakdown shows. I removed a strong-looking feature from the fraud model when it cut the frauds caught in the top 1,000 alerts from 150 to 17.

**Education:** B.Tech, Computer Science, Chandigarh University (2026)

**Looking for:** AI/ML engineer, AI trainer and data roles · based in Punjab, India · open to Bengaluru, Gurugram and remote

**Links:** [Portfolio](https://ankush-manhas840.github.io/) · [LinkedIn](https://www.linkedin.com/in/ankush-manhas840) · [Resume](https://ankush-manhas840.github.io/resume.pdf)

<br clear="right" />

<a name="projects"></a>
<img src="assets/h-projects.svg" width="100%" alt="02 Projects" />

<div align="center">

<a href="https://github.com/Ankush-Manhas840/fraud-detection-realtime"><img src="assets/p-fraud.svg" width="100%" alt="Real-Time Fraud Detection, live. 24.4M card transactions, 199 frauds in the top 1,000 alerts against about 1 for random, 33 of 78 frauds caught replaying 180,000 unseen purchases." /></a>
<a href="https://github.com/Ankush-Manhas840/finsight"><img src="assets/p-finsight.svg" width="49%" alt="FinSight, in progress. Answers questions on Indian annual reports with page citations and numbers computed by code." /></a>
<a href="https://github.com/Ankush-Manhas840/crop-yield-prediction"><img src="assets/p-crop.svg" width="49%" alt="Crop Yield Predictor, live. 246,091 government rows; error 2.04 t/ha against 107.63 for a linear baseline." /></a>
<a href="https://github.com/Ankush-Manhas840/used-car-price-predictor"><img src="assets/p-car.svg" width="49%" alt="Used Car Price Predictor, live. Test R squared 0.94 against 0.79 for a linear baseline." /></a>
<a href="https://github.com/Ankush-Manhas840/Practice"><img src="assets/p-dsa.svg" width="49%" alt="Daily DSA in Python with notes, plus an 8-week system design track." /></a>

**Live demos:** [Fraud Check](https://fraud-check.streamlit.app/) · [Used Car Price](https://usedcarchecker.streamlit.app/) · [Crop Yield](https://crop-yield-prediction-wpnuufdz2fc9tmbm4k8t3y.streamlit.app/)

</div>

#### Field notes from the fraud pipeline

- **A strong feature that made the model worse.** Whether a purchase was online looked like a great clue, yet adding it cut frauds in the top 1,000 alerts from 150 to 17. Online fraud fell from 66 to 0 per 10,000 after April 2017 while online purchases stayed flat: concept drift. I removed the feature.
- **A dataset that leaked the answer.** In the first dataset (PaySim), 49.8% of fraud rows left the receiver's balance unchanged against 0.06% of normal ones, and almost no sender ever repeats, so per-card history was impossible. I switched to IBM TabFormer.
- **Live features must equal training features.** Replaying one card's 5,011 purchases through the live Redis code reproduced the training features, and that check is now a test.
- **Real bugs from running it.** Port exhaustion from opening a new connection per purchase, and a duplicate replay that pushed a caught fraud from 0.987 to 0.929, below the threshold.

**FinSight so far:** a hand-checked answer key from the real reports, a measured fix for finance short forms in search, and a first working RAG over all 12 reports that answers with page citations (2 of 4 right on its first check, with both misses traced to search). Next: Gemini, LangGraph and Qdrant.

<a name="skills"></a>
<img src="assets/h-skills.svg" width="100%" alt="03 Skills" />

<img src="assets/skills.svg" width="100%" alt="Skills. LLM and agents: RAG, LangChain, LangGraph, Gemini API, JSON output, embeddings, query expansion, evaluation. Python and ML: pandas, NumPy, scikit-learn, XGBoost, PR-AUC, time-based splits, leakage checks, drift analysis. Backend and cloud: FastAPI, Pydantic, Docker, Kafka, Redis, Streamlit, GitHub Actions, Linux. Data: SQL, window functions, Parquet, chunked loading, PDF extraction." />

<a name="experience"></a>
<img src="assets/h-experience.svg" width="100%" alt="04 Experience" />

<img src="assets/experience.svg" width="100%" alt="AI Evaluation Task Author (contract), Handshake AI, Nov 2026 to present, remote: built 3 expert-level tasks in chemistry, mechanical engineering and astrophysics that test frontier AI coding agents; all 3 cleared the full multi-stage review. B.Tech Computer Science, Chandigarh University, 2026. Daily DSA and system design practice." />

<img src="assets/h-telemetry.svg" width="100%" alt="Telemetry, live from GitHub" />

<div align="center">

<img src="https://streak-stats.demolab.com?user=Ankush-Manhas840&hide_border=true&background=0E0E17&ring=F75049&fire=F75049&currStreakLabel=F75049&sideLabels=E8DCDB&currStreakNum=5EF6FF&sideNums=5EF6FF&dates=9A8F93&stroke=F75049" alt="Contribution streak" />

</div>

<a name="contact"></a>
<img src="assets/h-contact.svg" width="100%" alt="05 Contact" />

<div align="center">

<a href="https://ankush-manhas840.github.io/"><img src="assets/footer.svg" width="100%" alt="Let's build. Open the full portfolio with music and sound." /></a>

[Portfolio](https://ankush-manhas840.github.io/) · [LinkedIn](https://www.linkedin.com/in/ankush-manhas840) · [Email](mailto:ankushmanhas10736@gmail.com) · [Resume](https://ankush-manhas840.github.io/resume.pdf)

</div>
