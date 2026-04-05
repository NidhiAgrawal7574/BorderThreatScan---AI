import shap
import matplotlib.pyplot as plt
import streamlit as st
import joblib
import pandas as pd

def get_shap_plot(input_df):
    # Load the model and explainer
    model = joblib.load('model.pkl')
    # We create the explainer on the fly or load the one you saved in Day 2
    explainer = shap.TreeExplainer(model)
    
    # Calculate SHAP values for this specific input
    shap_values = explainer(input_df)
    
    # Generate the plot
    fig, ax = plt.subplots()
    # Using a bar plot for local explanation
    shap.plots.bar(shap_values[0], show=False)
    plt.tight_layout()
    
    return fig