import streamlit as st
import joblib
import pandas as pd
from scraper import scrape_product_reviews

# 1. Load the compiled ML model
@st.cache_resource
def load_model():
    return joblib.load('models/fake_review_model.pkl')

model = load_model()

# 2. Build the UI
st.set_page_config(page_title="Review Validator", layout="wide")
st.title("🛒 Product Review Validator")
st.write("Paste a product link below to check for fake reviews and see if it is safe to buy.")

url = st.text_input("Product URL (Amazon, Flipkart, etc.):")

# 3. Execution Logic
if st.button("Analyze Reviews"):
    if url:
        with st.spinner("Bypassing security, scraping reviews, and running ML analysis... This may take a minute."):
            
            # Get reviews from the scraper
            reviews = scrape_product_reviews(url)
            
            if reviews and len(reviews) > 0:
                # Run the text through the ML model
                predictions = model.predict(reviews)
                probabilities = model.predict_proba(reviews)
                
                # Calculate Stats for the UI
                total = len(reviews)
                real_count = sum(predictions)
                fake_count = total - real_count
                
                # --- UI: Top Summary ---
                st.subheader("Analysis Summary")
                col1, col2, col3 = st.columns(3)
                col1.metric("Total Reviews Extracted", total)
                col2.metric("Genuine Reviews", real_count)
                col3.metric("Fake Reviews", fake_count)
                
                # --- UI: Overall Verdict ---
                st.subheader("Overall Verdict")
                if real_count > fake_count:
                    st.success(f"✅ **Safe to Buy.** {real_count} out of {total} reviews passed the ML verification.")
                elif fake_count == real_count:
                    st.warning("⚠️ **Mixed Signals.** 50/50 split detected. Proceed with caution.")
                else:
                    st.error(f"❌ **High Risk.** {fake_count} out of {total} reviews triggered our deceptive pattern detection.")
                
                # --- UI: Detailed Breakdown & ML Explanation ---
                st.subheader("Detailed Model Explanation")
                
                fake_percentages = []
                explanations = []
                
                for prob in probabilities:
                    fake_prob = float(prob) * 100.0
                    real_prob = float(prob) * 100.0
                    fake_percentages.append(f"{fake_prob:.1f}%")
                    
                    if fake_prob > 50:
                        explanations.append(f"Classified FAKE ({fake_prob:.1f}% confidence) based on NLP heuristics.")
                    else:
                        explanations.append(f"Classified GENUINE ({real_prob:.1f}% confidence) due to natural phrasing.")

                df_results = pd.DataFrame({
                    'Review Text': reviews,
                    'Classification': ['Real' if p == 1 else 'Fake' for p in predictions],
                    'Fake Probability': fake_percentages,
                    'Model Explanation': explanations
                })
                
                st.dataframe(df_results, use_container_width=True)
            else:
                st.error("🛑 Extraction Failed: Could not retrieve reviews. The website's security might be blocking the request.")
    else:
        st.warning("Please paste a URL first.")