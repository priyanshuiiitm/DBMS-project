
🚢 Titanic Survival Predictor:


A high-accuracy machine learning solution for the classic Kaggle "Titanic: Machine Learning from Disaster" competition. This project implements multiple classification algorithms to predict passenger survival based on demographic, socio-economic, and journey-related data.

🚀 Key Features
Exploratory Data Analysis (EDA): Performed deep analysis on features like Age, Sex, and Pclass to identify significant survival correlations.

Feature Engineering: * Extracted titles from names (Mr., Mrs., Master) to improve gender and age imputation.

Engineered a FamilySize feature to capture the impact of traveling with relatives.

Model Benchmarking: Implemented and compared several models, including:

Random Forest Classifier

XGBoost

Logistic Regression

Hyperparameter Tuning: Optimized forest depth and estimator counts to prevent overfitting.

Pipeline Integration: Built a robust data pipeline for handling missing values and categorical encoding.

🛠️ Tech Stack
Language: Python 3.10+

Libraries: Scikit-Learn, XGBoost, Pandas, Numpy, Seaborn

Tools: Jupyter Notebook / VS Code

📊 Results
The final model achieves strong predictive performance by successfully identifying the "Women and Children First" heuristic while finding deeper non-linear patterns in passenger fare and cabin locations.
