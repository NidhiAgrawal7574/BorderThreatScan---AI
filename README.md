🛡️ BorderScan AI: Multi-Modal Threat Intelligence

A Capstone Project for Fice Elevate x Edunet Foundation Internship

BorderScan AI is a professional-grade, "Edge-First" surveillance framework designed to eliminate False Alarm Fatigue in border security. It combines Computer Vision (YOLOv8), Machine Learning (Random Forest), and Explainable AI (SHAP) to provide a transparent, high-accuracy threat assessment system.

🚀 Key Features :-
👁️ Visual Intelligence: Integrated YOLOv8 for real-time detection of personnel and suspicious equipment.
🧠 Contextual Logic: A Random Forest Classifier that evaluates 8 tactical variables to predict threat levels (LOW, MEDIUM, HIGH).
📊 Explainable AI (XAI): Full transparency via SHAP impact charts, showing exactly why the AI flagged a specific threat.
💬 Tactical AI Agent: A local Gemma2 (via Ollama) assistant that generates natural-language Field Intelligence Reports.
📍 Strategic Analytics: A 2D Threat Heatmap for long-term pattern detection and resource allocation.
🔌 Zero-Cloud Dependency: Designed to run 100% offline for secure, remote border deployments.
🏗️ Technical StackComponentTechnologyFrontendStreamlitComputer VisionYOLOv8 (Ultralytics)Machine LearningScikit-Learn (Random Forest)ExplainabilitySHAPIntelligenceOllama + Gemma2DatabaseSQLite3


🛠️ Installation & Setup1 :-
 1. Prerequisites :-
      Python 3.10+
      Ollama (For the AI Agent)

 2. Clone the Repository
      Bash
      git clone https://github.com/yourusername/BorderScan-AI.git
      cd BorderScan-AI

 3. Create a Virtual Environment
      It is recommended to use a virtual environment to keep dependencies organized.
      # Windows
      python -m venv threatvenv
      threatvenv\Scripts\activate

      # macOS/Linux
      python3 -m venv threatvenv
      source threatvenv/bin/activate

 4. Install Dependencies
      Install all required libraries using the provided requirements.txt file:
      Bash
      pip install -r requirements.txt
 5. Set up the AI Agent
      Ensure Ollama is running and download the Gemma2 model:
          Bash
          ollama run gemma3:1b
 6. Run the Application
      Bash
      streamlit run app.py


🧪 Model Performance
The system was trained on a synthetic tactical dataset of 1,200 scenarios, achieving:
   Accuracy: 91.4%
   Precision (High Threat): 0.93
   Recall (High Threat): 0.90
   
![Dashboard View](screenshots/dashboard_main.png)
![Analytics Charts](screenshots/analytics_charts_1.png)
![Prediction History Logs](screenshots/prediction_log_history.png)
![AI assistant](screenshots/AI_assistant.png)
![YOLO Detection](screenshots/YOLO_detection.png)
![Threat-Level](screenshots/Threatlevel_detected.png)



🎓 Internship Recognition
This project was developed during the Fice Elevate Internship (Edunet Foundation), incorporating skills learned in:
   Microsoft Azure (Cloud & Edge AI concepts)
   AI/ML Foundations (Classification & XAI)
   Power BI (Data Visualization logic)
   
👤 Contact
   Nidhi Agrawal - [nidhiagrawal7574@gmail.com]
   SVIT, Vasad | Department of Computer Science and Design Engineering