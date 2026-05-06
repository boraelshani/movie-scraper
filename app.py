import streamlit as st
import pandas as pd
import requests

# --- Streamlit UI ---
st.set_page_config(page_title="TMDb Top 250 Movies", page_icon="🎬")
st.title("🎬 TMDb Top 250 Movies")
st.markdown("The 250 best movies of all time according to TMDb users")

# --- Fetching function using TMDb API ---
@st.cache_data(ttl=86400)  # Cache for 1 day
def get_tmdb_top250():
    try:
        movie_data = []
        headers = {
            "accept": "application/json",
            "Authorization": "Bearer eyJhbGciOiJIUzI1NiJ9.eyJhdWQiOiIyY2Q2NjMwZGFjODIzZDNjMzljMmIyMmEwODdlZjY5YiIsIm5iZiI6MTc3ODA2NTU5OS4xNjksInN1YiI6IjY5ZmIyMGJmMjE0YjNiMzljOGVjODMwNCIsInNjb3BlcyI6WyJhcGlfcmVhZCJdLCJ2ZXJzaW9uIjoxfQ.jT_Zcob7tTypRKRo6WpexxR2U3kfLvYt425RX7n_9Pg"
        }
        
        # TMDb returns 20 movies per page. 13 pages = 260 movies.
        for page in range(1, 14):
            url = f"https://api.themoviedb.org/3/movie/top_rated?language=en-US&page={page}"
            response = requests.get(url, headers=headers)
            response.raise_for_status()
            data = response.json()
            
            for movie in data.get('results', []):
                movie_data.append({
                    "Title": movie.get('title', 'N/A'),
                    "Year": movie.get('release_date', 'N/A')[:4] if movie.get('release_date') else 'N/A',
                    "Rating": movie.get('vote_average', 'N/A'),
                    "Votes": movie.get('vote_count', 'N/A'),
                    "Runtime": "N/A" # TMDb top_rated doesn't include runtime by default
                })
                
                if len(movie_data) == 250:
                    break
            
            if len(movie_data) == 250:
                break
                
        return pd.DataFrame(movie_data)
    except Exception as e:
        st.error(f"Error fetching data: {e}")
        return pd.DataFrame()

# Load the data
with st.spinner("Loading TMDb Top 250..."):
    df = get_tmdb_top250()

# Display the results
if not df.empty:
    # Show metrics
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Movies", len(df))
    col2.metric("Average Rating", f"{df['Rating'].mean():.2f}")
    col3.metric("Highest Rating", f"{df['Rating'].max()}")
    
    # Show the data table
    st.subheader("📊 Top 250 Movies")
    st.dataframe(df, use_container_width=True)
    
    # Download button
    csv = df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Download as CSV",
        data=csv,
        file_name='tmdb_top250.csv',
        mime='text/csv',
    )
    
    # Simple chart of rating distribution
    st.subheader("📈 Rating Distribution")
    st.bar_chart(df['Rating'].value_counts().sort_index())
    
else:
    st.error("Could not load data. Check your internet connection or API setup.")

st.caption("Data from TMDb (The Movie Database). Updated daily.")